import { readFile, writeFile, realpath, access } from 'node:fs/promises'
import { join, resolve, sep } from 'node:path'
import { fileURLToPath } from 'node:url'
import { build } from 'esbuild'
import { chromium } from 'playwright-core'
import validator from 'gltf-validator'
import { REVISION } from 'three'

const [name,...labels]=process.argv.slice(2)
if (!/^[a-z][a-z0-9-]{0,41}$/.test(name ?? '') || !labels.length || labels.length>40 ||
    labels.some(k=> !/^(?:v[1-9]\d?|try(?:[0-9]|1[0-9]|2[01]))$/.test(k))) throw new Error('Expected a design id and revision labels')
const root=await realpath(process.cwd())
const file=async (dir,...keys)=>{
  const base=await realpath(join(root,dir))
  const path=await realpath(resolve(base,name,...keys))
  if(!base.startsWith(root+sep) || !path.startsWith(base+sep)) throw new Error('Outside project')
  return path
}
const bundle=await build({entryPoints:[fileURLToPath(new URL('./inspect.js',import.meta.url))],
  write:false,bundle:true,platform:'browser',target:'es2022'})
const browser=await chromium.launch({headless:true,channel:'chrome',chromiumSandbox:true})
try {
  const page=await browser.newPage({offline:true,viewport:{width:768,height:768}})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('console',msg=>{ if(msg.type()==='error') errors.push(msg.text()) })
  let folder,images
  await page.exposeFunction('capture',async (key,encoded)=>{
    if(!/^[a-z]+-?\d*$/.test(key)) throw new Error('Unexpected output file')
    await writeFile(join(folder,key+'.png'),Buffer.from(encoded,'base64'),{flag:'wx'})
    images.push(key+'.png')
  })
  await page.setContent('<input type="file">')
  await page.addScriptTag({content:bundle.outputFiles[0].text})
  const source=await file('characters')
  let reference=null
  try {
    await access(join(source,'view.json'))
    reference=JSON.parse(await readFile(await file('characters','view.json'),'utf8'))
  } catch(e) { if(e.code!=='ENOENT') throw e }
  for (const label of labels) {
    folder=await file('results',label)
    const path=await file('results',label,'character.glb')
    const input=JSON.parse(await readFile(await file('characters',label,'recipe.json'),'utf8'))
    const report=await validator.validateBytes(new Uint8Array(await readFile(path)),{maxIssues:200})
    await writeFile(join(folder,'validation.json'),JSON.stringify(report,null,2))
    if (report.issues.numErrors || report.issues.numWarnings) {
      throw new Error('Invalid GLB '+JSON.stringify(report.issues.messages.filter(m=>m.severity<2).slice(0,2)))
    }
    images=[]
    await page.setInputFiles('input',path)
    let result
    try {
      result=await page.evaluate(args=>window.inspectCharacter(...args),[reference,label.startsWith('try')])
    } catch (error) {
      console.error(errors.slice(0,3))
      throw error
    }
    const {metrics,gpu,bones,parts,triangles}=result
    if (metrics.skull_error_mm>=.4 || !Number.isFinite(metrics.skull_error_mm)) errors.push('height mismatch')
    if (metrics.worst_foot_mm>2 || !Number.isFinite(metrics.worst_foot_mm)) errors.push('floor contact')
    if (!metrics.face_vertices || metrics.neutral_error_mm>.01) errors.push('expression did not reset')
    if (metrics.frames!==144 || bones!==80 || parts!==Object.values(input.outfit).filter(Boolean).length) errors.push('rig mismatch')
    const summary={case:label,status:errors.length ? 'failed':'measured',images:images.length,samples:metrics.frames,
      foot_mm:metrics.worst_foot_mm,triangles,bones,parts}
    const data={engine:'Three.js r'+REVISION,gpu,input,metrics,issues:errors,images,summary,identity_approval:'pending',art_approval:'pending'}
    await writeFile(join(folder,'report.json'),JSON.stringify(data,null,2))
    console.log('THREE_REPORT',JSON.stringify(summary))
    if(errors.length) throw new Error(errors.slice(0,3).join('\n'))
  }
  console.log('THREE_REVIEW_OK')
} finally {
  await browser.close()
}

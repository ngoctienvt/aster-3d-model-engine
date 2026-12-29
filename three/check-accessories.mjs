import { build } from 'esbuild'
import { chromium } from 'playwright-core'
import { join, sep } from 'node:path'
import { realpath, writeFile } from 'node:fs/promises'

const [id,...variants] = process.argv.slice(2)
if (!/^[a-z][a-z0-9-]{0,41}$/.test(id??'') || !variants.length || variants.some(v=>!/^v[1-3]$/.test(v)))
  throw new Error('Expected design id and variants of the solar collection')
const root = await realpath('results')
const dir = await realpath(join(root,id))
if (!dir.startsWith(root+sep)) throw new Error('Invalid design')
const files = []
for (const name of ['sunwing','tail','halo'].map(n=>'accessories/'+n+'.glb')
    .concat(variants.map(v=>v+'/character.glb'))) {
  const path = await realpath(join(dir,name))
  if (!path.startsWith(dir+sep)) throw new Error('Outside design')
  files.push(path)
}
const js = await build({entryPoints:['three/tests/verify-accessories.js'],globalName:'probe',
  bundle:true,write:false,platform:'browser',target:'es2022'})
const browser = await chromium.launch({channel:'chrome',headless:true,chromiumSandbox:true})
try {
  const page = await browser.newPage({offline:true})
  page.on('console',m=>console.log(m.text()))
  await page.setContent('<input type="file" multiple>')
  await page.addScriptTag({content:js.outputFiles[0].text})
  await page.setInputFiles('input',['three/motion/library.bin',...files])
  const results = await page.evaluate(()=>probe.verify([...document.querySelector('input').files]))
  await writeFile(join(dir,'accessory-check.json'),JSON.stringify({variants,results},null,2))
  console.log('ACCESSORIES_OK',results)
} finally {
  await browser.close()
}

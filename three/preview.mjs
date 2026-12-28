import { build } from 'esbuild'
import { gzipSync } from 'node:zlib'
import { readFile, realpath, writeFile } from 'node:fs/promises'
import { join, sep } from 'node:path'
import { fileURLToPath } from 'node:url'

const [id,...labels]=process.argv.slice(2)
if(!/^[a-z][a-z0-9-]{0,41}$/.test(id??'') || !labels.length || labels.length>3 ||
   labels.some(k=>!/^v[1-3]$/.test(k))) throw new Error('Supply an Aster id and one to three variants')
const base=await realpath(new URL('../results/',import.meta.url))
const dest=await realpath(join(base,id))
if (!dest.startsWith(base+sep)) throw new Error('Invalid destination')
const source=name=>readFile(new URL(name,import.meta.url),'utf8')
const js=await build({entryPoints:[fileURLToPath(new URL('studio.js',import.meta.url))],
  write:false,bundle:true,minify:true,platform:'browser',target:'es2022',legalComments:'inline'})
const designs=[]
for(const label of labels) {
  const read=async name=>{
    const path=await realpath(join(dest,label,name))
    if(!path.startsWith(dest+sep)) throw new Error('Invalid input')
    return readFile(path)
  }
  const glb=await read('character.glb')
  const thumb=await read('game.png')
  const title=id.split('-').map(w=>w.charAt(0).toUpperCase()+w.slice(1)).join(' ')
  designs.push({title,name:id+'-'+label+'.glb',thumbnail:'data:image/png;base64,'+thumb.toString('base64'),
    gzip:gzipSync(glb,{level:5}).toString('base64')})
}
const css=await source('studio.css')
const app=(await source('studio.html')).replace('/* STYLES */',()=>css)
  .replace('/* STUDIO */',()=>js.outputFiles[0].text.replaceAll('</script','<\\/script'))
  .replace('application/json">[]',()=>'application/json">'+JSON.stringify(designs))
await writeFile(join(dest,'viewer.html'),app,{flag:'wx'})
console.log('THREE_PREVIEW_OK',labels.length,'GLB')

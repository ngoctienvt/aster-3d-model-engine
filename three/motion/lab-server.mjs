// node motion/lab-server.mjs [port] [folder of GLB files …]  → http://127.0.0.1:<port>
import { build } from 'esbuild'
import { createReadStream } from 'node:fs'
import { readdir, readFile } from 'node:fs/promises'
import { createServer } from 'node:http'
import { join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const [port = '4177', ...folders] = process.argv.slice(2), here = fileURLToPath(new URL('.', import.meta.url))
const roots = (folders.length ? folders : [join(here, '../../models')]).map(f => resolve(f))
const models = (await Promise.all(roots.map(async (root, i) => (await readdir(root)).filter(f => f.endsWith('.glb')).map(f => [`/models/${i}/${encodeURIComponent(f)}`, join(root, f)])))).flat()
const files = new Map(models)
createServer(async (request, response) => {
  const path = new URL(request.url, 'http://localhost').pathname
  try {
    if (path === '/') return response.setHeader('content-type', 'text/html; charset=utf-8').end(await readFile(join(here, 'lab.html')))
    if (path === '/library.bin') return response.end(await readFile(join(here, 'library.bin')))
    if (path === '/models.json') return response.end(JSON.stringify([...files.keys()]))
    if (path === '/lab.js') {
      const js = await build({ entryPoints: [join(here, 'lab.js')], write: false, bundle: true, format: 'esm', target: 'es2022' })
      return response.setHeader('content-type', 'text/javascript').end(js.outputFiles[0].text)
    }
    if (files.has(path)) return createReadStream(files.get(path)).pipe(response)
    response.writeHead(404).end()
  } catch (error) {
    response.writeHead(500).end(String(error))
  }
}).listen(Number(port), '127.0.0.1', () => process.stdout.write(`MOTION_LAB http://127.0.0.1:${port} models=${files.size}\n`))

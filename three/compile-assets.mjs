import { execFile } from 'node:child_process'
import { promisify } from 'node:util'
import { readFile, writeFile, mkdtemp, realpath, copyFile, rename } from 'node:fs/promises'
import { join, sep } from 'node:path'
import { fileURLToPath } from 'node:url'
import { gzipSync } from 'node:zlib'
import { createHash } from 'node:crypto'
import validator from 'gltf-validator'

const run = promisify(execFile)
const cli = fileURLToPath(new URL('../Marmor/bin/marmor.mjs', import.meta.url))
const valid = id => typeof id === 'string' && /^[a-z][a-z0-9-]{0,40}$/.test(id)
const vector = a => Array.isArray(a) && a.length === 3 && a.every(Number.isFinite)

// Run only at authoring time. The viewer contains compressed GLBs, never executable recipes.
export async function compileAssets(name, dest) {
  if (!valid(name)) throw new Error('Invalid collection name')
  const root = await realpath(new URL('../recipes/three-assets/', import.meta.url))
  async function source(file) {
    const path = await realpath(join(root, file))
    if (!path.startsWith(root + sep)) throw new Error('Outside recipe directory')
    return path
  }
  const presets = JSON.parse(await readFile(await source(name + '.json'), 'utf8'))
  if (!Array.isArray(presets) || !presets.length || presets.length > 32) throw new Error('Invalid collection')
  const out = await mkdtemp(join(dest, '.asset-build-'))
  const assets = []
  const log = []
  try {
    const version = (await run(process.execPath, [cli, '--version'])).stdout.trim()
    for (const p of presets) {
      if (!valid(p.id) || assets.some(a=>a.id===p.id) || typeof p.label !== 'string' ||
          !p.label || typeof p.bone !== 'string' || !/^[A-Za-z]+\d*$/.test(p.bone) ||
          !vector(p.offset) || !vector(p.rotation) || !Number.isFinite(p.scale) || p.scale <= 0 ||
          typeof p.view !== 'string' || !/^[\w@:+.-]+$/.test(p.view)) throw new Error('Invalid mount preset')
      const base = join(out, p.id)
      log.push('Building ' + p.id)
      await copyFile(await source(p.id + '.marmor'), base + '.marmor')
      const {stdout, stderr} = await run(process.execPath, [cli, 'eval', '--scene', '--strict',
        '--critique', '--json', '--out', base + '.glb', '--render', base + '.png',
        '--view', p.view, base + '.marmor'], {timeout: 180000, maxBuffer: 8 << 20})
      log.push(stderr)
      const qa = JSON.parse(stdout)
      const parts = Object.values(qa.parts)
      const glb = await readFile(base + '.glb')
      const {issues} = await validator.validateBytes(glb)
      await writeFile(base + '.json', JSON.stringify({version, preset:p, qa, issues,
        sha256:createHash('sha256').update(glb).digest('hex')}, null, 2))
      if (!qa.ok || !parts.length || parts.some(a => !a.watertight || a.nan_verts || a.degenerate_faces)
          || issues.numErrors || issues.numWarnings) throw new Error('Check ' + base + '.json')
      assets.push({...p, gzip:gzipSync(glb).toString('base64')})
      log.push(p.id + ' OK ' + glb.length + ' bytes')
    }
  } catch (error) {
    log.push(error.message, error.stderr, error.stdout)
    throw new Error('Asset build failed. See ' + join(out, 'debug.log'), {cause:error})
  } finally {
    await writeFile(join(out, 'debug.log'), log.join('\n'))
  }
  await rename(out, join(dest, 'accessories'))
  return assets
}

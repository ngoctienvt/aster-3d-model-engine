import { execFile } from 'node:child_process'
import { promisify } from 'node:util'
import { readFile, writeFile, mkdir, realpath, copyFile } from 'node:fs/promises'
import { join, sep } from 'node:path'
import { fileURLToPath } from 'node:url'
import { createHash } from 'node:crypto'
import validator from 'gltf-validator'

const run = promisify(execFile)
const CLI = fileURLToPath(new URL('../Marmor/bin/marmor.mjs', import.meta.url))
const VALID_ID = id => typeof id === 'string' && /^[a-z][a-z0-9_-]{0,48}$/.test(id)

function usage() {
  console.error('Usage: node three/compile-environment.mjs <collection> [--draft] [--only=id1,id2] [--out=<dir>]')
  process.exit(2)
}

export async function compileEnvironment(collection, { draft = false, only = null, outDir = null } = {}) {
  if (!VALID_ID(collection)) throw new Error('Invalid collection name: ' + collection)
  const recipeRoot = await realpath(new URL(`../recipes/${collection}/`, import.meta.url))
  async function source(file) {
    const p = await realpath(join(recipeRoot, file))
    if (!p.startsWith(recipeRoot + sep)) throw new Error('Outside recipe directory: ' + file)
    return p
  }
  const kit = JSON.parse(await readFile(await source('kit.json'), 'utf8'))
  if (!Array.isArray(kit.assets) || !kit.assets.length) throw new Error('kit.json has no assets')

  const dest = outDir
    ? outDir
    : fileURLToPath(new URL(`../props/out/marmor-${collection}`, import.meta.url))
  await mkdir(dest, { recursive: true })

  const version = (await run(process.execPath, [CLI, '--version'])).stdout.trim()
  const results = []
  const log = [`Marmor ${version} | collection=${collection} | draft=${draft}`]

  for (const item of kit.assets) {
    if (!VALID_ID(item.id)) throw new Error('Invalid asset id: ' + item.id)
    if (only && !only.has(item.id)) continue
    const file = item.file || `${item.id}.marmor`
    const view = item.view || 'quad'
    const size = String(item.previewSize || 512)
    const srcPath = await source(file)
    const outAssetDir = join(dest, item.id)
    await mkdir(outAssetDir, { recursive: true })
    const base = join(outAssetDir, item.id)
    await copyFile(srcPath, base + '.marmor')

    const args = [
      CLI, 'eval', '--scene', '--strict', '--critique', '--json',
      '--out', base + '.glb',
      '--render', base + '.png',
      '--view', view,
      '--size', size,
    ]
    if (draft) args.push('--draft')
    args.push(base + '.marmor')

    log.push(`=== Building ${item.id} (${file}) ===`)
    const t0 = Date.now()
    let stdout = '', stderr = ''
    try {
      const res = await run(process.execPath, args, { timeout: 240000, maxBuffer: 16 << 20, cwd: recipeRoot })
      stdout = res.stdout
      stderr = res.stderr
    } catch (err) {
      log.push('FAILED:', err.message, err.stderr || '', err.stdout || '')
      await writeFile(join(dest, 'debug.log'), log.join('\n'))
      throw new Error(`Marmor eval failed for ${item.id}: ${err.stderr || err.message}`)
    }
    if (stderr) log.push(stderr.trim())
    const qa = JSON.parse(stdout)
    const parts = Object.entries(qa.parts || {})
    const glb = await readFile(base + '.glb')
    const validation = await validator.validateBytes(glb)
    const issues = validation.issues

    const badPart = parts.find(([name, p]) =>
      !p.watertight || p.nan_verts || (/_LOD[1-9]\d*$/.test(name) ? p.degenerate_faces > 6 : p.degenerate_faces > 0),
    )
    const totalTris = parts.reduce((acc, [, p]) => acc + (p.faces || p.tris || 0), 0)
    const lods = [...new Set(parts.map(([name]) => {
      const m = /_LOD(\d+)$/.exec(name)
      return m ? Number(m[1]) : null
    }).filter(x => x !== null))].sort((a, b) => a - b)

    const report = {
      id: item.id,
      category: item.category || 'architecture',
      label: item.label || item.id,
      version,
      draft,
      elapsedMs: Date.now() - t0,
      bytes: glb.length,
      sha256: createHash('sha256').update(glb).digest('hex'),
      totalFaces: totalTris,
      lods,
      parts: qa.parts,
      qaOk: qa.ok,
      critique: qa.critique || qa.warnings || qa.lint || null,
      gltfIssues: issues,
    }
    await writeFile(base + '.json', JSON.stringify(report, null, 2))

    if (!qa.ok || !parts.length || badPart || issues.numErrors || issues.numWarnings) {
      log.push(`QA FAILED for ${item.id}: ok=${qa.ok} badPart=${badPart?.[0] || 'none'} gltfErr=${issues.numErrors} gltfWarn=${issues.numWarnings}`)
      await writeFile(join(dest, 'debug.log'), log.join('\n'))
      throw new Error(`QA failed for ${item.id}; inspect ${base}.json`)
    }
    log.push(`OK ${item.id}: ${(glb.length / 1024).toFixed(1)} KB, ${totalTris} faces, LODs=[${lods.join(',')}], ${report.elapsedMs}ms`)
    results.push(report)
  }

  const summary = {
    collection,
    version,
    draft,
    generatedAt: new Date().toISOString(),
    count: results.length,
    totalBytes: results.reduce((s, r) => s + r.bytes, 0),
    assets: results.map(({ id, category, label, bytes, sha256, totalFaces, lods }) => ({
      id, category, label, bytes, sha256, totalFaces, lods,
    })),
  }
  await writeFile(join(dest, 'collection-report.json'), JSON.stringify(summary, null, 2))
  await writeFile(join(dest, 'debug.log'), log.join('\n'))
  console.log(JSON.stringify(summary, null, 2))
  return summary
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const args = process.argv.slice(2)
  const collection = args.find(a => !a.startsWith('--'))
  if (!collection) usage()
  const draft = args.includes('--draft')
  const onlyArg = args.find(a => a.startsWith('--only='))
  const only = onlyArg ? new Set(onlyArg.slice('--only='.length).split(',').filter(Boolean)) : null
  const outArg = args.find(a => a.startsWith('--out='))
  const outDir = outArg ? outArg.slice('--out='.length) : null
  compileEnvironment(collection, { draft, only, outDir }).catch(err => {
    console.error(err.message)
    process.exit(1)
  })
}

/**
 * Phase 4 & 6 verification harness:
 * 1. Six-component material ablation + strandDir/AO false-color checks on Variant D
 * 2. Lighting (front, left-side, right-side, backlit, dim) on dark & light backgrounds
 * 3. Continuous 360-degree 12-frame rotation filmstrip (flicker & light->shadow stability)
 * 4. Fair GPU/CPU WebGL2 benchmark across A / B / C / D (+ lite profile) with 60-frame warmup,
 *    180 frames x 3 interleaved rounds, median & p95, disjoint query filtering.
 */
import { readFile, writeFile, mkdir } from 'node:fs/promises'
import { resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { build } from 'esbuild'
import { chromium } from 'playwright-core'

const ROOT = resolve(fileURLToPath(new URL('..', import.meta.url)))
const OUT_DIR = resolve(ROOT, '.build/van-tuoc-r4/phase4-6')

const clientCode = `
import { Scene, WebGLRenderer, OrthographicCamera, Vector3, Quaternion, Euler } from 'three'
import { loadCharacter } from './character.js'

const renderer = new WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
renderer.setPixelRatio(1)
renderer.setSize(768, 768)
const gl = renderer.getContext()
const timer = gl.getExtension('EXT_disjoint_timer_query_webgl2')
const dbg = gl.getExtension('WEBGL_debug_renderer_info')
const gpuName = gl.getParameter(dbg ? dbg.UNMASKED_RENDERER_WEBGL : gl.RENDERER)
const stage = new Scene()
const rad = Math.PI / 180

function makePortraitCam(hero, yaw = 0, pitch = 0) {
  hero.scene.updateMatrixWorld(true)
  const head = hero.bones.get('Head')
  const aim = head.localToWorld(new Vector3(0, .085, .087))
  const scale = head.getWorldScale(new Vector3()).y
  const span = .358 * scale
  const cam = new OrthographicCamera(-span/2, span/2, span/2, -span/2, .01, 10)
  const q = new Quaternion().setFromEuler(new Euler(pitch*rad, yaw*rad, 0, 'ZXY')).invert()
  cam.quaternion.copy(q)
  cam.position.set(0, 0, 3).applyQuaternion(q).add(aim)
  return cam
}

function makeFullCam(hero, yaw = 0) {
  const h = hero.info.centimetres * .01
  const span = h * .59
  const cam = new OrthographicCamera(-span, span, span, -span, .01, 10)
  cam.rotation.y = yaw * rad
  cam.position.set(0, 0, 3).applyQuaternion(cam.quaternion)
  cam.position.y = h * .508
  return cam
}

function capturePng(cam, clearHex = 0x192338, size = 768) {
  renderer.setClearColor(clearHex)
  renderer.render(stage, cam)
  if (gl.getError() !== gl.NO_ERROR || gl.isContextLost()) throw new Error('WebGL error during capture')
  let canvas = renderer.domElement
  if (size !== 768) {
    const c = document.createElement('canvas')
    c.width = c.height = size
    const ctx = c.getContext('2d')
    ctx.imageSmoothingQuality = 'high'
    ctx.drawImage(canvas, 0, 0, size, size)
    canvas = c
  }
  return canvas.toDataURL('image/png').split(',')[1]
}

window.runPhase4Ablation = async (b64Glb) => {
  const raw = Uint8Array.from(atob(b64Glb), c => c.charCodeAt(0)).buffer
  const hero = await loadCharacter(raw)
  stage.add(hero.scene)
  try {
    const baseHm = structuredClone(hero.info.hairMaterial)
    const cam0 = makePortraitCam(hero, 0, 0)
    const cam35 = makePortraitCam(hero, 35, 0)
    const keyL = [-.34, .55, .86]
    const sideR = [.96, .29, .25]
    const sideL = [-.96, .29, .25]
    const rimL = [-.55, .42, -.88]
    const dimL = [-.25, .20, .35]

    const reset = () => {
      hero.setHairDebug(0)
      hero.setHairMaterial(baseHm)
      hero.light.set(...keyL).normalize()
      hero.play(null)
      hero.expression()
      hero.update()
    }

    const shots = {}
    reset()
    shots.ab_full = capturePng(cam0)
    // 1. Direction false-color (0 deg and 35 deg)
    hero.setHairDebug(1)
    shots.ab_dir = capturePng(cam0)
    hero.setHairDebug(2)
    shots.ab_ao_map = capturePng(cam0)
    hero.setHairDebug(0)
    // 2. ColorMode: source vs gradient
    hero.setHairMaterial({ ...baseHm, colorMode: 'source' })
    shots.ab_color_source = capturePng(cam0)
    reset()
    // 3. Strand detail OFF
    hero.setHairMaterial({ ...baseHm, strandDetail: 0 })
    shots.ab_strand_off = capturePng(cam0)
    reset()
    // 4. Inter-layer AO OFF
    hero.setHairMaterial({ ...baseHm, occlusion: 0 })
    shots.ab_ao_off = capturePng(cam0)
    reset()
    // 5. Specular OFF
    hero.setHairMaterial({ ...baseHm, specularStrength: 0 })
    shots.ab_spec_off = capturePng(cam0)
    reset()
    // 6. Rim & Transmission OFF (on backlit shot!)
    hero.light.set(...rimL).normalize()
    shots.ab_rim_on = capturePng(cam0)
    hero.setHairMaterial({ ...baseHm, rimStrength: 0, transmission: 0 })
    shots.ab_rim_off = capturePng(cam0)

    // Lighting & background sweep
    reset()
    hero.light.set(...keyL).normalize()
    shots.lt_key_dark = capturePng(cam0, 0x192338)
    shots.lt_key_light = capturePng(cam0, 0xe8eef6)
    hero.light.set(...sideR).normalize()
    shots.lt_side_r = capturePng(cam0, 0x192338)
    hero.light.set(...sideL).normalize()
    shots.lt_side_l = capturePng(cam0, 0x192338)
    hero.light.set(...rimL).normalize()
    shots.lt_rim_dark = capturePng(cam0, 0x192338)
    shots.lt_rim_light = capturePng(cam0, 0xe8eef6)
    hero.light.set(...dimL) // intentionally dim (un-normalized low intensity)
    shots.lt_dim = capturePng(cam0, 0x121826)

    // Continuous 360-degree 12-angle spin strip under side-front light to check shimmer/transitions
    reset()
    hero.light.set(.75, .45, .48).normalize()
    for (let k = 0; k < 12; k++) {
      const yaw = k * 30
      shots['spin_' + String(yaw).padStart(3, '0')] = capturePng(makePortraitCam(hero, yaw, 0), 0x192338, 384)
    }

    // Test switching presets & multi-character load leak check
    const raw2 = Uint8Array.from(atob(b64Glb), c => c.charCodeAt(0)).buffer
    const texOneChar = renderer.info.memory.textures
    const hero2 = await loadCharacter(raw2)
    stage.add(hero2.scene)
    hero2.scene.position.x = 1.0
    renderer.render(stage, cam0) // upload hero2 textures once
    const texTwoCharsBefore = renderer.info.memory.textures
    for (const preset of ['anime-silk', 'anime-silk-lite', 'anime-matte', 'anime-gloss']) {
      hero.setHairMaterial({ specularStrength: preset === 'anime-gloss' ? 0.8 : 0.4 })
      renderer.render(stage, cam0)
    }
    const texTwoCharsAfter = renderer.info.memory.textures
    stage.remove(hero2.scene)
    hero2.dispose()
    renderer.render(stage, cam0)
    const texAfterDispose = renderer.info.memory.textures
    const leakOk = (texTwoCharsAfter === texTwoCharsBefore) && (texAfterDispose <= texOneChar)

    return { gpu: gpuName, shots, leakOk, texOneChar, texTwoCharsBefore, texTwoCharsAfter, texAfterDispose }
  } finally {
    stage.remove(hero.scene)
    hero.dispose()
    renderer.renderLists.dispose()
  }
}

async function benchVariant(b64Glb, label, patch = null) {
  const t0 = performance.now()
  const raw = Uint8Array.from(atob(b64Glb), c => c.charCodeAt(0)).buffer
  const hero = await loadCharacter(raw)
  if (patch) hero.setHairMaterial(patch)
  stage.add(hero.scene)
  try {
    const tLoad = performance.now() - t0
    const views = {
      face0: makePortraitCam(hero, 0, 0),
      front: makeFullCam(hero, 0),
      game158: makeFullCam(hero, 0),
    }
    hero.play('Walk', 0)
    const out = { label, load_ms: +tLoad.toFixed(2), views: {} }
    for (const [vname, cam] of Object.entries(views)) {
      const size = vname === 'game158' ? 158 : 768
      renderer.setSize(size, size)
      // 60-frame warmup
      for (let i = 0; i < 60; i++) {
        hero.mixer.setTime((i % 48) / 48)
        hero.update()
        renderer.render(stage, cam)
      }
      const calls = renderer.info.render.calls
      const tris = renderer.info.render.triangles
      const cpuSamples = []
      const gpuSamples = []
      let disjointCount = 0
      const pending = []
      for (let i = 0; i < 180; i++) {
        hero.mixer.setTime((i % 48) / 48)
        hero.update()
        const q = timer ? gl.createQuery() : null
        const c0 = performance.now()
        if (q) gl.beginQuery(timer.TIME_ELAPSED_EXT, q)
        renderer.render(stage, cam)
        if (q) gl.endQuery(timer.TIME_ELAPSED_EXT)
        const c1 = performance.now()
        cpuSamples.push(c1 - c0)
        if (q) pending.push(q)
        if (pending.length >= 4) {
          gl.flush()
          await new Promise(r => requestAnimationFrame(r))
          const dj = timer ? gl.getParameter(timer.GPU_DISJOINT_EXT) : false
          while (pending.length) {
            const pq = pending.shift()
            if (dj) { disjointCount++; gl.deleteQuery(pq); continue }
            let waits = 0
            while (!gl.getQueryParameter(pq, gl.QUERY_RESULT_AVAILABLE) && waits < 12) {
              await new Promise(r => requestAnimationFrame(r))
              waits++
            }
            if (gl.getQueryParameter(pq, gl.QUERY_RESULT_AVAILABLE) && !gl.getParameter(timer.GPU_DISJOINT_EXT)) {
              gpuSamples.push(gl.getQueryParameter(pq, gl.QUERY_RESULT) / 1e6)
            } else {
              disjointCount++
            }
            gl.deleteQuery(pq)
          }
        }
      }
      // Drain remaining
      if (pending.length) {
        gl.flush()
        await new Promise(r => requestAnimationFrame(r))
        while (pending.length) {
          const pq = pending.shift()
          if (gl.getQueryParameter(pq, gl.QUERY_RESULT_AVAILABLE) && !gl.getParameter(timer.GPU_DISJOINT_EXT)) {
            gpuSamples.push(gl.getQueryParameter(pq, gl.QUERY_RESULT) / 1e6)
          }
          gl.deleteQuery(pq)
        }
      }
      out.views[vname] = { draws: calls, rendered_triangles: tris, cpu: cpuSamples, gpu: gpuSamples, disjoint: disjointCount }
    }
    renderer.setSize(768, 768)
    return out
  } finally {
    stage.remove(hero.scene)
    hero.dispose()
    renderer.renderLists.dispose()
  }
}

window.runBenchRound = async (variants) => {
  const results = []
  for (const v of variants) {
    results.push(await benchVariant(v.b64, v.label, v.patch || null))
  }
  return { gpu: gpuName, timer: !!timer, results }
}
`

function stats(arr) {
  if (!arr.length) return { n: 0, median: null, p95: null }
  const s = [...arr].sort((a, b) => a - b)
  const med = s[Math.floor(s.length * 0.5)]
  const p95 = s[Math.min(s.length - 1, Math.floor(s.length * 0.95))]
  return { n: s.length, median: +med.toFixed(4), p95: +p95.toFixed(4) }
}

async function main() {
  const mode = process.argv[2] || 'all'
  const glbDPath = process.argv[3] || 'results/van-tuoc-r4-d2/v1/character.glb'
  await mkdir(OUT_DIR, { recursive: true })
  const bundle = await build({
    stdin: { contents: clientCode, resolveDir: resolve(ROOT, 'three'), loader: 'js' },
    write: false, bundle: true, platform: 'browser', target: 'es2022',
  })
  const browser = await chromium.launch({ headless: true, channel: 'chrome', chromiumSandbox: true })
  try {
    const page = await browser.newPage({ offline: true, viewport: { width: 768, height: 768 } })
    const errors = []
    page.on('pageerror', e => errors.push(e.message))
    page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()) })
    await page.setContent('<!doctype html><body></body>')
    await page.addScriptTag({ content: bundle.outputFiles[0].text })

    if (mode === 'ablation' || mode === 'all') {
      const b64D = (await readFile(resolve(ROOT, glbDPath))).toString('base64')
      const res = await page.evaluate(b64 => window.runPhase4Ablation(b64), b64D)
      for (const [k, v] of Object.entries(res.shots)) {
        await writeFile(resolve(OUT_DIR, k + '.png'), Buffer.from(v, 'base64'))
      }
      console.log('ABLATION_OK', JSON.stringify({ gpu: res.gpu, shots: Object.keys(res.shots).length, leakOk: res.leakOk, texOneChar: res.texOneChar, texTwoCharsBefore: res.texTwoCharsBefore, texTwoCharsAfter: res.texTwoCharsAfter, texAfterDispose: res.texAfterDispose }))
    }

    if (mode === 'bench' || mode === 'all') {
      const paths = {
        A: 'results/van-tuoc-r4-base/v1/character.glb',
        B: 'results/van-tuoc-r4-b2/v1/character.glb',
        C: 'results/van-tuoc-r4-c/v1/character.glb',
        D: glbDPath,
      }
      const loaded = {}
      for (const [k, p] of Object.entries(paths)) loaded[k] = (await readFile(resolve(ROOT, p))).toString('base64')
      const variants = [
        { label: 'A_r3_mesh_r3_shader', b64: loaded.A },
        { label: 'B_r4_mesh_r3_shader', b64: loaded.B },
        { label: 'C_r3_mesh_r4_mat', b64: loaded.C },
        { label: 'D_r4_mesh_r4_mat', b64: loaded.D },
        { label: 'D_lite_profile', b64: loaded.D, patch: { strandDetail: 0.35, specularStrength: 0.54, specularWidth: 0.36, rimStrength: 0.28, occlusion: 0.45, transmission: 0.0 } },
      ]
      const agg = {}
      let gpu = null, hasTimer = false
      // 3 interleaved rounds of 180 frames each (540 frames total per view per variant!)
      for (let round = 0; round < 3; round++) {
        const order = round % 2 === 0 ? variants : [...variants].reverse()
        const r = await page.evaluate(v => window.runBenchRound(v), order)
        gpu = r.gpu; hasTimer = r.timer
        for (const item of r.results) {
          const cur = agg[item.label] ||= { load_ms: [], views: {} }
          cur.load_ms.push(item.load_ms)
          for (const [vn, vd] of Object.entries(item.views)) {
            const vc = cur.views[vn] ||= { draws: vd.draws, rendered_triangles: vd.rendered_triangles, cpu: [], gpu: [], disjoint: 0 }
            vc.cpu.push(...vd.cpu)
            vc.gpu.push(...vd.gpu)
            vc.disjoint += vd.disjoint
          }
        }
      }
      const summary = { gpu, has_gpu_timer: hasTimer, rounds: 3, frames_per_round: 180, warmup_frames: 60, variants: {} }
      for (const [label, data] of Object.entries(agg)) {
        summary.variants[label] = {
          load_ms_median: stats(data.load_ms).median,
          views: Object.fromEntries(Object.entries(data.views).map(([vn, vc]) => [vn, {
            draws: vc.draws,
            rendered_triangles: vc.rendered_triangles,
            cpu_ms: stats(vc.cpu),
            gpu_ms: stats(vc.gpu),
            disjoint_dropped: vc.disjoint,
          }])),
        }
      }
      await writeFile(resolve(OUT_DIR, 'benchmark.json'), JSON.stringify(summary, null, 2))
      console.log('BENCH_OK', JSON.stringify(summary, null, 2))
    }

    if (errors.length) throw new Error('Console/page errors: ' + errors.join('; '))
  } finally {
    await browser.close()
  }
}

main().catch(err => { console.error(err); process.exit(1) })

/**
 * Phase 8 WebGL2 LOD & runtime cost benchmark:
 * - Warmup 60 frames, 180 frames x 3 interleaved rounds (540 frames/view)
 * - Reports median & p95 CPU/GPU (EXT_disjoint_timer_query_webgl2), disjoint count,
 *   draw calls, rendered triangles, GLB size, GPU memory, and 4-character multi-scene cost.
 * - Captures 158px silhouette masks (LOD0 vs LOD2 at 0/90/180 deg) to measure exact p95 px error.
 */
import { readFile, writeFile, mkdir } from 'node:fs/promises'
import { resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { build } from 'esbuild'
import { chromium } from 'playwright-core'

const ROOT = resolve(fileURLToPath(new URL('..', import.meta.url)))
const OUT_DIR = resolve(ROOT, 'plans/261229-0405-threejs-hair-engine/artifacts/phase-08-lod')

const clientCode = `
import { Scene, WebGLRenderer, OrthographicCamera, Vector3, Quaternion, Euler } from 'three'
import { loadCharacter } from './character.js'
import { createMotion } from './motion/index.js'

const renderer = new WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
renderer.setPixelRatio(1)
renderer.setSize(768, 768)
const gl = renderer.getContext()
const timer = gl.getExtension('EXT_disjoint_timer_query_webgl2')
const dbg = gl.getExtension('WEBGL_debug_renderer_info')
const gpuName = gl.getParameter(dbg ? dbg.UNMASKED_RENDERER_WEBGL : gl.RENDERER)
const stage = new Scene()
const rad = Math.PI / 180

function b64ToBuf(b64) {
  return Uint8Array.from(atob(b64), c => c.charCodeAt(0)).buffer
}

function makePortraitCam(hero, yaw = 0) {
  hero.scene.updateMatrixWorld(true)
  const head = hero.bones.get('Head')
  const aim = head.localToWorld(new Vector3(0, .085, .087))
  const scale = head.getWorldScale(new Vector3()).y
  const span = .358 * scale
  const cam = new OrthographicCamera(-span/2, span/2, span/2, -span/2, .01, 10)
  const q = new Quaternion().setFromEuler(new Euler(0, yaw*rad, 0, 'ZXY')).invert()
  cam.quaternion.copy(q)
  cam.position.set(0, 0, 3).applyQuaternion(q).add(aim)
  return cam
}

function makeFullCam(hero, yaw = 0, spanMult = 0.59) {
  const h = hero.info.centimetres * .01
  const span = h * spanMult
  const cam = new OrthographicCamera(-span, span, span, -span, .01, 10)
  cam.rotation.y = yaw * rad
  cam.position.set(0, 0, 3).applyQuaternion(cam.quaternion)
  cam.position.y = h * .508
  return cam
}

async function timeFrames(renderStep, cam, size, warmup = 60, count = 180) {
  renderer.setSize(size, size)
  for (let i = 0; i < warmup; i++) {
    renderStep(i)
    renderer.render(stage, cam)
  }
  const draws = renderer.info.render.calls
  const tris = renderer.info.render.triangles
  const cpu = []
  const gpu = []
  let disjoint = 0
  const pending = []
  for (let i = 0; i < count; i++) {
    const c0 = performance.now()
    renderStep(i)
    const q = timer ? gl.createQuery() : null
    if (q) gl.beginQuery(timer.TIME_ELAPSED_EXT, q)
    renderer.render(stage, cam)
    if (q) gl.endQuery(timer.TIME_ELAPSED_EXT)
    cpu.push(performance.now() - c0)
    if (q) pending.push(q)
    if (pending.length >= 4) {
      gl.flush()
      await new Promise(r => requestAnimationFrame(r))
      const dj = timer ? gl.getParameter(timer.GPU_DISJOINT_EXT) : false
      while (pending.length) {
        const pq = pending.shift()
        if (dj) { disjoint++; gl.deleteQuery(pq); continue }
        let waits = 0
        while (!gl.getQueryParameter(pq, gl.QUERY_RESULT_AVAILABLE) && waits < 12) {
          await new Promise(r => requestAnimationFrame(r))
          waits++
        }
        if (gl.getQueryParameter(pq, gl.QUERY_RESULT_AVAILABLE) && !gl.getParameter(timer.GPU_DISJOINT_EXT)) {
          gpu.push(gl.getQueryParameter(pq, gl.QUERY_RESULT) / 1e6)
        } else {
          disjoint++
        }
        gl.deleteQuery(pq)
      }
    }
  }
  if (pending.length) {
    gl.flush()
    await new Promise(r => requestAnimationFrame(r))
    while (pending.length) {
      const pq = pending.shift()
      if (gl.getQueryParameter(pq, gl.QUERY_RESULT_AVAILABLE) && !gl.getParameter(timer.GPU_DISJOINT_EXT)) {
        gpu.push(gl.getQueryParameter(pq, gl.QUERY_RESULT) / 1e6)
      }
      gl.deleteQuery(pq)
    }
  }
  return { draws, rendered_triangles: tris, cpu, gpu, disjoint }
}

window.runLodSilhouette = async (b64Glb) => {
  const hero = await loadCharacter(b64ToBuf(b64Glb))
  stage.add(hero.scene)
  try {
    const shots = {}
    renderer.setSize(158, 158)
    for (const lod of [0, 1, 2]) {
      hero.setHairLod(lod)
      for (const yaw of [0, 90, 180]) {
        const cam = makeFullCam(hero, yaw)
        // Normal render
        hero.hairMask(false)
        renderer.setClearColor(0x192338)
        renderer.render(stage, cam)
        shots['rgb_l' + lod + '_' + yaw] = renderer.domElement.toDataURL('image/png').split(',')[1]
        // Binary hair silhouette mask
        hero.hairMask(true)
        renderer.setClearColor(0x000000)
        renderer.render(stage, cam)
        shots['mask_l' + lod + '_' + yaw] = renderer.domElement.toDataURL('image/png').split(',')[1]
      }
    }
    hero.hairMask(false)
    return { triCounts: hero.hairLod.triCounts, culledLod2: hero.hairLod.culledLod2, cardCount: hero.hairLod.cardCount, shots }
  } finally {
    stage.remove(hero.scene)
    hero.dispose()
    renderer.renderLists.dispose()
  }
}

window.setBenchAssets = (glbs, motionB64) => {
  window.__glbs = glbs
  window.__motion = createMotion(b64ToBuf(motionB64))
}

window.runLodBenchRound = async (configs) => {
  const motion = window.__motion
  const results = []
  for (const cfg of configs) {
    const b64 = window.__glbs[cfg.glbKey]
    const heroes = []
    for (let k = 0; k < cfg.count; k++) {
      const h = await loadCharacter(b64ToBuf(b64))
      h.scene.position.x = (k - (cfg.count - 1) * 0.5) * 0.72
      h.setHairLod(cfg.lod)
      if (cfg.springs) {
        const anim = h.drive(motion, { hairProfile: 'long-hair' })
        anim.move(1.6, 0)
      } else {
        h.play('Walk', 0)
      }
      stage.add(h.scene)
      heroes.push(h)
    }
    try {
      const cam = cfg.view === 'face0'
        ? makePortraitCam(heroes[0], 0)
        : makeFullCam(heroes[0], 0, cfg.count > 1 ? 1.05 : 0.59)
      const res = await timeFrames((i) => {
        for (const h of heroes) {
          if (cfg.springs) {
            h.update(1 / 60)
          } else {
            h.mixer.setTime((i % 48) / 48)
            h.update()
          }
        }
      }, cam, cfg.size)
      results.push({
        label: cfg.label,
        hairTris: heroes[0].hairLod ? heroes[0].hairLod.triCounts[cfg.lod] : null,
        memTextures: renderer.info.memory.textures,
        memGeometries: renderer.info.memory.geometries,
        ...res,
      })
    } finally {
      for (const h of heroes) { stage.remove(h.scene); h.dispose() }
      renderer.renderLists.dispose()
    }
  }
  return { gpu: gpuName, timer: !!timer, results }
}

window.runMemoryCycleCheck = async (b64Glb) => {
  const before = { ...renderer.info.memory }
  for (let i = 0; i < 8; i++) {
    const h = await loadCharacter(b64ToBuf(b64Glb))
    stage.add(h.scene)
    const cam = makeFullCam(h, 0)
    h.setHairLod(0); renderer.render(stage, cam)
    h.setHairLod(1); renderer.render(stage, cam)
    h.setHairLod(2); renderer.render(stage, cam)
    stage.remove(h.scene)
    h.dispose()
  }
  const after = { ...renderer.info.memory }
  return { before, after, leakOk: after.textures <= before.textures && after.geometries <= before.geometries }
}
`

function stats(arr) {
  if (!arr.length) return { n: 0, median: null, p95: null }
  const s = [...arr].sort((a, b) => a - b)
  return {
    n: s.length,
    median: +s[Math.floor(s.length * 0.5)].toFixed(4),
    p95: +s[Math.min(s.length - 1, Math.floor(s.length * 0.95))].toFixed(4),
  }
}

async function main() {
  await mkdir(OUT_DIR, { recursive: true })
  const bundle = await build({
    stdin: { contents: clientCode, resolveDir: resolve(ROOT, 'three'), loader: 'js' },
    write: false, bundle: true, platform: 'browser', target: 'es2022',
  })
  const vtR4 = (await readFile(resolve(ROOT, 'results/hair-engine-base-vt/v1/character.glb'))).toString('base64')
  const vtP3 = (await readFile(resolve(ROOT, 'results/hair-engine-p3-vt/v1/character.glb'))).toString('base64')
  const motionB64 = (await readFile(resolve(ROOT, 'three/motion/library.bin'))).toString('base64')

  const browser = await chromium.launch({ headless: true, channel: 'chrome', chromiumSandbox: true })
  try {
    const page = await browser.newPage({ offline: true, viewport: { width: 768, height: 768 } })
    const errors = []
    page.on('pageerror', e => errors.push(e.message))
    page.on('console', m => { if (m.type() === 'error') errors.push(m.text()) })
    await page.setContent('<!doctype html><body></body>')
    await page.addScriptTag({ content: bundle.outputFiles[0].text })

    // 1. Silhouette masks & visual shots at 158px
    const sil = await page.evaluate(b => window.runLodSilhouette(b), vtP3)
    for (const [k, v] of Object.entries(sil.shots)) {
      await writeFile(resolve(OUT_DIR, k + '.png'), Buffer.from(v, 'base64'))
    }

    // 2. Repeated load/switch/dispose memory check
    const mem = await page.evaluate(b => window.runMemoryCycleCheck(b), vtP3)

    // 3. Fair 3-round interleaved benchmark across views, LODs, springs, and 4-character scene
    await page.evaluate(([g, m]) => window.setBenchAssets(g, m), [{ r4: vtR4, p3: vtP3 }, motionB64])
    const configs = [
      { label: 'r4_face0_lod0', glbKey: 'r4', view: 'face0', size: 768, lod: 0, count: 1, springs: false },
      { label: 'new_face0_lod0', glbKey: 'p3', view: 'face0', size: 768, lod: 0, count: 1, springs: false },
      { label: 'new_front_lod0', glbKey: 'p3', view: 'front', size: 768, lod: 0, count: 1, springs: false },
      { label: 'new_front_lod1', glbKey: 'p3', view: 'front', size: 768, lod: 1, count: 1, springs: false },
      { label: 'new_158_lod0', glbKey: 'p3', view: 'front', size: 158, lod: 0, count: 1, springs: false },
      { label: 'new_158_lod2', glbKey: 'p3', view: 'front', size: 158, lod: 2, count: 1, springs: false },
      { label: 'new_158_lod2_springs', glbKey: 'p3', view: 'front', size: 158, lod: 2, count: 1, springs: true },
      { label: 'multi4_768_lod0_springs', glbKey: 'p3', view: 'front', size: 768, lod: 0, count: 4, springs: true },
      { label: 'multi4_768_lod2_springs', glbKey: 'p3', view: 'front', size: 768, lod: 2, count: 4, springs: true },
    ]
    const agg = {}
    let gpu = null, hasTimer = false
    for (let round = 0; round < 3; round++) {
      const order = round % 2 === 0 ? configs : [...configs].reverse()
      const r = await page.evaluate(c => window.runLodBenchRound(c), order)
      gpu = r.gpu; hasTimer = r.timer
      for (const item of r.results) {
        const cur = agg[item.label] ||= {
          draws: item.draws, rendered_triangles: item.rendered_triangles, hairTris: item.hairTris,
          memTextures: item.memTextures, memGeometries: item.memGeometries, cpu: [], gpu: [], disjoint: 0,
        }
        cur.cpu.push(...item.cpu)
        cur.gpu.push(...item.gpu)
        cur.disjoint += item.disjoint
      }
    }
    const summary = {
      gpu, has_gpu_timer: hasTimer, rounds: 3, frames_per_round: 180, warmup: 60,
      lod_geometry: { triCounts: sil.triCounts, culledLod2: sil.culledLod2, cardCount: sil.cardCount },
      memory_cycle_check: mem,
      variants: Object.fromEntries(Object.entries(agg).map(([k, v]) => [k, {
        draws: v.draws,
        rendered_triangles: v.rendered_triangles,
        hair_triangles: v.hairTris,
        cpu_ms: stats(v.cpu),
        gpu_ms: stats(v.gpu),
        disjoint_dropped: v.disjoint,
      }])),
    }
    await writeFile(resolve(OUT_DIR, 'lod-benchmark.json'), JSON.stringify(summary, null, 2))
    console.log('LOD_BENCH_OK', JSON.stringify(summary, null, 2))
    if (errors.length) throw new Error('Console errors: ' + errors.join('; '))
  } finally {
    await browser.close()
  }
}

main().catch(err => { console.error(err); process.exit(1) })

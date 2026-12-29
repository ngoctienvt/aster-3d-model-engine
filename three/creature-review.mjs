/**
 * Universal Three.js visual reviewer, gltf-validator gate, motion auditor, and offline viewer generator
 * for Aster Atelier creatures.
 *
 * Usage:
 *   node three/creature-review.mjs <name> [--max-bytes 3000000]
 */
import { createRequire } from 'node:module'
import { readFileSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import assert from 'node:assert/strict'

const require = createRequire(new URL('./package.json', import.meta.url))
const args = process.argv.slice(2)
const name = args[0]
assert.ok(name, 'Usage: node three/creature-review.mjs <name> [--max-bytes N]')
const maxBytesIdx = args.indexOf('--max-bytes')
const maxBytes = maxBytesIdx >= 0 ? Number(args[maxBytesIdx + 1]) : 6_000_000

const dir = fileURLToPath(new URL(`../props/out/${name}/next/game/`, import.meta.url))
const glbPath = `${dir}${name}.glb`
const clipsPath = `${dir}${name}.clips.json`
const bytes = readFileSync(glbPath)
const meta = JSON.parse(readFileSync(clipsPath, 'utf8'))
const events = meta.events || {}

// 1. gltf-validator gate (0 errors, 0 warnings)
const validation = await require('gltf-validator').validateBytes(bytes)
writeFileSync(`${dir}validation.json`, JSON.stringify(validation, null, 2))
assert.equal(validation.issues.numErrors, 0, `gltf-validator errors: ${validation.issues.numErrors}`)
assert.equal(validation.issues.numWarnings, 0, `gltf-validator warnings: ${validation.issues.numWarnings}`)
assert.ok(bytes.length <= maxBytes, `GLB too large: ${bytes.length} > ${maxBytes}`)

// 2. Bundle Three.js + GLTFLoader + OrbitControls for headless renders & offline viewer
const threeDir = fileURLToPath(new URL('./', import.meta.url))
const bundle = require('esbuild').buildSync({
  stdin: {
    contents: "import * as T from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'; import { OrbitControls } from 'three/addons/controls/OrbitControls.js'; Object.assign(window, { T, GLTFLoader, OrbitControls });",
    resolveDir: threeDir,
  },
  bundle: true,
  write: false,
})

const browser = await require('playwright-core').chromium.launch({
  channel: 'chrome',
  headless: true,
  chromiumSandbox: true,
})

try {
  const page = await browser.newPage({ offline: true })
  await page.addScriptTag({ content: bundle.outputFiles[0].text })

  const { stats, images } = await page.evaluate(async ({ data, meta, events }) => {
    const raw = Uint8Array.from(atob(data), (c) => c.charCodeAt(0)).buffer
    const { scene, animations } = await new GLTFLoader().parseAsync(raw, '')
    const get = (n) => scene.getObjectByName(n)
    const mixer = new T.AnimationMixer(scene)

    const restBox = new T.Box3().setFromObject(scene, true)
    const size = restBox.getSize(new T.Vector3())
    const center = restBox.getCenter(new T.Vector3())
    const h = Math.max(size.y, 0.5)
    const halfSpan = Math.max(size.x, size.y, size.z) * 0.62

    // Gather skeleton & material info
    let joints = 0
    const materials = new Set()
    scene.traverse((o) => {
      if (o.isSkinnedMesh && o.skeleton) joints = Math.max(joints, o.skeleton.bones.length)
      if (o.isMesh && o.material) materials.add(o.material.name)
    })
    const sockets = (meta.sockets || []).map((s) => {
      const node = get(s)
      return [s, Boolean(node), node?.parent?.name ?? null]
    })
    const attachments = (meta.attachments || []).map((a) => {
      const node = get(a)
      return [a, Boolean(node), node?.parent?.name ?? null, Boolean(node?.parent?.isBone)]
    })

    const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
    renderer.setSize(480, 480)
    renderer.toneMapping = T.ACESFilmicToneMapping
    renderer.toneMappingExposure = 1.05

    const stage = new T.Scene()
    stage.background = new T.Color(0xdce2ec)
    stage.add(scene, new T.HemisphereLight(0xf6f8ff, 0x8f98b8, 1.75))
    const key = new T.DirectionalLight(0xfffaff, 2.0)
    key.position.set(-3, 6, 4)
    stage.add(key)
    const rim = new T.DirectionalLight(0xcddfff, 1.35)
    rim.position.set(2, 4, -4)
    stage.add(rim)

    const images = {}
    function sample(clipName, t) {
      mixer.stopAllAction()
      const clip = animations.find((a) => a.name === clipName)
      if (!clip) return
      const action = mixer.clipAction(clip)
      action.setLoop(T.LoopOnce, 1)
      action.clampWhenFinished = true
      action.play()
      mixer.setTime(t)
      scene.updateMatrixWorld(true)
    }

    function row(outName, views, black = false) {
      const c = document.createElement('canvas')
      c.width = 480 * views.length
      c.height = 480
      const ctx = c.getContext('2d')
      stage.overrideMaterial = black ? new T.MeshBasicMaterial({ color: 0x141622 }) : null
      for (const [i, [yaw, sc, cy, label, pose, dist]] of views.entries()) {
        pose?.()
        const cam = dist
          ? new T.PerspectiveCamera(46, 1, 0.05, 80)
          : new T.OrthographicCamera(-sc, sc, sc, -sc, 0.05, 80)
        const r = dist || 14
        cam.position.set(r * Math.sin(yaw), dist ? 1.65 : cy + 0.12 * h, r * Math.cos(yaw))
        cam.lookAt(0, cy, 0)
        renderer.render(stage, cam)
        ctx.drawImage(renderer.domElement, i * 480, 0)
        ctx.fillStyle = '#242736'
        ctx.font = 'bold 18px sans-serif'
        ctx.fillText(label, i * 480 + 14, 26)
      }
      images[outName] = c.toDataURL('image/png').split(',')[1]
    }

    const cy = center.y
    // 1. Orthographic 3-view turnaround
    row('turnaround', [
      [0, halfSpan, cy, 'Front'],
      [-Math.PI / 2, halfSpan, cy, 'Right'],
      [Math.PI, halfSpan, cy, 'Back'],
    ])
    // 1b. High-res close-up detail shot (upper body / face / weapon craft inspection)
    const upperCy = restBox.min.y + h * 0.68
    const upperSpan = h * 0.36
    row('detail', [
      [-0.32, upperSpan, upperCy, 'Close 3/4 Front'],
      [0.42, upperSpan, upperCy, 'Close 3/4 Alt'],
      [Math.PI - 0.35, upperSpan, upperCy, 'Close Back'],
    ])
    // 2. 3-lighting material readability test (Soft / Side / Back)
    row('lighting', [
      [-0.55, halfSpan, cy, 'Soft', () => key.position.set(0, 5, 6)],
      [-0.55, halfSpan, cy, 'Side', () => key.position.set(-6, 2, 1)],
      [-0.55, halfSpan, cy, 'Back', () => key.position.set(1, 5, -6)],
    ])
    key.position.set(-3, 6, 4)
    // 3. Play-distance shots (4m / 7m / 10m from hero eye height 1.65m)
    row('play-distance', [
      [-0.35, halfSpan, cy, '4 m', null, 4],
      [-0.35, halfSpan, cy, '7 m', null, 7],
      [-0.35, halfSpan, cy, '10 m', null, 10],
    ])

    // 4. Motion metrics per clip
    const clipStats = {}
    const rootNode = get('root')
    for (const clip of animations) {
      let maxRoot = 0
      const steps = Math.max(20, Math.ceil(clip.duration * 60))
      for (let f = 0; f <= steps; f++) {
        sample(clip.name, Math.min(clip.duration, (f / steps) * clip.duration))
        if (rootNode) maxRoot = Math.max(maxRoot, rootNode.getWorldPosition(new T.Vector3()).length())
      }
      clipStats[clip.name] = { duration: +clip.duration.toFixed(4), maxRoot: +maxRoot.toFixed(6) }
    }

    // 5. Windup silhouette strip for all attacks
    const attackNames = Object.keys(events)
    if (attackNames.length > 0) {
      row(
        'windup',
        attackNames.map((n) => [
          -0.65,
          halfSpan * 1.25,
          cy,
          `${n} (${(events[n].load * 0.7).toFixed(2)}s)`,
          () => sample(n, events[n].load * 0.7),
        ]),
        true,
      )
      row(
        'attacks',
        attackNames.map((n) => [
          -0.85,
          halfSpan * 1.25,
          cy,
          `${n} @${events[n].contact.toFixed(2)}s`,
          () => sample(n, events[n].contact),
        ]),
      )
    }

    // 6. Reactions strip (hurt / parried / stagger / death)
    const reactList = ['hurt', 'parried', 'stagger', 'death'].filter((n) => animations.some((a) => a.name === n))
    if (reactList.length > 0) {
      row(
        'reactions',
        reactList.map((n) => {
          const clip = animations.find((a) => a.name === n)
          const t = n === 'death' ? clip.duration : clip.duration * 0.45
          return [-0.65, halfSpan * 1.25, cy, `${n} (${t.toFixed(2)}s)`, () => sample(n, t)]
        }),
      )
    }

    return {
      stats: {
        name: meta.name,
        bounds: [restBox.min.toArray().map((x) => +x.toFixed(4)), restBox.max.toArray().map((x) => +x.toFixed(4))],
        size: size.toArray().map((x) => +x.toFixed(4)),
        joints,
        materials: [...materials],
        sockets,
        attachments,
        clips: clipStats,
      },
      images,
    }
  }, { data: bytes.toString('base64'), meta, events })

  for (const [imgName, b64] of Object.entries(images)) {
    writeFileSync(`${dir}${imgName}.png`, Buffer.from(b64, 'base64'))
  }
  writeFileSync(`${dir}motion.json`, JSON.stringify(stats, null, 2) + '\n')

  // Write standalone offline interactive viewer.html (inspired by three/preview.mjs)
  const viewerHtml = `<!doctype html><html><head><meta charset="utf-8"><title>${name} — Aster Atelier</title>
<style>body{margin:0;overflow:hidden;background:#dce2ec;font:14px system-ui}#ui{position:fixed;top:12px;left:12px;background:#fffd;padding:10px 14px;border-radius:8px;box-shadow:0 2px 12px #0002;display:flex;gap:8px;align-items:center}select{font:inherit;padding:4px 8px}</style></head>
<body><div id="ui"><strong>${name}</strong><select id="clip"></select><span id="info"></span></div>
<script>${bundle.outputFiles[0].text}</script>
<script>(async()=>{const b64="${bytes.toString('base64')}";const raw=Uint8Array.from(atob(b64),c=>c.charCodeAt(0)).buffer;
const {scene,animations}=await new GLTFLoader().parseAsync(raw,'');const r=new T.WebGLRenderer({antialias:true});
r.setSize(innerWidth,innerHeight);document.body.appendChild(r.domElement);const s=new T.Scene();s.background=new T.Color(0xdce2ec);
s.add(scene,new T.HemisphereLight(0xf6f8ff,0x8f98b8,1.75),new T.GridHelper(6,12,0x8892a8,0xc4ccd8));
const k=new T.DirectionalLight(0xfffaff,2.0);k.position.set(-3,6,4);s.add(k);
const box=new T.Box3().setFromObject(scene,true);const c=box.getCenter(new T.Vector3());const h=box.getSize(new T.Vector3()).y;
const cam=new T.PerspectiveCamera(45,innerWidth/innerHeight,0.05,80);cam.position.set(0,c.y+0.3,h*2.1);
const ctrl=new OrbitControls(cam,r.domElement);ctrl.target.copy(c);ctrl.update();
const mx=new T.AnimationMixer(scene);const sel=document.getElementById('clip');let act=null;
animations.forEach((a,i)=>{const o=document.createElement('option');o.value=i;o.textContent=a.name+' ('+a.duration.toFixed(2)+'s)';sel.appendChild(o)});
const play=i=>{mx.stopAllAction();act=mx.clipAction(animations[i]);act.play()};sel.onchange=()=>play(+sel.value);if(animations.length)play(0);
document.getElementById('info').textContent=${JSON.stringify(`${meta.triangles} tris · ${meta.bones} bones · ${(bytes.length / 1024).toFixed(0)} KB`)};
const clk=new T.Clock();(function loop(){requestAnimationFrame(loop);mx.update(clk.getDelta());r.render(s,cam)})();
addEventListener('resize',()=>{cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();r.setSize(innerWidth,innerHeight)});})();</script></body></html>`
  writeFileSync(`${dir}viewer.html`, viewerHtml)

  // Assertions
  for (const [s, ok] of stats.sockets) assert.ok(ok, `Missing socket: ${s}`)
  for (const [a, ok, , isBone] of stats.attachments) assert.ok(ok && isBone, `Invalid attachment: ${a}`)
  for (const [cn, cs] of Object.entries(stats.clips)) assert.ok(cs.maxRoot < 1e-4, `Root moved in ${cn}: ${cs.maxRoot}`)
  assert.ok(stats.materials.includes('body'), 'Missing body material')
  assert.ok(stats.materials.includes('ice'), 'Missing ice material')

  console.log('REVIEW_OK', JSON.stringify({
    name,
    size: stats.size,
    joints: stats.joints,
    clips: Object.keys(stats.clips).length,
    materials: stats.materials,
    kb: +(bytes.length / 1024).toFixed(1),
    gltfErrors: validation.issues.numErrors,
    gltfWarnings: validation.issues.numWarnings,
  }))
} finally {
  await browser.close()
}

// A room to look at motion: any humanoid GLB, any act or clip, at any speed. `lab.sheet` lays the frames of an act side by side.
import { AmbientLight, BoxGeometry, Color, DirectionalLight, GridHelper, Group, Mesh, MeshToonMaterial, PerspectiveCamera, Scene, Vector3, WebGLRenderer } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { Animator, createMotion } from './index.js'
import { findRig } from './rig-names.js'

const el = id => document.getElementById(id), canvas = document.querySelector('canvas')
const renderer = new WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true }), scene = new Scene(), camera = new PerspectiveCamera(30, 1, 0.05, 60)
scene.background = new Color('#8f9aab')
const sun = new DirectionalLight('#fff', 2.6)
sun.position.set(2, 4, 3)
scene.add(sun, new AmbientLight('#aebada', 1.3), new GridHelper(8, 16, '#5b6678', '#78859a'))
camera.position.set(2.6, 1.7, 3.6)
const controls = new OrbitControls(camera, canvas)
controls.target.set(0, 0.95, 0)
const motion = createMotion(await (await fetch('/library.bin')).arrayBuffer())
let hero = null

function weapon(kind) {
  const group = new Group(), part = (w, h, d, z, color) => { const m = new Mesh(new BoxGeometry(w, h, d), new MeshToonMaterial({ color })); m.position.z = z; group.add(m) }
  if (kind === 'hammer') { part(0.05, 0.05, 1.7, 0.45, '#6b4630'); part(0.4, 0.7, 0.4, 1.25, '#dfe6f2') } else { part(0.04, 0.05, 0.2, 0, '#6b4630'); part(0.02, 0.09, 0.8, 0.52, '#e9f2ff') }
  return group
}

function arm(stance) {
  hero.animator.stance = stance
  for (const side of ['L', 'R']) {
    hero.animator.rig.sockets[side].clear()
    if (stance === 'blades' || (stance === 'hammer' && side === 'R')) hero.animator.rig.sockets[side].add(weapon(stance))
  }
}

async function load(url, stance = el('stance').value) {
  const { scene: model } = await new GLTFLoader().loadAsync(url)
  hero?.model.removeFromParent()
  let hair = 0
  model.traverse(node => {
    if (!node.isMesh) return
    node.frustumCulled = false
    node.material = new MeshToonMaterial({ color: ['#f0d9cc', '#7d90c9', '#e9eaf2', '#4b5270', '#cda36c'][hair++ % 5], side: 2 })
  })
  scene.add(model)
  // (models come in metres, centimetres or anything else: stand them all at one height)
  const { bones } = findRig(model), neck = bones.get('Head')[0].getWorldPosition(new Vector3()).y
  model.scale.multiplyScalar(1.45 / neck)
  const animator = new Animator(model, { ...motion, stance })
  hero = { model, animator }
  arm(stance)
  el('message').textContent = `${animator.rig.family}, ${animator.springs.rods.length} khớp tóc và vải`
  return animator
}

/** Weapons vanish from hands that cast, as they do in the games this follows. */
function stow() { for (const side of ['L', 'R']) hero.animator.rig.sockets[side].visible = !hero.animator.stowed.includes(side) }

function start(name) {
  if (motion.book.acts.has(name)) hero.animator.play(name)
  else if (name) hero.animator.clip(name, { hold: true })
  else hero.animator.stop()
}

/** Frames of an act at the given seconds, seen from the front corner, in one row per view. */
function sheet(name, times, { views = [[2.2, 1.35, 3.2], [-3.7, 1.35, 0.6]], timing = {}, size = 260, speed = 0, before = null, hit } = {}) {
  const { animator } = hero
  animator.stop(0)
  const out = document.createElement('canvas'), pen = out.getContext('2d')
  out.width = size * times.length
  out.height = size * 1.2 * views.length
  renderer.setPixelRatio(1)
  renderer.setSize(size, size * 1.2, false)
  camera.aspect = 1 / 1.2
  camera.updateProjectionMatrix()
  animator.alert = 99
  animator.move(speed)
  for (let i = 0; i < 90; i++) animator.update(1 / 60)
  if (before) { start(before); for (let i = 0; i < 22; i++) animator.update(1 / 60) }
  if (name) motion.book.acts.has(name) ? animator.play(name, timing) : animator.clip(name, { hold: true })
  if (hit) animator.hit(...hit)
  let t = 0
  times.forEach((until, i) => {
    while (t < until - 1e-6) { const dt = Math.min(1 / 120, until - t); animator.update(dt); t += dt }
    views.forEach((view, v) => {
      camera.position.set(...view)
      camera.lookAt(new Vector3(0, 0.98, 0))
      stow()
      renderer.render(scene, camera)
      pen.drawImage(canvas, i * size, v * size * 1.2)
    })
    pen.fillStyle = '#10131a'
    pen.font = '15px sans-serif'
    pen.fillText(`${name || 'move'} ${until.toFixed(3)}`, i * size + 6, 18)
  })
  return out.toDataURL('image/jpeg', 0.85)
}

const models = await (await fetch('/models.json')).json()
for (const url of models) el('model').add(new Option(url.split('/').at(-1).replace('.glb', ''), url))
el('act').add(new Option('(đứng, chạy)', ''))
for (const name of [...motion.book.acts.keys(), ...motion.library.clips.keys()]) el('act').add(new Option(name, name))
el('model').onchange = () => load(el('model').value)
el('stance').onchange = () => arm(el('stance').value)
el('act').onchange = el('again').onclick = () => start(el('act').value)
el('hit').onclick = () => { hero.animator.hit(0.3, 1, 1); hero.animator.freeze(0.07) }
await load(models[0])

let last = performance.now(), still = false
renderer.setAnimationLoop(now => {
  const dt = Math.min(0.05, (now - last) / 1000) * el('rate').value
  last = now
  if (still) return
  const { clientWidth: w, clientHeight: h } = canvas
  renderer.setSize(w, h, false)
  camera.aspect = w / h
  camera.updateProjectionMatrix()
  controls.update()
  hero.animator.move(Number(el('speed').value))
  hero.animator.update(dt)
  stow()
  renderer.render(scene, camera)
})
window.lab = { load, sheet: (...a) => { still = true; return sheet(...a) }, arm, get hero() { return hero }, motion }

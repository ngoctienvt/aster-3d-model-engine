import {
  AnimationMixer, BackSide, Color, DoubleSide, Matrix3, Quaternion, RepeatWrapping,
  ShaderMaterial, SkinnedMesh, Vector2, Vector3, MathUtils
} from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { vertexShader, fragmentShader } from './anime-shader.js'

const layers = {
  'anime-skin': 1, 'anime-eye': 2, 'anime-lid': 3, 'anime-brow': 4, 'anime-mouth': 5,
  'anime-hair': 6, hair: 6, skin: 7, 'anime-lower': 7, 'anime-upper': 7,
  gold: 9, filigree: 9, steel: 9, 'tide-brocade': 10, aether: 11, crystal: 11, aura: 11, ink: 0
}
const unit = v => MathUtils.clamp(Number.isFinite(v) ? v : 0, 0, 1)
const color = (value, fallback) => new Color(parseInt((value || fallback).replace(/^#/, ''), 16))

// Reject external resources before GLTFLoader gets a chance to resolve their URLs.
function checkContainer(buffer) {
  if (!(buffer instanceof ArrayBuffer) || buffer.byteLength < 28 || buffer.byteLength > 96 * 1024 * 1024) {
    throw new Error('Expected an Aster GLB under 96 MiB')
  }
  const data = new DataView(buffer)
  const end = data.getUint32(12, true) + 20
  if (data.getUint32(0, true) !== 0x46546c67 || data.getUint32(4, true) !== 2 ||
      data.getUint32(8, true) !== buffer.byteLength || end > buffer.byteLength || end > 2e6) {
    throw new Error('Invalid GLB 2.0')
  }
  const doc = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 20, end - 20)))
  if (doc.scenes?.[0]?.extras?.aster?.version !== 1 || doc.buffers?.length !== 1 ||
      doc.buffers[0].uri != null || doc.images?.some(image => image.uri != null || image.mimeType !== 'image/png') ||
      doc.extensionsUsed?.length || doc.nodes?.length > 128 || doc.skins?.[0]?.joints?.length !== 80) {
    throw new Error('Only self-contained Aster characters are supported')
  }
}

/** Load a generated binary glTF. The game owns its scene, renderer, camera and time step. */
export async function loadCharacter(buffer) {
  checkContainer(buffer)
  const gltf = await new GLTFLoader().parseAsync(buffer, '')
  const scene = gltf.scene
  const info = scene.userData.aster
  const { profile, slots, dyes, art } = info
  const textures = {}
  for (const [key, index] of Object.entries(info.maps)) {
    textures[key] = await gltf.parser.getDependency('texture', index)
  }
  textures.brocade.wrapS = textures.brocade.wrapT = RepeatWrapping
  textures.brocade.needsUpdate = true
  const shared = {
    lamp: new Vector3(-.34, .55, .86).normalize(), head: new Matrix3(),
    hair: color(dyes.hair, '5e4975'), iris: color(dyes.iris, '5569ac'), trim: color(dyes.gold, 'edc478'),
    tips: color(art.tips || dyes.hair, '89618d'), faceMap: textures.face_sdf, bangMap: textures.shadow || null,
    fabricMap: textures.brocade, rampMap: textures.ramp, gloss: .5 + (art.gloss ?? .5),
    shine: art.shine ?? .5, pattern: art.iris ?? 0, almond: profile.Almond || 0,
    irisScale: 1 + .24 * (profile.IrisSize || 0), aperture: 1, mouth: 0,
    gaze: new Vector2(), blink: new Vector2(), hood: slots.jewels === 'tide-veil',
    hasBangs: textures.shadow ? 1 : 0, mask: false, coverage: false
  }
  const uniform = Object.fromEntries(Object.entries(shared).map(([k, value]) => [k, { value }]))
  const materials = new Map()
  const faces = []
  const meshes = []
  const parts = new Map()
  const bones = new Map()
  function material(name, outline = 0) {
    const id = name + '/' + outline
    if (!materials.has(id)) {
      const uniforms = { ...uniform, outline: { value: outline }, layer: { value: layers[name] ?? 8 } }
      const mat = new ShaderMaterial({ uniforms, vertexShader, fragmentShader, vertexColors: true,
        side: outline ? BackSide : DoubleSide, name: outline ? name + '-line' : name })
      mat.defaultAttributeValues.uv1 = [0, 0]
      materials.set(id, mat)
    }
    return materials.get(id)
  }
  scene.traverse(node => {
    if (node.userData.slot) parts.set(node.userData.slot, node)
    if (node.isBone) bones.set(node.name, node)
    if (node.isSkinnedMesh) meshes.push(node)
  })
  if (bones.size !== 80 || !parts.has('head') || !bones.has('Head')) throw new Error('Invalid Aster rig')
  for (const mesh of meshes) {
    const name = mesh.material.name
    mesh.material.dispose()
    mesh.material = material(name)
    mesh.frustumCulled = false
    if (mesh.morphTargetDictionary?.Blink != null) faces.push(mesh)
    const width = { 'anime-hair': .00034, 'anime-skin': .00049, satin: .00051, 'tide-brocade': .00043 }[name]
    if (width) {
      const line = new SkinnedMesh(mesh.geometry, material(name, width))
      line.name = name + '-outline'
      line.bind(mesh.skeleton, mesh.bindMatrix)
      line.morphTargetInfluences = mesh.morphTargetInfluences
      line.frustumCulled = false
      mesh.add(line)
    }
  }
  const mixer = new AnimationMixer(scene)
  const animations = new Map(gltf.animations.map(clip => [clip.name, clip]))
  let active = null
  function play(name, fade = .16) {
    if (!name) {
      mixer.stopAllAction()
      active = null
      return
    }
    if (!animations.has(name)) throw new Error('Unknown clip ' + name)
    const next = mixer.clipAction(animations.get(name))
    if (next === active) return
    if (active) fade > 0 ? active.fadeOut(fade) : active.stop()
    active = next.reset().setEffectiveWeight(1).play()
    if (fade > 0) active.fadeIn(fade)
  }
  function expression(values = {}) {
    const joy = unit(values.joy)
    const left = unit(values.left ?? values.blink) * (1 - joy)
    const right = unit(values.right ?? values.blink) * (1 - joy)
    const common = Math.min(left, right)
    const open = unit(values.open)
    const wide = unit(values.wide) * (1 - Math.max(left, right)) * (1 - joy)
    const adjust = k => MathUtils.clamp((profile[k] || 0) + (Number.isFinite(values[k]) ? values[k] : 0), -1, 1) - (profile[k] || 0)
    const weights = { Blink: common, BlinkLeft: left - common, BlinkRight: right - common,
      Joy: joy, Open: open, Smile: adjust('Smile'), Brows: adjust('Brows'), Wide: wide, Tilt: 0 }
    for (const mesh of faces) {
      for (const [key, value] of Object.entries(weights)) mesh.morphTargetInfluences[mesh.morphTargetDictionary[key]] = value
    }
    shared.blink.set(left + joy, right + joy)
    shared.gaze.set(values.x || 0, values.y || 0).clampLength(0, 1)
    uniform.aperture.value = 1 + .34 * (profile.Eyes || 0) - .23 * (profile.EyeTilt || 0) - .18 * shared.almond + .31 * wide
    uniform.mouth.value = open
  }
  const rotation = new Quaternion()
  const axes = [new Vector3(), new Vector3(), new Vector3()]
  function update(seconds = 0) {
    if (!Number.isFinite(seconds) || seconds < 0) throw new RangeError('Use elapsed seconds')
    mixer.update(seconds)
    bones.get('Head').getWorldQuaternion(rotation)
    axes.forEach((axis, i) => axis.set(0, 0, 0).setComponent(i, 1).applyQuaternion(rotation))
    shared.head.set(...axes[0], ...axes[1], ...axes[2]).transpose()
  }
  function dispose() {
    mixer.stopAllAction()
    mixer.uncacheRoot(scene)
    scene.removeFromParent()
    for (const mesh of meshes) mesh.geometry.dispose()
    for (const skeleton of new Set(meshes.map(m => m.skeleton))) skeleton.dispose()
    for (const mat of materials.values()) mat.dispose()
    for (const tex of Object.values(textures)) {
      tex.dispose()
      tex.image?.close?.()
    }
  }
  expression()
  update()
  return { scene, info, parts, bones, animations, mixer, meshes, light: shared.lamp, play, expression, update, dispose,
    skinMask: enabled => { uniform.coverage.value = !!enabled },
    eyeMask: enabled => { uniform.mask.value = !!enabled } }
}

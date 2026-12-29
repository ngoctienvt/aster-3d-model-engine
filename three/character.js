import {
  AnimationMixer, BackSide, Color, DataTexture, DoubleSide, LinearMipmapLinearFilter,
  Matrix3, NoColorSpace, Quaternion, RepeatWrapping, RGBAFormat, ShaderMaterial,
  SkinnedMesh, UnsignedByteType, Vector2, Vector3, MathUtils
} from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { checkContainer } from './container.js'
import { vertexShader, fragmentShader } from './anime-shader.js'
import { Acting, Animator } from './motion/index.js'
import { loadAccessory } from './accessory.js'
import { buildHairLod } from './hair-lod.js'

const layers = {
  'anime-skin': 1, 'anime-eye': 2, 'anime-lid': 3, 'anime-brow': 4, 'anime-mouth': 5,
  'anime-hair': 6, hair: 6, skin: 7, 'anime-lower': 7, 'anime-upper': 7,
  gold: 9, filigree: 9, steel: 9, 'tide-brocade': 10, aether: 11, crystal: 11, aura: 11, ink: 0, figure: 16
}
const unit = v => MathUtils.clamp(Number.isFinite(v) ? v : 0, 0, 1)
const color = (value, fallback) => new Color(parseInt((value || fallback).replace(/^#/, ''), 16))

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
  let ownedFallbackStrand = null
  if (textures.hair_strand) {
    textures.hair_strand.wrapS = textures.hair_strand.wrapT = RepeatWrapping
    textures.hair_strand.colorSpace = NoColorSpace
    textures.hair_strand.minFilter = LinearMipmapLinearFilter
    textures.hair_strand.generateMipmaps = true
    textures.hair_strand.needsUpdate = true
  } else {
    ownedFallbackStrand = new DataTexture(new Uint8Array([128, 128, 128, 255]), 1, 1, RGBAFormat, UnsignedByteType)
    ownedFallbackStrand.colorSpace = NoColorSpace
    ownedFallbackStrand.needsUpdate = true
    textures.hair_strand = ownedFallbackStrand
  }
  const rawHm = info.hairMaterial
  let hairMatVersion = 0
  if (rawHm != null) {
    if (rawHm.version === 1) {
      hairMatVersion = 1
    } else {
      console.warn('Unsupported hairMaterial version, falling back to legacy HairDeck shading:', rawHm.version)
    }
  }
  const colorModes = { source: 0, dye: 1, gradient: 2 }
  const hm = hairMatVersion === 1 ? rawHm : {}
  const shared = {
    lamp: new Vector3(-.34, .55, .86).normalize(), head: new Matrix3(),
    hair: color(dyes.hair, '5e4975'), iris: color(dyes.iris, '5569ac'), trim: color(dyes.gold, 'edc478'),
    tips: color(art.tips || dyes.hair, '89618d'), faceMap: textures.face_sdf, bangMap: textures.shadow || null,
    fabricMap: textures.brocade, rampMap: textures.ramp, strandMap: textures.hair_strand,
    gloss: .5 + (art.gloss ?? .5),
    shine: art.shine ?? .5, pattern: art.iris ?? 0, almond: profile.Almond || 0,
    irisScale: 1 + .24 * (profile.IrisSize || 0), aperture: 1, mouth: 0,
    portraitFit: profile.ChinPoint !== undefined,
    textile: slots.top === 'ink-top-suon-xam' ? 1 : slots.top === 'ink-robe' ? 2 : 0,
    lipFit: ['LipHeight','LipShade','LipVolume'].some(k => profile[k] !== undefined),
    browWeight: MathUtils.clamp(profile.BrowWeight ?? 0, 0, 1),
    lipShade: MathUtils.clamp(profile.LipShade ?? 0, 0, 1),
    gaze: new Vector2(), blink: new Vector2(), hood: slots.jewels === 'tide-veil',
    hasBangs: textures.shadow ? 1 : 0, mask: false, coverage: false, hairMask: false, deckHair: slots.hair === 'anime-hairdeck',
    hairMatVersion,
    hmColorMode: colorModes[hm.colorMode] ?? 0,
    hmRoot: color(hm.rootColor, '1b1d2e'),
    hmBase: color(hm.baseColor || dyes.hair, '32354e'),
    hmTip: color(hm.tipColor, '4a5074'),
    hmTipStart: unit(hm.tipStart ?? .68),
    hmStrandDetail: unit(hm.strandDetail ?? .68),
    hmSpecStrength: unit(hm.specularStrength ?? .62),
    hmSpecWidth: unit(hm.specularWidth ?? .30),
    hmRimStrength: unit(hm.rimStrength ?? .36),
    hmOcclusion: unit(hm.occlusion ?? .62),
    hmTransmission: unit(hm.transmission ?? .16),
    hmDebug: 0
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
      const lip = name === 'anime-upper' ? 12 : name === 'anime-lower' ? 13 : 0
      const cloth = name === 'ink-cloth' && shared.portraitFit && shared.textile
      const layer = lip && shared.lipFit ? lip : cloth ? 14 : name === 'ink-hair' && shared.portraitFit ? 15 : layers[name] ?? 8
      const uniforms = { ...uniform, outline: { value: outline }, layer: { value: layer } }
      const mat = new ShaderMaterial({ uniforms, vertexShader, fragmentShader, vertexColors: true,
        side: outline ? BackSide : DoubleSide, name: outline ? name + '-line' : name })
      mat.defaultAttributeValues.uv1 = [0, 0]
      mat.defaultAttributeValues.uv2 = [1, 0]
      mat.defaultAttributeValues.uv3 = [0, 0.5]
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
  let hairLod = null
  for (const mesh of meshes) {
    const name = mesh.material.name
    mesh.material.dispose()
    mesh.material = material(name)
    mesh.frustumCulled = false
    if (mesh.morphTargetDictionary?.Blink != null) faces.push(mesh)
    const width = { 'anime-hair': shared.deckHair ? .00019 : .00034, 'anime-skin': .00049, satin: .00051, 'tide-brocade': .00043 }[name]
    let line = null
    if (width) {
      line = new SkinnedMesh(mesh.geometry, material(name, width))
      line.name = name + '-outline'
      line.bind(mesh.skeleton, mesh.bindMatrix)
      line.morphTargetInfluences = mesh.morphTargetInfluences
      line.frustumCulled = false
      mesh.add(line)
    }
    if (shared.deckHair && name === 'anime-hair') {
      hairLod = buildHairLod(mesh, line)
    }
  }
  const mixer = new AnimationMixer(scene)
  const animations = new Map(gltf.animations.map(clip => [clip.name, clip]))
  let active = null
  let disposed = false
  function play(name, fade = .16) {
    if (!name) {
      mixer.stopAllAction()
      active = null
      return
    }
    if (!animations.has(name)) throw new Error('Unknown clip ' + name)
    if (!Number.isFinite(fade) || fade < 0) throw new RangeError('Use a non-negative fade in seconds')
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
    shared.gaze.set(Number.isFinite(values.x) ? values.x : 0, Number.isFinite(values.y) ? values.y : 0).clampLength(0, 1)
    uniform.aperture.value = 1 + .34 * (profile.Eyes || 0) - .23 * (profile.EyeTilt || 0) - .18 * shared.almond + .31 * wide
    uniform.mouth.value = open
  }
  let driver = null, acting = null, face = {}
  /** Hand the body to the shared motion library. Its acts, gaits, hair and face replace the clips baked into the file. */
  function drive(motion, options = {}) {
    if (!driver) {
      play(null)
      scene.updateMatrixWorld(true)
      const hairProfile = options.hairProfile ?? info.hairPhysics
      driver = new Animator(scene, { ...motion, hairProfile, ...options })
      acting = new Acting()
    }
    return driver
  }
  const rotation = new Quaternion()
  const axes = [new Vector3(), new Vector3(), new Vector3()]
  const accessories = new Map()
  const requests = new Map()
  function unmount(slot) {
    requests.delete(slot)
    accessories.get(slot)?.dispose()
    accessories.delete(slot)
  }
  async function mount(slot, bytes, {bone, offset=[0,0,0], rotation=[0,0,0], scale=1, clip} = {}) {
    const anchor = bones.get(bone)
    const valid = v => Array.isArray(v) && v.length === 3 && v.every(Number.isFinite)
    if (disposed || !slot || !anchor || !valid(offset) || !valid(rotation) ||
        !Number.isFinite(scale) || scale <= 0) throw new Error('Invalid accessory mount')
    const request = Symbol()
    requests.set(slot,request)
    let next
    try {
      next = await loadAccessory(bytes)
      if (disposed || requests.get(slot) !== request) {
        next.dispose()
        return null
      }
      next.scene.position.fromArray(offset)
      next.scene.rotation.set(...rotation)
      next.scene.scale.setScalar(scale)
      if (clip || next.clips.size) next.play(clip ?? next.clips.keys().next().value)
      accessories.get(slot)?.dispose()
      anchor.add(next.scene)
      accessories.set(slot,next)
      return next
    } catch (error) {
      next?.dispose()
      throw error
    } finally {
      if (requests.get(slot) === request) requests.delete(slot)
    }
  }
  function update(seconds = 0, camera, viewportHeightPx = 768) {
    if (!Number.isFinite(seconds) || seconds < 0) throw new RangeError('Use elapsed seconds')
    if (driver) {
      driver.update(seconds)
      expression({ ...acting.update(seconds, driver.gaze), ...face })
    } else mixer.update(seconds)
    for (const item of accessories.values()) item.update(seconds, camera)
    if (hairLod && camera) hairLod.updateForCamera(camera, info.centimetres * 0.01, viewportHeightPx)
    bones.get('Head').getWorldQuaternion(rotation)
    axes.forEach((axis, i) => axis.set(0, 0, 0).setComponent(i, 1).applyQuaternion(rotation))
    shared.head.set(...axes[0], ...axes[1], ...axes[2]).transpose()
  }
  function dispose() {
    if (disposed) return
    disposed = true
    hairLod?.dispose()
    requests.clear()
    for (const key of accessories.keys()) unmount(key)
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
  function setHairMaterial(patch = {}) {
    if (!patch || typeof patch !== 'object') return
    if (patch.version !== undefined) uniform.hairMatVersion.value = patch.version === 1 ? 1 : 0
    if (patch.colorMode !== undefined && patch.colorMode in colorModes) uniform.hmColorMode.value = colorModes[patch.colorMode]
    if (patch.rootColor) uniform.hmRoot.value.copy(color(patch.rootColor, '1b1d2e'))
    if (patch.baseColor) uniform.hmBase.value.copy(color(patch.baseColor, '32354e'))
    if (patch.tipColor) uniform.hmTip.value.copy(color(patch.tipColor, '4a5074'))
    for (const [k, u] of [
      ['tipStart', 'hmTipStart'], ['strandDetail', 'hmStrandDetail'],
      ['specularStrength', 'hmSpecStrength'], ['specularWidth', 'hmSpecWidth'],
      ['rimStrength', 'hmRimStrength'], ['occlusion', 'hmOcclusion'],
      ['transmission', 'hmTransmission']
    ]) {
      if (patch[k] !== undefined) uniform[u].value = unit(patch[k])
    }
  }
  expression()
  update()
  return { scene, info, parts, bones, drive, get acting() { return acting }, setFace(values) { face = values }, animations, mixer, meshes, light: shared.lamp, play, expression, update, dispose,
    mount, unmount, accessories, setHairMaterial,
    get hairLod() { return hairLod },
    setHairLod: mode => hairLod ? hairLod.setMode(mode) : null,
    setHairDebug: mode => { uniform.hmDebug.value = Number.isFinite(mode) ? Math.trunc(mode) : 0 },
    skinMask: enabled => { uniform.coverage.value = !!enabled },
    hairMask: enabled => { uniform.hairMask.value = !!enabled },
    eyeMask: enabled => { uniform.mask.value = !!enabled } }
}

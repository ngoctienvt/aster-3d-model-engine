import { AnimationMixer, LoopOnce, LoopRepeat, Vector3 } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

// Use the complete assembly, including pivots. Only accept embedded Marmor output.
export async function loadAccessory(bytes) {
  if (!(bytes instanceof ArrayBuffer) || bytes.byteLength < 32 || bytes.byteLength > 96*1024*1024)
    throw new Error('Invalid Marmor GLB size')
  const view = new DataView(bytes)
  const length = view.getUint32(12, true)
  if (view.getUint32(0,true) !== 0x46546c67 || view.getUint32(4,true) !== 2 ||
      view.getUint32(8,true) !== bytes.byteLength || view.getUint32(16,true) !== 0x4e4f534a ||
      length > 2e6 || length+28 > bytes.byteLength) throw new Error('Invalid Marmor GLB')
  const doc = JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(new Uint8Array(bytes,20,length)),
    (key, value) => {
      if (['uri','__proto__','prototype','constructor'].includes(key)) throw new Error('Unsafe dependency')
      return value
    })
  if (!doc.asset?.extras?.marmor_yup || doc.buffers?.length !== 1 || !doc.meshes?.length)
    throw new Error('Expected Y-up Marmor assembly')
  const { scene, animations } = await new GLTFLoader().parseAsync(bytes, '')
  const clips = new Map(animations.map((clip,i) => [clip.name, {
    clip, loop:doc.animations[i].extras?.marmor_loop === true
  }]))
  const mixer = new AnimationMixer(scene)
  const sockets = new Map(), joints = new Map(), collisions = [], groups = new Map()
  const resources = new Set()
  let disposed = false
  scene.traverse(node => {
    if (node.userData.marmor_socket) sockets.set(node.name, node)
    if (node.userData.marmor_joint) joints.set(node.name, node)
    if (!node.isMesh) return
    resources.add(node.geometry)
    if (node.skeleton) resources.add(node.skeleton)
    for (const material of [node.material].flat()) {
      resources.add(material)
      for (const value of Object.values(material)) if (value?.isTexture) resources.add(value)
    }
    if (node.name.endsWith('_collision')) {
      node.visible = false
      collisions.push(node)
    }
    const match = /^(.*)_LOD(\d+)$/.exec(node.name)
    if (match) {
      if (!groups.has(match[1])) groups.set(match[1], [])
      groups.get(match[1])[Number(match[2])] = node
      node.visible = match[2] === '0'
    }
  })
  function play(name) {
    if (disposed || !clips.has(name)) throw new Error('Unknown accessory clip ' + name)
    mixer.stopAllAction()
    const {clip,loop} = clips.get(name)
    const action = mixer.clipAction(clip).reset()
    action.setLoop(loop ? LoopRepeat : LoopOnce, loop ? Infinity : 1)
    action.clampWhenFinished = !loop
    action.play()
    mixer.update(0)
  }
  const eye = new Vector3(), origin = new Vector3()
  function update(seconds, camera) {
    if (disposed) return
    mixer.update(seconds)
    if (!groups.size || !camera) return
    const distance = camera.getWorldPosition(eye).distanceTo(scene.getWorldPosition(origin)) / camera.zoom
    for (const levels of groups.values()) {
      const index = Math.min(levels.length-1, Math.floor(Math.log2(Math.max(1, distance/4))))
      levels.forEach((node,i) => { node.visible = i === index })
    }
  }
  function dispose() {
    if (disposed) return
    disposed = true
    scene.removeFromParent()
    mixer.stopAllAction()
    mixer.uncacheRoot(scene)
    for (const res of resources) {
      res.dispose()
      if (res.isTexture) res.image?.close?.()
    }
  }
  return {scene, clips, sockets, joints, collisions, play, update, dispose}
}

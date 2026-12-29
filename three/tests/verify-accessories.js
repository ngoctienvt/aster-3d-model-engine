// Runs inside Chrome with the actual embedded textures and GLBs from a Studio build.
import { PerspectiveCamera, Vector3 } from 'three'
import { loadCharacter } from '../character.js'
import { createMotion } from '../motion/index.js'

const check = (ok, label) => { if (!ok) throw new Error(label) }
const pos = node => node.getWorldPosition(new Vector3())
async function rejects(task) {
  try { await task } catch { return }
  throw new Error('Expected mount rejection')
}

export async function verify(files) {
  const [library, wing, tail, halo, ...characters] = await Promise.all(files.map(f => f.arrayBuffer()))
  const motion = createMotion(library)
  const camera = new PerspectiveCamera()
  const results = []
  for (const bytes of characters) {
    const hero = await loadCharacter(bytes)
    hero.drive(motion).clip('Walk_Loop')
    const anchor = {bone:'Chest', offset:[0,.15,-.18]}
    const wings = await hero.mount('back', wing, anchor)
    const socket = wings.sockets.get('spark')
    const east = wings.joints.get('east')
    const gem = wings.scene.getObjectByName('gem')
    check(socket?.parent === east && wings.scene.parent === hero.bones.get('Chest'), 'pivot hierarchy')
    const neutral = east.quaternion.clone()
    const initial = pos(socket)
    const wrist = pos(hero.bones.get('WristR'))
    for (let i=0; i<36; i++) hero.update(1/60)
    const travel = initial.distanceTo(pos(socket))
    check(travel > .1 && gem.morphTargetInfluences[0] > .99, 'socket or morph did not move')
    check(wrist.distanceTo(pos(hero.bones.get('WristR'))) > .01, 'body frozen')
    wings.update(.6)
    check(east.quaternion.angleTo(neutral)<.001, 'Glide must loop')
    wings.play('Fold')
    wings.update(.5)
    const folded = east.quaternion.clone()
    wings.update(.76)
    check(folded.angleTo(neutral)>.5 && folded.angleTo(east.quaternion)<.001, 'Fold must hold')
    await rejects(hero.mount('back', bytes, anchor))
    await rejects(hero.mount('back', tail, {bone:'missing'}))
    await rejects(hero.mount('back', tail, {...anchor,clip:'missing'}))
    check(hero.accessories.get('back')===wings, 'lost old gear after rejection')
    const pending = hero.mount('race', tail, anchor)
    hero.unmount('race')
    check(await pending === null, 'stale load')
    const plume = await hero.mount('back',tail,{bone:'Hips'})
    const tip = plume.scene.getObjectByName('tip')
    const rest = tip.quaternion.clone()
    const skin = plume.scene.getObjectByProperty('isSkinnedMesh',true)
    hero.update(.5)
    check(!wings.scene.parent && skin.skeleton.bones.includes(tip) && tip.quaternion.angleTo(rest)>1, 'skin')
    const ring = await hero.mount('hat',halo,{bone:'Head'})
    const high = ring.scene.getObjectByName('halo_LOD0')
    const low = ring.scene.getObjectByName('halo_LOD1')
    check(high.material.map?.image.width===256 && high.material.normalMap && high.material.roughnessMap, 'PBR')
    check(ring.collisions.length===1 && !ring.collisions[0].visible, 'collision')
    hero.update(0,camera)
    check(high.visible && !low.visible, 'near level')
    camera.position.z=12
    hero.update(0,camera)
    check(!high.visible && low.visible, 'far level')
    camera.position.z=0
    let released = 0
    high.geometry.addEventListener('dispose',()=>released++)
    hero.dispose()
    hero.dispose()
    check(!hero.accessories.size && !ring.scene.parent && !plume.scene.parent && released===1, 'cleanup')
    results.push({bones:hero.bones.size, socketTravel:travel, triangles:[high,low].map(n=>n.geometry.index.count/3)})
  }
  return results
}

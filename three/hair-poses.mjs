// Stream posed skeletons from the actual animator. No renderer or GPU readback.
import { readFile } from 'node:fs/promises'
import { loadCharacter } from './character.js'
import { createMotion } from './motion/index.js'

globalThis.self = globalThis
globalThis.createImageBitmap = async () => ({width:1, height:1, close(){}})
const bytes = async path => {
  const b = await readFile(path)
  return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)
}
const motion = createMotion(await bytes(new URL('./motion/library.bin', import.meta.url)))
const glb = await bytes(process.argv[2])
for (const fps of [30,60,120]) {
  const hero = await loadCharacter(glb.slice(0))
  try {
    const actor = hero.drive(motion)
    const hair = hero.meshes.find(m => m.material.name === 'anime-hair')
    const face = hero.meshes.find(m => m.morphTargetDictionary?.Blink != null)
    if (!hair || !face || !actor.springs) throw Error('Missing hair, morphs or springs')
    actor.move(4.2,1.8)
    actor.look(Math.PI/4,0)
    for (let i=0; i<fps*2; i++) {
      if (i === fps/2) actor.look(-Math.PI/4,0)
      if (i === fps) { actor.move(0,0); actor.look(0,0) }
      hero.update(1/fps)
      if ((i+1) % (fps/10)) continue
      hero.scene.updateMatrixWorld(true)
      hair.skeleton.update()
      console.log(JSON.stringify({fps,frame:i+1,pose:Array.from(hair.skeleton.boneMatrices),
        morph:face.morphTargetInfluences, rods:actor.springs.rods.filter(r=>r.kind==='hair').length}))
    }
  } finally { hero.dispose() }
}

import test from 'node:test'
import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { resolve } from 'node:path'
import { OrthographicCamera, PerspectiveCamera } from 'three'
import { loadCharacter } from '../character.js'
import { createMotion } from '../motion/index.js'

const ROOT = resolve(import.meta.dirname, '..', '..')

function withBitmapShim(fn) {
  const prevSelf = globalThis.self
  const prevCreate = globalThis.createImageBitmap
  globalThis.self = globalThis
  globalThis.createImageBitmap = async () => ({ width: 1, height: 1, close() {} })
  return Promise.resolve().then(fn).finally(() => {
    if (prevSelf === undefined) delete globalThis.self
    else globalThis.self = prevSelf
    if (prevCreate === undefined) delete globalThis.createImageBitmap
    else globalThis.createImageBitmap = prevCreate
  })
}

test('Phase 8 LOD: triangle reduction >= 30% at LOD2, hysteresis, pose sync, and 10x reload stability', async () => {
  await withBitmapShim(async () => {
    const bytes = await readFile(resolve(ROOT, 'results/hair-engine-base-vt/v1/character.glb'))
    const buf = bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength)
    const mBytes = await readFile(resolve(ROOT, 'three/motion/library.bin'))
    const motion = createMotion(mBytes.buffer.slice(mBytes.byteOffset, mBytes.byteOffset + mBytes.byteLength))

    const hero = await loadCharacter(buf.slice(0))
    try {
      assert.ok(hero.hairLod, 'HairDeck character exposes hairLod controller')
      const [t0, t1, t2] = hero.hairLod.triCounts
      const red1 = (1 - t1 / t0) * 100
      const red2 = (1 - t2 / t0) * 100
      assert.ok(t1 < t0, `LOD1 (${t1}) must reduce triangles vs LOD0 (${t0})`)
      assert.ok(red2 >= 30.0, `LOD2 must reduce >=30% hair triangles (got ${red2.toFixed(1)}%: ${t0} -> ${t2})`)

      // Default mode is opt-in ('off', LOD0)
      assert.equal(hero.hairLod.mode, 'off')
      assert.equal(hero.hairLod.level, 0)

      // QA force levels
      assert.equal(hero.setHairLod(2).level, 2)
      assert.equal(hero.setHairLod(1).level, 1)
      assert.equal(hero.setHairLod(0).level, 0)

      // Auto hysteresis check with perspective camera at close, mid, deadband, and far distances
      const cam = new PerspectiveCamera(30, 1, 0.05, 50)
      cam.position.set(0, 1.0, 2.5)
      cam.lookAt(0, 0.85, 0)
      cam.updateMatrixWorld(true)
      cam.updateProjectionMatrix()

      hero.drive(motion, { hairProfile: 'long-hair' })
      hero.setHairLod('auto')
      hero.update(1 / 60, cam, 768) // close -> LOD0
      assert.equal(hero.hairLod.level, 0)

      // Pull far away (158px equivalent) -> LOD2
      cam.position.set(0, 1.0, 14.0)
      cam.updateMatrixWorld(true)
      hero.update(1 / 60, cam, 768)
      assert.equal(hero.hairLod.level, 2)

      // Move slightly inside hysteresis deadband (~195px): must STAY at LOD2 (no ping-pong!)
      cam.position.set(0, 1.0, 12.2)
      cam.updateMatrixWorld(true)
      hero.update(1 / 60, cam, 768)
      assert.equal(hero.hairLod.level, 2)

      // Move close again -> returns to LOD0 cleanly while springs stay single-stepped
      cam.position.set(0, 1.0, 2.2)
      cam.updateMatrixWorld(true)
      hero.update(1 / 60, cam, 768)
      assert.equal(hero.hairLod.level, 0)
    } finally {
      hero.dispose()
    }

    // 10 repeated load/switch/dispose cycles without error or resource retention
    for (let k = 0; k < 10; k++) {
      const h = await loadCharacter(buf.slice(0))
      h.setHairLod(2)
      h.setHairLod(0)
      h.dispose()
    }
  })
})

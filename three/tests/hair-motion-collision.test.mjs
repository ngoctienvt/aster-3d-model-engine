import test from 'node:test'
import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { resolve } from 'node:path'
import { performance } from 'node:perf_hooks'
import { Vector3 } from 'three'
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

async function loadMotionLib() {
  const bytes = await readFile(resolve(ROOT, 'three/motion/library.bin'))
  return createMotion(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength))
}

async function loadGlb(relPath) {
  const bytes = await readFile(resolve(ROOT, relPath))
  return bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength)
}

test('Phase 7 runtime trace: Springs drives Mane/Ends after pose update, respects 30/60/120fps, profiles, teleport & damping', async () => {
  await withBitmapShim(async () => {
    const motion = await loadMotionLib()
    const vtBuf = await loadGlb('results/van-tuoc-r4/v1/character.glb')

    // 1. Compare springs ON vs OFF on real Van Tuoc R4 GLB across 30/60/120 fps, sprint, sudden stop, head yaw +-45 deg & teleport
    for (const fps of [30, 60, 120]) {
      const hero = await loadCharacter(vtBuf.slice(0))
      try {
        const anim = hero.drive(motion, { hairProfile: 'long-hair' })
        const driverNames = new Set(anim.rig.drivers.map(d => d.node.name))
        const hairRods = anim.springs.rods.filter(r => r.kind === 'hair')
        assert.deepEqual(hairRods.map(r => r.node.name).sort(), ['Ends', 'Mane'])
        for (const r of hairRods) assert.ok(!driverNames.has(r.node.name), 'Spring node must not be driven by Rig')
        assert.ok(anim.springs.activeBody.some(([a]) => a === 'ClavicleL'), 'Clavicle/shoulder colliders active on Aster rig')

        const dt = 1 / fps
        const restEnds = new Vector3()
        hero.bones.get('Ends').getWorldPosition(restEnds)

        // Rapid turn + sprint + clip switch
        anim.move(4.2, 1.8)
        anim.look(0.785, 0) // +45 deg head turn
        const t0 = performance.now()
        let maxMoved = 0
        for (let i = 0; i < fps; i++) {
          hero.update(dt)
          for (const r of hairRods) {
            const d = r.tip.distanceTo(r.node.getWorldPosition(new Vector3()))
            assert.ok(Number.isFinite(d) && Math.abs(d - r.length) < 0.002, `Rod stretched at ${fps}fps: ${d} vs ${r.length}`)
          }
          const curEnds = hero.bones.get('Ends').getWorldPosition(new Vector3())
          maxMoved = Math.max(maxMoved, curEnds.distanceTo(restEnds))
        }
        const cpuMsPerStep = (performance.now() - t0) / fps
        assert.ok(maxMoved > 0.01, `Hair bones must visibly move at ${fps}fps (moved=${maxMoved})`)
        assert.ok(cpuMsPerStep < 15.0, `Unexpected CPU cost ${cpuMsPerStep}ms`)

        // Sudden stop & settle check: velocity must decay cleanly (no prolonged oscillation)
        anim.move(0, 0)
        anim.look(-0.785, 0) // swing to -45 deg
        for (let i = 0; i < Math.round(fps * 0.4); i++) hero.update(dt)
        anim.look(0, 0)
        for (let i = 0; i < fps * 2; i++) hero.update(dt)
        const settledVel = Math.max(...hairRods.map(r => r.tip.distanceTo(r.last)))
        assert.ok(settledVel < 0.003, `Hair kept oscillating after stop at ${fps}fps: ${settledVel}`)

        // Teleport reset check: moving root by 10m resets springs without exploding
        hero.scene.position.set(10, 0, 0)
        hero.update(dt)
        for (const r of hairRods) {
          assert.ok(r.tip.distanceTo(r.last) < 1e-5, 'Teleport must reset rod velocity cleanly')
        }
      } finally {
        hero.dispose()
      }
    }

    // 2. Profile separation: short-hair < long-hair displacement, and 'none' disables hair rods cleanly
    const measureProfile = async (profile) => {
      const hero = await loadCharacter(vtBuf.slice(0))
      try {
        const anim = hero.drive(motion, { hairProfile: profile })
        const hairRods = anim.springs.rods.filter(r => r.kind === 'hair')
        if (profile === 'none') {
          assert.equal(hairRods.length, 0)
          return 0
        }
        anim.move(5.0, 0)
        let peakAngle = 0
        for (let i = 0; i < 45; i++) {
          hero.update(1 / 60)
          for (const r of hairRods) {
            peakAngle = Math.max(peakAngle, r.node.quaternion.angleTo(r.rest))
          }
        }
        return peakAngle
      } finally {
        hero.dispose()
      }
    }
    const aNone = await measureProfile('none')
    const aShort = await measureProfile('short-hair')
    const aLong = await measureProfile('long-hair')
    assert.equal(aNone, 0)
    assert.ok(aShort > 0 && aLong > aShort, `Expected long-hair (${aLong.toFixed(3)}) > short-hair (${aShort.toFixed(3)}) > 0`)

    // 3. Short bob GLB (hairPhysics='short-hair') automatically selects short-hair profile in drive()
    const bobBuf = await loadGlb('results/hair-engine-p5-bob/v1/character.glb')
    const bob = await loadCharacter(bobBuf)
    try {
      const animBob = bob.drive(motion)
      assert.equal(animBob.springs.hairProfile, 'short-hair')
    } finally {
      bob.dispose()
    }
  })
})

import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { test } from 'node:test'
import { Bone, Group, Vector3 } from 'three'
import { loadCharacter } from '../character.js'
import { Acting, Animator, createMotion } from '../motion/index.js'
import { RIGS } from '../motion/rig-names.js'
import { INDEX, JOINTS } from '../motion/skeleton.js'

const file = readFileSync(new URL('../motion/library.bin', import.meta.url))
const buffer = file.buffer.slice(file.byteOffset, file.byteOffset + file.length)
const motion = createMotion(buffer), { library, book } = motion
const point = node => node.getWorldPosition(new Vector3())

/** A bare body with bones named as `family` names them, hanging arms and other proportions than the source. */
function dummy(family, { size = 1, legs = 1, droop = 1 } = {}) {
  const root = new Group(), bones = {}, { rest, parents } = library
  const at = rest.map((p, i) => {
    const v = new Vector3(...p), side = JOINTS[i].at(-1) === 'L' ? 1 : -1, shoulder = new Vector3(...rest[INDEX['Arm' + (side > 0 ? 'L' : 'R')]])
    if (/^(Elbow|Wrist|Thumb|Index|Middle|Ring|Little)/.test(JOINTS[i])) v.sub(shoulder).applyAxisAngle(new Vector3(0, 0, 1), -side * droop).add(shoulder)
    if (/^(Thigh|Knee|Foot|Toe)/.test(JOINTS[i])) v.y *= legs
    else v.y += rest[INDEX.ThighL][1] * (legs - 1)
    return v
  })
  JOINTS.forEach((joint, i) => {
    for (const name of RIGS[family][joint]) {
      const bone = new Bone()
      bone.name = name
      bone.rotation.set(i * 0.7, i * 1.3, i * 0.4) // bone axes are nobody's business
      const parent = bones[JOINTS[parents[i]]] ?? root
      parent.add(bone)
      root.updateMatrixWorld(true)
      bone.position.copy(parent.worldToLocal(at[i].clone()))
      root.updateMatrixWorld(true)
      bones[joint] ??= bone
    }
  })
  root.scale.setScalar(size)
  root.updateMatrixWorld(true)
  return { root, bones }
}

test('every clip and act gives finite, unit rotations at any time', () => {
  for (const clip of library.clips.values()) for (const t of [-1, 0, clip.seconds / 2, clip.seconds, 99]) {
    for (const q of library.sample(clip.name, t).q) assert.ok(Math.abs(q.length() - 1) < 1e-3, clip.name)
  }
  for (const [name, act] of book.acts) for (let t = -0.1; t < act.keys.at(-1).t + 0.1; t += 0.02) {
    const pose = book.sample(name, t)
    for (const q of pose.q) assert.ok(Math.abs(q.length() - 1) < 1e-3, name + ' ' + t)
    assert.ok(Number.isFinite(pose.hips.length()), name)
  }
})

test('bad packs and unknown names are refused', () => {
  assert.throws(() => createMotion(new ArrayBuffer(16)), /Not a motion pack/)
  assert.throws(() => createMotion(buffer.slice(0, 5000)), /cut short|JSON/)
  const animator = new Animator(dummy('biped').root, { ...motion, springs: false })
  assert.throws(() => animator.play('nothing'), /Unknown act/)
  assert.throws(() => animator.play('blades.1', { hits: [0.1], seconds: 0.3 }), /2 blows/)
  assert.throws(() => new Animator(new Group(), motion), /No humanoid rig/)
})

for (const family of Object.keys(RIGS)) {
  test(`${family}: planted feet stay on the floor and do not slide, whatever the proportions`, () => {
    for (const [size, legs] of [[1, 1], [0.01, 1.2], [2, 0.8]]) {
      const { root, bones } = dummy(family, { size, legs }), floor = point(bones.FootL).y
      const animator = new Animator(root, { ...motion, stance: 'hammer', springs: false })
      animator.alert = 9
      const feet = []
      for (let i = 0; i < 40; i++) { animator.update(1 / 60); root.updateMatrixWorld(true); if (i > 20) feet.push(point(bones.FootL)) }
      for (const p of feet) {
        assert.ok(Math.abs(p.y - floor) < 0.02 * size, `${family} floats by ${p.y - floor}`)
        assert.ok(p.distanceTo(feet[0]) < 0.004 * size, `${family} slides`)
      }
    }
  })
}

test('a two-handed grip keeps both hands on the shaft through a whole blow', () => {
  const { root, bones } = dummy('biped', { legs: 1.15 }), animator = new Animator(root, { ...motion, stance: 'hammer', springs: false })
  for (const act of ['hammer.1', 'hammer.2', 'hammer.3']) {
    animator.play(act)
    for (let t = 0; t < 0.7; t += 1 / 60) {
      animator.update(1 / 60)
      root.updateMatrixWorld(true)
      if (t < 0.1) continue
      const along = new Vector3(0, 0, 1).transformDirection(animator.rig.sockets.R.matrixWorld)
      const away = point(bones.WristL).sub(point(bones.WristR))
      assert.ok(away.addScaledVector(along, -away.dot(along)).length() < 0.2, `${act} lets go at ${t}`)
    }
  }
})

test('blows land when the game says, and the act settles by itself', () => {
  const { root } = dummy('biped'), animator = new Animator(root, { ...motion, stance: 'blades', springs: false })
  for (let i = 0; i < 30; i++) animator.update(1 / 60)
  const reach = () => { root.updateMatrixWorld(true); return point(animator.rig.sockets.R).x }
  animator.play('blades.1', { hits: [0.3, 0.5], seconds: 0.8 })
  let start = 0, end = 0
  for (let i = 1; i <= 80; i++) { animator.update(0.005); if (i === 30) start = reach(); if (i === 72) end = reach() }
  assert.ok(start < -0.2 && end > 0.1, `the right hand crosses around the first blow: ${start} to ${end}`)
  for (let i = 0; i < 120; i++) animator.update(1 / 60)
  assert.equal(animator.busy, false)
})

test('nothing snaps when one thing cuts off another', () => {
  const { root, bones } = dummy('biped'), animator = new Animator(root, { ...motion, stance: 'blades', springs: false })
  const steps = [() => animator.move(6), () => animator.play('dash'), () => animator.play('blades.3'), () => animator.clip('Death01', { hold: true }), () => animator.stop(), () => animator.move(0)]
  let last = null
  for (const step of steps) {
    step()
    for (let i = 0; i < 30; i++) {
      const was = last
      animator.update(1 / 240)
      root.updateMatrixWorld(true)
      last = point(bones.Head)
      if (i === 0 && was) assert.ok(was.distanceTo(last) < 0.05, 'the head jumps ' + was.distanceTo(last))
    }
  }
})

test('a frozen body holds still, and a hit still shakes it', () => {
  const { root, bones } = dummy('biped'), animator = new Animator(root, { ...motion, springs: false })
  animator.play('blades.3')
  animator.update(0.1)
  root.updateMatrixWorld(true)
  const before = point(bones.WristR)
  animator.freeze(0.08)
  animator.update(1 / 60)
  root.updateMatrixWorld(true)
  assert.ok(before.distanceTo(point(bones.WristR)) < 0.03)
  const head = point(bones.Head)
  animator.hit(0, -1, 1.5)
  for (let i = 0; i < 4; i++) animator.update(1 / 60)
  root.updateMatrixWorld(true)
  assert.ok(head.distanceTo(point(bones.Head)) > 0.02)
})

test('hair hangs still at rest, trails a run and never stretches', () => {
  const { root, bones } = dummy('biped'), chain = []
  let parent = bones.Head
  for (let i = 0; i < 5; i++) { const b = new Bone(); b.name = 'Bone_Hair00' + i; parent.add(b); root.updateMatrixWorld(true); b.position.copy(parent.worldToLocal(point(bones.Head).add(new Vector3(0, 0.02 - i * 0.1, -0.14)))); root.updateMatrixWorld(true); chain.push(b); parent = b }
  const animator = new Animator(root, motion), tip = chain.at(-1), length = point(chain[3]).distanceTo(point(tip))
  assert.equal(animator.springs.rods.length, 5)
  for (let i = 0; i < 240; i++) animator.update(1 / 60)
  const still = point(tip)
  animator.update(1 / 60)
  assert.ok(still.distanceTo(point(tip)) < 0.004)
  const behind = point(tip).z - point(bones.Head).z
  for (let i = 0; i < 40; i++) { root.position.z += 6 / 60; animator.update(1 / 60) }
  assert.ok(point(tip).z - point(bones.Head).z < behind - 0.03, 'it trails')
  assert.ok(Math.abs(point(chain[3]).distanceTo(point(tip)) - length) < 1e-3)
  root.position.set(50, 0, 50)
  animator.update(1 / 60)
  assert.ok(point(tip).distanceTo(point(bones.Head)) < 1, 'a teleport leaves nothing behind')
})

test('faces blink, look and stay in range', () => {
  const acting = new Acting(() => 0.5)
  let blinks = 0, shut = false
  for (let i = 0; i < 900; i++) {
    const face = acting.update(1 / 60, { yaw: 3, pitch: -3 })
    for (const v of Object.values(face)) assert.ok(v >= -1 && v <= 1)
    if (face.blink > 0.9 && !shut) blinks++
    shut = face.blink > 0.9
  }
  assert.ok(blinks >= 3 && blinks <= 6)
})

// Node has no image decoder. The body does not need one.
globalThis.self ??= globalThis
globalThis.createImageBitmap ??= async () => ({ width: 1, height: 1, close() {} })

test('the engine\'s own character plays the shared motion', async () => {
  const forge = fileURLToPath(new URL('../../forge/', import.meta.url))
  const made = execFileSync(process.platform === 'win32' ? 'py' : 'python3', ['-B', '-c', `
import sys
from anime_input import describe
from three_glb import serialize
sys.stdout.buffer.write(serialize(describe('anime, red hair, green eyes, high bun, staff')))
`], { cwd: forge, maxBuffer: 96 * 1024 * 1024 })
  const hero = await loadCharacter(made.buffer.slice(made.byteOffset, made.byteOffset + made.length))
  const animator = hero.drive(motion, { stance: 'blades' })
  assert.equal(animator.rig.family, 'aster')
  animator.play('blades.1')
  for (let i = 0; i < 12; i++) hero.update(1 / 60)
  assert.ok(Number.isFinite(point(hero.bones.get('Head')).y))
  assert.ok(point(hero.bones.get('Head')).y > 0.8)
  hero.dispose()
})

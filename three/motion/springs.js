// Hair, skirts and ribbons that lag behind the body. Each bone is a rod whose tip keeps its momentum and is drawn back to where the
// model holds it. Works on whatever loose chains a model has.
import { Matrix4, Quaternion, Vector3 } from 'three'
import { INDEX } from './skeleton.js'

const HAIR = /hair|发|髪|辫|mane|ends|bang|braid/i
const CLOTH = /skirt|piao|スカート|裙|帯|带|结|ribbon|cape|cloak|tail|hem|舌/i
const SKIP = /shadow|dummy|_end$|调整|捩|twist/i
const FEEL = {
  hair: { stiff: 48, drag: 10, gravity: 3, limit: 0.36, radius: 0.024 },
  cloth: { stiff: 38, drag: 11, gravity: 3.4, limit: 0.5, radius: 0.0 },
}
export const HAIR_PROFILES = {
  'short-hair': { stiff: 72, drag: 13.5, gravity: 2.0, limit: 0.20, radius: 0.016 },
  'medium-hair': { stiff: 52, drag: 11.0, gravity: 2.6, limit: 0.30, radius: 0.024 },
  'long-hair': { stiff: 46, drag: 10.5, gravity: 3.0, limit: 0.36, radius: 0.030 },
  'none': null,
}
/** What loose parts may not pass through: [from, to, radius] on the common body, in its metres. */
const BODY = [
  ['Head', 'Head', 0.102],
  ['Neck', 'Chest', 0.088],
  ['Chest', 'Hips', 0.118],
  ['ClavicleL', 'ArmL', 0.072],
  ['ClavicleR', 'ArmR', 0.072],
  ['ArmL', 'ElbowL', 0.058],
  ['ArmR', 'ElbowR', 0.058],
  ['ThighL', 'KneeL', 0.085],
  ['ThighR', 'KneeR', 0.085],
  ['KneeL', 'FootL', 0.06],
  ['KneeR', 'FootR', 0.06],
]
const SAMPLES = [0.52, 0.78, 1.0]
const STEP = 1 / 60

export class Springs {
  constructor(rig, { hairProfile } = {}) {
    this.rig = rig
    this.hairProfile = hairProfile ?? null
    const hairFeel = hairProfile && hairProfile in HAIR_PROFILES ? HAIR_PROFILES[hairProfile] : FEEL.hair
    this.owed = 0
    this.rods = []
    this.activeBody = BODY.filter(([a, b]) => rig.present[INDEX[a]] && rig.present[INDEX[b]])
    const held = new Set(rig.drivers.map(d => d.node)), root = rig.root
    root.updateWorldMatrix(true, true)
    this.units = rig.size
    root.traverse(node => {
      if (held.has(node) || node.isMesh || SKIP.test(node.name) || !node.parent) return
      const isHair = HAIR.test(node.name)
      const feel = isHair ? hairFeel : CLOTH.test(node.name) ? FEEL.cloth : null
      if (!feel) return
      const child = node.children.find(c => !c.isMesh && c.position.lengthSq() > 1e-10)
      // (a last bone goes on as far as it came)
      const axis = child ? child.position.clone() : node.position.clone().applyQuaternion(node.quaternion.clone().invert())
      const length = axis.length() * node.getWorldScale(new Vector3()).x
      if (length < 0.004 * this.units) return
      const nodePos = node.getWorldPosition(new Vector3())
      const restDir = axis.clone().applyQuaternion(node.getWorldQuaternion(new Quaternion())).normalize()
      const restTip = nodePos.clone().addScaledVector(restDir, length)
      const inside = this.inside(nodePos, restTip, feel.radius)
      // (a skirt flares out level and no further)
      const hangs = feel === FEEL.cloth && restDir.y < -0.3
      this.rods.push({
        node, kind: isHair ? 'hair' : 'cloth', feel, hangs,
        axis: axis.normalize(), length, rest: node.quaternion.clone(),
        tip: new Vector3(), last: new Vector3(), inside,
      })
    })
    this.reset()
  }

  /** Parts that rest close to the body keep their rest clearance without popping, while free hair gets bundle radius. */
  inside(start, tip, bundleRadius = 0) {
    return this.activeBody.map(([a, b, radius]) => {
      const wa = this.world(a, one), wb = this.world(b, two)
      let minClear = radius + bundleRadius
      for (const t of SAMPLES) {
        sample.lerpVectors(start, tip, t)
        const d = nearest(sample, wa, wb).distanceTo(sample) / this.units * 0.98
        if (d < minClear) minClear = d
      }
      return Math.max(0.005, minClear)
    })
  }

  world(joint, out) { return out.copy(this.rig.rest[INDEX[joint]] ?? this.rig.rest[0]).applyMatrix4(this.rig.root.matrixWorld) }

  reset() {
    for (const rod of this.rods) rod.node.quaternion.copy(rod.rest)
    this.rig.root.updateWorldMatrix(true, true)
    for (const rod of this.rods) {
      rod.tip.copy(rod.axis).multiplyScalar(rod.length).applyQuaternion(turnOf(rod.node, spin)).add(one.setFromMatrixPosition(rod.node.matrixWorld))
      rod.last.copy(rod.tip)
    }
    this.owed = 0
    this.place = this.rig.root.getWorldPosition(new Vector3())
  }

  update(dt, wind = null) {
    if (!this.rods.length) return
    this.rig.root.updateWorldMatrix(true, true)
    const here = one.setFromMatrixPosition(this.rig.root.matrixWorld)
    if (here.distanceTo(this.place) > 2.5 * this.units) return this.reset()
    this.place.copy(here)
    this.colliders = this.activeBody.map(([a, b, r]) => ({ a: this.joint(a), b: this.joint(b), r }))
    this.owed = Math.min(this.owed + dt, 3 * STEP)
    const steps = Math.floor(this.owed / STEP + 1e-6)
    this.owed -= steps * STEP
    for (const rod of this.rods) this.swing(rod, steps, wind)
  }

  joint(name) {
    const { rig } = this, i = INDEX[name]
    return new Vector3().copy(rig.present[i] ? rig.at[i] : rig.at[0]).applyMatrix4(rig.root.matrixWorld)
  }

  swing(rod, steps, wind) {
    const { node, feel } = rod
    root.setFromMatrixPosition(node.matrixWorld.multiplyMatrices(node.parent.matrixWorld, node.matrix.compose(node.position, rod.rest, node.scale)))
    aim.copy(rod.axis).applyQuaternion(turnOf(node, spin))
    const sampleList = rod.kind === 'hair' ? SAMPLES : [1.0]
    for (let i = 0; i < steps; i++) {
      move.subVectors(rod.tip, rod.last).multiplyScalar(Math.exp(-feel.drag * STEP))
      rod.last.copy(rod.tip)
      const pull = 1 - Math.exp(-feel.stiff * STEP * STEP * 9)
      rod.tip.add(move)
      rod.tip.lerp(goal.copy(aim).multiplyScalar(rod.length).add(root), pull)
      rod.tip.y -= feel.gravity * this.units * STEP * STEP
      if (wind) rod.tip.addScaledVector(wind, STEP * STEP)
      for (let k = 0; k < this.colliders.length; k++) {
        const c = this.colliders[k], gap = rod.inside[k] * this.units
        for (const t of sampleList) {
          sample.lerpVectors(root, rod.tip, t)
          const closest = nearest(sample, c.a, c.b), d = closest.distanceTo(sample)
          if (d < gap && d > 1e-6) {
            push.subVectors(sample, closest).divideScalar(d)
            const pen = (gap - d) / Math.max(t, 0.35)
            rod.tip.addScaledVector(push, pen)
            // Damp inward normal velocity so hair glides off shoulders/back instead of bouncing
            const vIn = vel.subVectors(rod.tip, rod.last).dot(push)
            if (vIn < 0) rod.last.addScaledVector(push, vIn * 0.75)
          }
        }
      }
      this.tie(rod)
    }
    this.tie(rod)
    move.subVectors(rod.tip, root).normalize()
    bent.setFromUnitVectors(aim, move)
    node.parent.matrixWorld.decompose(two, spin, three)
    node.quaternion.copy(spin).invert().multiply(bent).multiply(spin).multiply(rod.rest)
    node.matrix.compose(node.position, node.quaternion, node.scale)
    node.matrixWorld.multiplyMatrices(node.parent.matrixWorld, node.matrix)
  }

  /** A rod keeps its length and does not fold back over itself. */
  tie(rod) {
    move.subVectors(rod.tip, root).normalize()
    const cos = move.dot(aim), least = Math.cos(rod.feel.limit)
    if (cos < least) {
      move.addScaledVector(aim, -cos)
      if (move.lengthSq() < 1e-8) move.copy(aim)
      else move.normalize().multiplyScalar(Math.sin(rod.feel.limit)).addScaledVector(aim, least)
    }
    if (rod.hangs && move.y > 0.05) { move.y = 0.05; move.normalize() }
    rod.tip.copy(move).multiplyScalar(rod.length).add(root)
  }
}

const one = new Vector3(), two = new Vector3(), three = new Vector3(), near = new Vector3()
const root = new Vector3(), aim = new Vector3(), move = new Vector3(), goal = new Vector3()
const sample = new Vector3(), push = new Vector3(), vel = new Vector3()
const spin = new Quaternion(), bent = new Quaternion(), clean = new Matrix4()
function turnOf(node, out) { clean.extractRotation(node.matrixWorld); return out.setFromRotationMatrix(clean) }
function nearest(p, a, b) {
  near.subVectors(b, a)
  const length = near.lengthSq(), k = length > 1e-10 ? Math.min(1, Math.max(0, goalless.subVectors(p, a).dot(near) / length)) : 0
  return near.multiplyScalar(k).add(a)
}
const goalless = new Vector3()

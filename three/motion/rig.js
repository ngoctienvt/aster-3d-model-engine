// Puts a pose of the common body on a model, whatever its bones are called, however they are turned and whatever its proportions.
// Feet go where the motion puts them and a two-handed grip stays closed, because both are solved again on the model's own limbs.
import { Group, Matrix4, Quaternion, Vector3 } from 'three'
import { findRig } from './rig-names.js'
import { INDEX, JOINTS, frame, reach } from './skeleton.js'

/** How far down the shaft the left hand holds on, in metres. */
export const APART = 0.34
const NEXT = { Arm: 'Elbow', Elbow: 'Wrist', Thigh: 'Knee', Knee: 'Foot' }
const HINGE = { L: new Vector3(0, -1, 0), R: new Vector3(0, 1, 0) }
const LEG_HINGE = new Vector3(1, 0, 0)
const PALM = { L: new Vector3(0.085, -0.03, 0.01), R: new Vector3(-0.085, -0.03, 0.01) }
// A weapon points along +Z with its edge toward +Y. In a fist it leaves on the side of the thumb, its edge past the knuckles.
const HELD = { L: new Quaternion().setFromAxisAngle(new Vector3(0, 0, 1), -Math.PI / 2), R: new Quaternion().setFromAxisAngle(new Vector3(0, 0, 1), Math.PI / 2) }

export class Rig {
  constructor(root, skeleton) {
    const { family, bones, carrier } = findRig(root)
    this.root = root
    this.family = family
    this.skeleton = skeleton
    root.updateWorldMatrix(true, true)
    const inverse = root.matrixWorld.clone().invert(), local = new Matrix4(), scale = new Vector3()
    const restOf = node => {
      const at = new Vector3(), turn = new Quaternion()
      local.multiplyMatrices(inverse, node.matrixWorld).decompose(at, turn, scale)
      return { at, turn }
    }
    const jointOf = new Map()
    for (const [joint, nodes] of bones) for (const node of nodes) jointOf.set(node, INDEX[joint])
    this.at = JOINTS.map(() => new Vector3())
    this.turn = JOINTS.map(() => new Quaternion())
    this.rest = JOINTS.map(joint => (bones.get(joint).length ? restOf(bones.get(joint)[0]).at : null))
    this.present = this.rest.map(Boolean)
    this.above = JOINTS.map((_, i) => { let p = skeleton.parents[i]; while (p >= 0 && !this.present[p]) p = skeleton.parents[p]; return p })
    this.align = JOINTS.map((joint, i) => this.alignment(joint, i))
    this.drivers = []
    for (const node of jointOf.keys()) {
      let up = node.parent
      while (up && up !== root && !jointOf.has(up)) up = up.parent
      this.drivers.push({ node, joint: jointOf.get(node), above: jointOf.get(up) ?? -1, rest: restOf(node).turn, parent: restOf(node.parent).turn })
    }
    const hips = carrier ?? bones.get('Hips')[0]
    this.carrier = { node: hips, rest: restOf(hips).at, toParent: local.multiplyMatrices(inverse, hips.parent.matrixWorld).clone().invert() }
    const reachOf = (from, side, points) => points[INDEX[NEXT[from] + side]].distanceTo(points[INDEX[from + side]])
    this.limbs = {}
    for (const side of ['L', 'R']) {
      for (const [upper, lower, hinge] of [['Arm', 'Elbow', HINGE[side]], ['Thigh', 'Knee', LEG_HINGE]]) {
        const [i, j] = [INDEX[upper + side], INDEX[lower + side]], k = INDEX[NEXT[lower] + side]
        this.limbs[upper + side] = { i, j, k, a: reachOf(upper, side, this.rest), b: reachOf(lower, side, this.rest),
          first: this.restFrame(i, j, hinge), second: this.restFrame(j, k, hinge) }
      }
    }
    const legs = points => reachOf('Thigh', 'L', points) + reachOf('Knee', 'L', points)
    const arms = points => reachOf('Arm', 'L', points) + reachOf('Elbow', 'L', points)
    /** How many of the model's units go into one metre of the common body. */
    this.scale = legs(this.rest) / legs(skeleton.rest)
    /** The same in the scene's units, with the model as large as it stands. */
    this.size = this.scale * root.getWorldScale(new Vector3()).x
    this.armScale = arms(this.rest) / arms(skeleton.rest)
    this.sockets = Object.fromEntries(['L', 'R'].map(side => [side, this.socket(side, bones.get('Wrist' + side)[0], restOf)]))
  }

  /** Models rest with hanging or half-raised arms. This turns their limbs to the T pose first. */
  alignment(joint, i) {
    const part = joint.replace(/\d?[LR]$/, ''), side = joint.at(-1)
    const turn = new Quaternion()
    if (/^(Wrist|Thumb|Index|Middle|Ring|Little)$/.test(part)) return turn.copy(this.between('Elbow' + side, 'Wrist' + side))
    return NEXT[part] && this.present[i] ? turn.copy(this.between(joint, NEXT[part] + side)) : turn
  }

  /** A limb bone's direction and hinge as the model rests, so that turning it includes the way to the T pose. */
  restFrame(i, j, hinge) {
    const axis = hinge.clone().applyQuaternion(this.align[i].clone().invert())
    return frame(this.rest[j].clone().sub(this.rest[i]).normalize(), axis).invert()
  }

  between(from, to) {
    const own = this.rest[INDEX[to]].clone().sub(this.rest[INDEX[from]]).normalize()
    const common = this.skeleton.rest[INDEX[to]].clone().sub(this.skeleton.rest[INDEX[from]]).normalize()
    return new Quaternion().setFromUnitVectors(own, common)
  }

  socket(side, wrist, restOf) {
    const group = new Group(), scale = wrist.getWorldScale(new Vector3()).x / this.root.getWorldScale(new Vector3()).x
    const inverse = this.align[INDEX['Wrist' + side]].clone().multiply(restOf(wrist).turn).invert()
    group.name = 'grip-' + side
    group.quaternion.copy(inverse).multiply(HELD[side])
    group.position.copy(PALM[side]).multiplyScalar(this.armScale / scale).applyQuaternion(inverse)
    // (what is held is modelled in the scene's own units)
    group.scale.setScalar(1 / wrist.getWorldScale(new Vector3()).x)
    wrist.add(group)
    return group
  }

  apply(pose) {
    const { skeleton, at, turn, rest, above } = this, body = skeleton.solve(pose)
    for (let i = 0; i < JOINTS.length; i++) turn[i].multiplyQuaternions(body.turn[i], this.align[i])
    this.walk(pose)
    for (const side of ['L', 'R']) this.leg(side, body)
    this.walk(pose)
    if (pose.grip > 0.01) this.hold(pose.grip, body)
    const { carrier } = this
    carrier.node.position.copy(pose.hips).multiplyScalar(this.scale).add(carrier.rest).applyMatrix4(carrier.toParent)
    for (const d of this.drivers) {
      up.copy(d.parent)
      if (d.above >= 0) up.premultiply(turn[d.above])
      d.node.quaternion.copy(up.invert()).multiply(turn[d.joint]).multiply(d.rest)
    }
  }

  /** Where each joint of the model ends up under the turns worked out so far. */
  walk(pose) {
    const { at, turn, rest, above } = this
    for (let i = 0; i < JOINTS.length; i++) {
      if (!this.present[i]) continue
      const p = above[i]
      if (p < 0) at[i].copy(pose.hips).multiplyScalar(this.scale).add(rest[i])
      else at[i].subVectors(rest[i], rest[p]).applyQuaternion(turn[p]).add(at[p])
    }
  }

  limb(name, goal, pole) {
    const limb = this.limbs[name]
    reach(this.at[limb.i], goal, pole, limb.a, limb.b, solved)
    this.turn[limb.i].copy(frame(solved.first, solved.hinge)).multiply(limb.first)
    this.turn[limb.j].copy(frame(solved.second, solved.hinge)).multiply(limb.second)
  }

  leg(side, body) {
    const foot = INDEX['Foot' + side], common = this.skeleton.rest[foot]
    goal.copy(body.at[foot]).sub(common).multiplyScalar(this.scale)
    goal.y = Math.max(goal.y, -0.015 * this.scale) + this.rest[foot].y
    goal.x += common.x * this.scale
    goal.z += this.rest[foot].z
    pole.copy(body.at[INDEX['Knee' + side]]).multiplyScalar(2).sub(body.at[foot]).sub(body.at[INDEX['Thigh' + side]]).normalize()
    // (a straight leg has no bend of its own to follow, so its toes decide)
    pole.multiplyScalar(0.7).add(ahead.set(0, 0, 0.3).applyQuaternion(body.turn[foot]))
    this.limb('Thigh' + side, goal, pole.normalize())
  }

  hold(grip, body) {
    const right = INDEX.WristR, left = INDEX.WristL
    goal.set(0, 0, -APART * this.armScale).applyQuaternion(body.turn[right]).add(this.at[right])
    goal.lerpVectors(this.at[left], goal, grip)
    pole.copy(body.at[INDEX.ElbowL]).multiplyScalar(2).sub(body.at[left]).sub(body.at[INDEX.ArmL]).add(ahead.set(0, -0.05, 0)).normalize()
    this.limb('ArmL', goal, pole)
  }
}

const up = new Quaternion(), goal = new Vector3(), pole = new Vector3(), ahead = new Vector3()
const solved = { first: new Vector3(), second: new Vector3(), hinge: new Vector3() }

// The common body every motion is written for: a T pose facing +Z with its left hand toward +X, in metres.
// Rotations are deltas from that pose, relative to the parent joint, so no bone axis of any model matters here.
import { Matrix4, Quaternion, Vector3 } from 'three'

const SIDED = ['Clavicle', 'Arm', 'Elbow', 'Wrist', 'Thigh', 'Knee', 'Foot', 'Toe']
const FINGER_NAMES = ['Thumb', 'Index', 'Middle', 'Ring', 'Little']
export const JOINTS = ['Hips', 'Spine', 'Chest', 'Neck', 'Head',
  ...['L', 'R'].flatMap(side => SIDED.map(part => part + side)),
  ...['L', 'R'].flatMap(side => FINGER_NAMES.flatMap(finger => [1, 2, 3].map(k => finger + k + side)))]
export const INDEX = Object.freeze(Object.fromEntries(JOINTS.map((name, i) => [name, i])))
export const LOWER = new Set([0, ...['L', 'R'].flatMap(s => ['Thigh', 'Knee', 'Foot', 'Toe'].map(p => INDEX[p + s]))])
export const ARMS = new Set(JOINTS.flatMap((name, i) => (/^(Clavicle|Arm|Elbow|Wrist|Thumb|Index|Middle|Ring|Little)/.test(name) ? [i] : [])))
export const FINGERS = { L: [], R: [] }
JOINTS.forEach((name, i) => { if (/^(Thumb|Index|Middle|Ring|Little)/.test(name)) FINGERS[name.at(-1)].push(i) })
const MIRROR = JOINTS.map(name => INDEX[name.replace(/[LR]$/, side => (side === 'L' ? 'R' : 'L'))] ?? INDEX[name])

export class Pose {
  constructor() {
    this.q = JOINTS.map(() => new Quaternion())
    /** Where the hips are, measured from where they stand in the T pose. */
    this.hips = new Vector3()
    /** 0 to 1: how firmly the left hand holds on to what the right hand carries. */
    this.grip = 0
  }

  copy(other) {
    this.q.forEach((q, i) => q.copy(other.q[i]))
    this.hips.copy(other.hips)
    this.grip = other.grip
    return this
  }

  /** Move toward another pose. `only` limits it to a set of joints; the hips' place goes with the hip joint. */
  blend(other, k, only) {
    if (k <= 0) return this
    for (let i = 0; i < this.q.length; i++) if (!only || only.has(i)) this.q[i].slerp(other.q[i], k)
    if (!only || only.has(0)) this.hips.lerp(other.hips, k)
    if (!only || only.has(INDEX.WristL)) this.grip += (other.grip - this.grip) * k
    return this
  }
}

export function mirror(from, to = new Pose()) {
  from.q.forEach((q, i) => to.q[MIRROR[i]].set(q.x, -q.y, -q.z, q.w))
  to.hips.set(-from.hips.x, from.hips.y, from.hips.z)
  to.grip = 0
  return to
}

export class Skeleton {
  constructor(rest, parents) {
    if (rest.length !== JOINTS.length || parents.length !== JOINTS.length) throw new Error('Motion pack has another skeleton')
    this.rest = rest.map(p => new Vector3(...p))
    this.parents = parents
    this.offset = this.rest.map((p, i) => (parents[i] < 0 ? p.clone() : p.clone().sub(this.rest[parents[i]])))
    this.turn = JOINTS.map(() => new Quaternion())
    this.at = JOINTS.map(() => new Vector3())
  }

  /** Fill `turn` and `at` with each joint's rotation and place in the body's own space. */
  solve(pose) {
    for (let i = 0; i < JOINTS.length; i++) {
      const parent = this.parents[i]
      if (parent < 0) {
        this.turn[i].copy(pose.q[i])
        this.at[i].copy(this.offset[i]).add(pose.hips)
      } else {
        this.turn[i].multiplyQuaternions(this.turn[parent], pose.q[i])
        this.at[i].copy(this.offset[i]).applyQuaternion(this.turn[parent]).add(this.at[parent])
      }
    }
    return this
  }
}

const basis = new Matrix4(), side = new Vector3(), square = new Vector3()
/** The rotation of a frame whose first axis is `main` and whose second lies toward `second`. */
export function frame(main, second, out = new Quaternion()) {
  side.crossVectors(main, second).normalize()
  square.crossVectors(side, main)
  return out.setFromRotationMatrix(basis.makeBasis(main, square, side))
}

const span = new Vector3(), bend = new Vector3()
/**
 * Two bones that reach from `root` to `goal`, bent toward `pole`.
 * Writes the directions of both bones and the axis of the hinge, and returns how much of the way they reach.
 */
export function reach(root, goal, pole, a, b, out) {
  span.subVectors(goal, root)
  const wanted = Math.max(1e-5, span.length()), most = (a + b) * 0.995
  const length = Math.min(most, Math.max(Math.abs(a - b) + 1e-3, wanted))
  span.divideScalar(wanted)
  bend.copy(pole).addScaledVector(span, -pole.dot(span))
  if (bend.lengthSq() < 1e-6) bend.set(span.y, span.z, span.x).addScaledVector(span, -(span.y * span.x + span.z * span.y + span.x * span.z))
  bend.normalize()
  const cos = Math.min(1, Math.max(-1, (a * a + length * length - b * b) / (2 * a * length)))
  out.first.copy(span).multiplyScalar(cos).addScaledVector(bend, Math.sqrt(1 - cos * cos)).normalize()
  out.second.copy(span).multiplyScalar(length).addScaledVector(out.first, -a).normalize()
  out.hinge.crossVectors(bend, span).normalize()
  return length / wanted
}

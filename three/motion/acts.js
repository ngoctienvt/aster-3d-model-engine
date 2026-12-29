// Key poses in the manner of anime action games: a short coil, a blow that crosses in two or three frames, and a held finish.
// An act is written by where hands, feet and hips are. This turns it into poses and moves between them with overlap: the hips lead,
// the arms follow and the wrists come last.
import { Euler, MathUtils, Quaternion, Vector3 } from 'three'
import { FINGERS, INDEX, Pose, frame, reach } from './skeleton.js'

const EASES = {
  smooth: k => k * k * (3 - 2 * k),
  in: k => k * k * k,
  out: k => 1 - (1 - k) ** 3,
  snap: k => 1 - (1 - k) ** 5,
  hold: k => k,
}
const LEAD = 0.012, LAG = 0.014
const FISTS = { grip: [62, 88, 48], fist: [80, 92, 60], open: [6, 10, 6], relax: [22, 30, 18], claw: [-6, 48, 40] }
const euler = new Euler(0, 0, 0, 'YXZ')
/** Degrees of pitch (forward), yaw (to the left) and roll (to the right). */
const turned = ([pitch = 0, yaw = 0, roll = 0] = []) => new Quaternion().setFromEuler(euler.set(pitch * MathUtils.DEG2RAD, yaw * MathUtils.DEG2RAD, roll * MathUtils.DEG2RAD))
const REST_ARM = { L: new Vector3(1, 0, 0), R: new Vector3(-1, 0, 0) }
const HINGE = { L: new Vector3(0, -1, 0), R: new Vector3(0, 1, 0) }
const restLeg = frame(new Vector3(0, -1, 0), new Vector3(1, 0, 0)).invert()

export class ActBook {
  constructor(library, acts) {
    this.skeleton = library.skeleton()
    this.acts = new Map()
    for (const [name, act] of Object.entries(acts)) this.acts.set(name, this.prepare(name, act))
  }

  act(name) {
    const act = this.acts.get(name)
    if (!act) throw new Error('Unknown act ' + name)
    return act
  }

  prepare(name, act) {
    let before = {}
    const keys = act.keys.map((given, i) => {
      // (a key only says what changes)
      const key = { ...before, ...given, ease: given.ease ?? 'smooth' }
      if (i && !(key.t > before.t)) throw new Error(`${name}: keys must follow each other`)
      before = key
      return this.solve(key)
    })
    return { name, hits: [], loop: false, ...act, keys, seconds: act.seconds ?? keys.at(-1).t }
  }

  solve(key) {
    const pose = new Pose(), { skeleton } = this, set = (joint, q) => pose.q[INDEX[joint]].copy(q)
    const spine = turned(key.spine), half = new Quaternion().slerp(spine, 0.45)
    pose.hips.fromArray(key.hips ?? [0, 0, 0])
    set('Hips', turned(key.turn))
    set('Spine', half)
    set('Chest', half.clone().invert().multiply(spine))
    skeleton.solve(pose)
    // The eyes stay on the enemy: the head is given in the body's space, not on top of the turning chest.
    const head = skeleton.turn[INDEX.Chest].clone().invert().multiply(turned(key.head))
    set('Neck', new Quaternion().slerp(head, 0.4))
    set('Head', pose.q[INDEX.Neck].clone().invert().multiply(head))
    const held = Object.fromEntries(['L', 'R'].map(side => [side, key[side] ? this.arm(pose, side, key[side]) : null]))
    pose.grip = key.grip ?? 0
    const feet = Object.fromEntries(['L', 'R'].map(side => {
      const [x, z, yaw = 0, lift = 0, pitch = 0] = key['foot' + side] ?? [side === 'L' ? 0.1 : -0.1, 0]
      return [side, { at: new Vector3(x, lift, z), turn: turned([pitch, yaw, 0]) }]
    }))
    // (a whole key can be written facing ahead and then turned, which is how spins are made)
    const spin = turned([0, key.spin ?? 0, 0])
    pose.q[0].premultiply(spin)
    pose.hips.applyQuaternion(spin)
    for (const foot of Object.values(feet)) { foot.at.applyQuaternion(spin); foot.turn.premultiply(spin) }
    return { t: key.t, ease: EASES[key.ease], pose, feet, held }
  }

  arm(pose, side, hand) {
    const { skeleton } = this, i = INDEX['Arm' + side], sign = side === 'L' ? 1 : -1
    const goal = new Vector3(...hand.at), chest = skeleton.solve(pose).turn[INDEX.Chest].clone()
    // The shoulder goes some of the way with the arm.
    const toward = goal.clone().sub(skeleton.at[i]).applyQuaternion(chest.clone().invert()).normalize()
    pose.q[INDEX['Clavicle' + side]].slerp(new Quaternion().setFromUnitVectors(REST_ARM[side], toward), 0.16)
    skeleton.solve(pose)
    const shoulder = skeleton.at[i], a = skeleton.offset[INDEX['Elbow' + side]].length(), b = skeleton.offset[INDEX['Wrist' + side]].length()
    const pole = new Vector3(...(hand.elbow ?? [0.55 * sign, -0.75, -0.35])).normalize(), out = { first: new Vector3(), second: new Vector3(), hinge: new Vector3() }
    reach(shoulder, goal, pole, a, b, out)
    const upper = frame(out.first, out.hinge).multiply(frame(REST_ARM[side], HINGE[side]).invert())
    const lower = frame(out.second, out.hinge).multiply(frame(REST_ARM[side], HINGE[side]).invert())
    const wrist = hand.blade ? this.gripping(side, new Vector3(...hand.blade), hand.edge ? new Vector3(...hand.edge) : out.second)
      : hand.fingers ? this.reaching(side, new Vector3(...hand.fingers), new Vector3(...(hand.palm ?? [0, -1, 0]))) : lower.clone()
    // The forearm carries half of the wrist's twist, as a real one does.
    const twist = lower.clone().invert().multiply(wrist)
    const share = 2 * Math.atan2(twist.x, twist.w), around = Math.atan2(Math.sin(share), Math.cos(share)) * 0.5
    lower.multiply(new Quaternion().setFromAxisAngle(new Vector3(1, 0, 0), around))
    pose.q[i].copy(skeleton.turn[INDEX['Clavicle' + side]]).invert().multiply(upper)
    pose.q[INDEX['Elbow' + side]].copy(upper).invert().multiply(lower)
    pose.q[INDEX['Wrist' + side]].copy(lower).invert().multiply(wrist)
    const curls = FISTS[hand.shape ?? (hand.blade ? 'grip' : 'relax')]
    for (const finger of FINGERS[side]) {
      const k = finger - FINGERS[side][0], thumb = k < 3, degrees = thumb ? curls[k % 3] * 0.35 : curls[k % 3]
      pose.q[finger].setFromAxisAngle(thumb ? THUMB[side] : CURL, -sign * degrees * MathUtils.DEG2RAD)
    }
    if (!hand.blade) return null
    // (where the weapon points is remembered as the chest sees it)
    chest.copy(skeleton.solve(pose).turn[INDEX.Chest]).invert()
    const fist = skeleton.turn[INDEX['Wrist' + side]]
    return { blade: new Vector3(0, 0, 1).applyQuaternion(fist).applyQuaternion(chest), knuckles: REST_ARM[side].clone().applyQuaternion(fist).applyQuaternion(chest) }
  }

  /** A fist around a handle: the thumb's side along the blade, the knuckles as near to the forearm's line as they go. */
  gripping(side, blade, along) {
    return frame(blade.normalize(), along.clone().addScaledVector(DOWN, 0.3)).multiply(FIST[side])
  }

  reaching(side, fingers, palm) {
    return frame(fingers.normalize(), palm).multiply(frame(REST_ARM[side], DOWN).invert())
  }

  /** The pose of an act at a time on its own clock. */
  sample(name, seconds, out = new Pose()) {
    const act = this.act(name), { keys } = act, end = keys.at(-1).t
    const wrap = t => (act.loop ? ((t % end) + end) % end : MathUtils.clamp(t, keys[0].t, end))
    const main = segment(keys, wrap(seconds)), hips = segment(keys, wrap(seconds + LEAD)), late = segment(keys, wrap(seconds - LAG))
    for (let i = 0; i < out.q.length; i++) {
      const s = i === INDEX.WristL || i === INDEX.WristR ? late : i <= INDEX.Chest ? hips : main
      out.q[i].slerpQuaternions(s.from.pose.q[i], s.to.pose.q[i], s.k)
    }
    out.hips.lerpVectors(hips.from.pose.hips, hips.to.pose.hips, hips.k)
    out.grip = MathUtils.lerp(main.from.pose.grip, main.to.pose.grip, main.k)
    this.stand(out, main)
    for (const side of ['L', 'R']) this.carry(out, side, late)
    return out
  }

  /** A weapon sweeps the short way from where it points in one key to where it points in the next. */
  carry(pose, side, s) {
    const from = s.from.held[side], to = s.to.held[side]
    if (!from || !to) return
    const { turn } = this.skeleton.solve(pose), chest = turn[INDEX.Chest]
    sweep(from.blade, to.blade, s.k, blade).applyQuaternion(chest)
    sweep(from.knuckles, to.knuckles, s.k, knuckles).applyQuaternion(chest)
    const wrist = pose.q[INDEX['Wrist' + side]].copy(turn[INDEX['Elbow' + side]]).invert()
    wrist.multiply(frame(blade, knuckles)).multiply(FIST[side])
  }

  stand(pose, s) {
    const { skeleton } = this
    skeleton.solve(pose)
    for (const side of ['L', 'R']) {
      const from = s.from.feet[side], to = s.to.feet[side], thigh = INDEX['Thigh' + side], foot = INDEX['Foot' + side]
      sole.slerpQuaternions(from.turn, to.turn, s.k)
      ankle.lerpVectors(from.at, to.at, s.k)
      // (a foot that changes place is picked up on the way)
      const step = Math.hypot(to.at.x - from.at.x, to.at.z - from.at.z)
      ankle.y += skeleton.rest[foot].y + Math.min(0.1, step * 0.22) * Math.sin(Math.PI * s.k)
      knee.set(0, 0, 1).applyQuaternion(sole)
      knee.y = Math.max(knee.y, -0.2)
      reach(skeleton.at[thigh], ankle, knee.normalize(), skeleton.offset[INDEX['Knee' + side]].length(), skeleton.offset[foot].length(), legs)
      const upper = frame(legs.first, legs.hinge).multiply(restLeg), lower = frame(legs.second, legs.hinge).multiply(restLeg)
      pose.q[thigh].copy(pose.q[0]).invert().multiply(upper)
      pose.q[INDEX['Knee' + side]].copy(upper).invert().multiply(lower)
      pose.q[foot].copy(lower).invert().multiply(sole)
      pose.q[INDEX['Toe' + side]].identity()
    }
  }
}

function segment(keys, t) {
  let i = 0
  while (i < keys.length - 2 && t > keys[i + 1].t) i++
  const from = keys[i], to = keys[Math.min(i + 1, keys.length - 1)], length = to.t - from.t
  return { from, to, k: length > 0 ? to.ease(MathUtils.clamp((t - from.t) / length, 0, 1)) : 1 }
}

const arc = new Quaternion()
function sweep(from, to, k, out) { return out.copy(from).applyQuaternion(arc.identity().slerp(way.setFromUnitVectors(from, to), k)) }

const way = new Quaternion(), blade = new Vector3(), knuckles = new Vector3()
const FIST = { L: frame(new Vector3(0, 0, 1), REST_ARM.L).invert(), R: frame(new Vector3(0, 0, 1), REST_ARM.R).invert() }
const CURL = new Vector3(0, 0, 1), DOWN = new Vector3(0, -1, 0)
const THUMB = { L: new Vector3(0, 1, 0), R: new Vector3(0, 1, 0) }
const sole = new Quaternion(), ankle = new Vector3(), knee = new Vector3()
const legs = { first: new Vector3(), second: new Vector3(), hinge: new Vector3() }

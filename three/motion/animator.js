// Decides what a body shows: standing, running, an act or a reaction, one flowing into the next.
// The game says how fast it moves and what it does. Where it stands stays the game's business.
import { MathUtils, Quaternion, Vector3 } from 'three'
import { ARMS, INDEX, JOINTS, LOWER, Pose } from './skeleton.js'
import { Rig } from './rig.js'
import { Springs } from './springs.js'

// How fast each gait covers the ground at its own tempo, on a body of the common size.
const GAITS = [{ clip: 'Walk_Loop', pace: 1.35 }, { clip: 'Jog_Fwd_Loop', pace: 3.9 }, { clip: 'Sprint_Loop', pace: 6.4 }]
const READY_SECONDS = 4
const FROZEN = 0.03
const X = new Vector3(1, 0, 0), Y = new Vector3(0, 1, 0), Z = new Vector3(0, 0, 1)

export class Animator {
  /**
   * @param {import('three').Object3D} root the model, facing +Z
   * @param {{ library: object, book: object, stance?: string, springs?: boolean, onStep?: (side: 'L' | 'R', speed: number) => void }} options
   */
  constructor(root, { library, book, stance = 'none', springs = true, hairProfile, onStep }) {
    this.library = library
    this.book = book
    this.rig = new Rig(root, library.skeleton())
    this.springs = springs ? new Springs(this.rig, { hairProfile }) : null
    this.onStep = onStep
    this.stance = stance
    this.speed = 0
    this.lean = { ahead: 0, side: 0 }
    this.velocity = 0
    this.turning = 0
    this.phase = Math.random()
    this.clock = Math.random() * 3
    this.alert = 0
    this.playing = null
    this.frozen = 0
    this.flinch = { pitch: 0, roll: 0, yaw: 0, vp: 0, vr: 0, vy: 0 }
    this.gaze = { yaw: 0, pitch: 0, toYaw: 0, toPitch: 0 }
    this.shown = new Pose()
    this.target = new Pose()
    this.spare = new Pose()
    this.before = new Pose()
    this.drift = { q: JOINTS.map(() => new Quaternion()), hips: new Vector3(), grip: 0, t: 9, lower: 0.01, upper: 0.01 }
    this.compose(this.shown)
    this.before.copy(this.shown)
    this.rig.apply(this.shown)
    this.springs?.reset()
  }

  /** Hands whose weapon is put away for what is being done: '', 'L', 'R' or 'LR'. */
  get stowed() { return this.playing?.act?.stow ?? '' }
  get busy() { return Boolean(this.playing) }

  /** Metres per second over the ground, and how fast the body turns in radians per second. */
  move(speed, turning = 0) { this.velocity = speed; this.turning = turning }

  /**
   * Play an act. `hits` and `seconds` are the game's own timing: the act is stretched so that its blows land then.
   * It holds its finish and settles by itself, unless the body moves on.
   */
  play(name, { hits, seconds, fade = 0.05 } = {}) {
    const act = this.book.act(name), length = seconds ?? act.seconds
    const from = [0, ...act.hits, act.seconds], to = [0, ...(hits ?? act.hits.map(h => h * length / act.seconds)), length]
    if (from.length !== to.length) throw new Error(`${name} has ${act.hits.length} blows`)
    this.change({ act, name, t: 0, from, to, length, tail: act.tail ?? 0 }, fade, fade)
    this.alert = READY_SECONDS
  }

  /** Play a clip of the library, such as a fall. `hold` keeps its last frame until something else is asked for. */
  clip(name, { rate = 1, from = 0, fade = 0.12, hold = false } = {}) {
    const clip = this.library.clip(name)
    this.change({ clip: name, name, t: from, rate, length: clip.loop ? Infinity : clip.seconds / rate, tail: hold ? Infinity : 0 }, fade, fade)
  }

  stop(fade = 0.2) { if (this.playing) this.change(null, fade, fade * 1.6) }

  /** Stop time for this body alone, for the moment a blow bites. */
  freeze(seconds) { this.frozen = Math.max(this.frozen, seconds) }

  /** A blow taken, from a direction in the body's own space. It shakes the body without interrupting what it does. */
  hit(x, z, power = 1) {
    const f = this.flinch
    f.vp += -z * 9 * power
    f.vr += x * 9 * power
    f.vy += (x || 0.4) * 5 * power
  }

  /** Where to look, in radians to the left and up from straight ahead. */
  look(yaw, pitch) {
    this.gaze.toYaw = MathUtils.clamp(yaw, -1.1, 1.1)
    this.gaze.toPitch = MathUtils.clamp(pitch, -0.6, 0.6)
  }

  change(next, lower, upper) {
    this.playing = next
    this.changed = { lower, upper }
  }

  update(dt, wind) {
    const real = dt
    if (this.frozen > 0) {
      this.frozen -= dt
      dt *= FROZEN
    }
    this.advance(dt)
    this.stride(dt)
    const { target, shown, drift } = this
    this.compose(target)
    if (this.changed) this.carry(target)
    drift.t += dt
    for (let i = 0; i < JOINTS.length; i++) {
      const k = left(drift.t / (LOWER.has(i) ? drift.lower : drift.upper))
      shown.q[i].copy(target.q[i])
      if (k > 0) shown.q[i].premultiply(part.identity().slerp(drift.q[i], k))
    }
    const k = left(drift.t / drift.lower)
    shown.hips.copy(target.hips).addScaledVector(drift.hips, k)
    shown.grip = MathUtils.clamp(target.grip + drift.grip * left(drift.t / drift.upper), 0, 1)
    this.before.copy(shown)
    this.react(shown, real)
    this.rig.apply(shown)
    this.springs?.update(this.frozen > 0 ? real * 0.25 : real, wind)
  }

  /** What was on show when something new began is kept as a difference and let go of, so that nothing ever snaps. */
  carry(target) {
    const { drift } = this
    for (let i = 0; i < JOINTS.length; i++) {
      drift.q[i].copy(target.q[i]).invert().premultiply(this.before.q[i])
      if (drift.q[i].w < 0) drift.q[i].set(-drift.q[i].x, -drift.q[i].y, -drift.q[i].z, -drift.q[i].w)
    }
    drift.hips.subVectors(this.before.hips, target.hips)
    drift.grip = this.before.grip - target.grip
    Object.assign(drift, { t: 0, lower: Math.max(0.001, this.changed.lower), upper: Math.max(0.001, this.changed.upper) })
    this.changed = null
  }

  advance(dt) {
    const was = this.speed
    this.speed += (this.velocity - this.speed) * (1 - Math.exp(-14 * dt))
    const push = dt > 0 ? MathUtils.clamp((this.speed - was) / dt, -30, 30) : 0, ease = 1 - Math.exp(-9 * dt)
    this.lean.ahead += (push * 0.011 - this.lean.ahead) * ease
    this.lean.side += (MathUtils.clamp(this.turning * this.speed * 0.012, -0.3, 0.3) - this.lean.side) * ease
    this.clock += dt
    this.alert = Math.max(0, this.alert - dt)
    const now = this.playing
    if (!now) return
    now.t += now.clip ? dt * now.rate : dt
    const over = now.clip ? now.t / now.rate - now.length : now.t - now.length
    if (now.act?.loop || over < 0) return
    if (this.velocity > 0.6 && now.tail !== Infinity) this.change(null, 0.14, 0.3)
    else if (over >= now.tail) this.change(null, 0.3, 0.4)
  }

  compose(pose) {
    const now = this.playing
    if (now?.act) this.book.sample(now.name, now.act.loop ? now.t : warp(now), pose)
    else if (now?.clip) this.library.sample(now.clip, now.t, pose)
    else this.travel(pose)
  }

  travel(pose) {
    const { speed, rig, spare } = this, own = speed / rig.size
    const armed = this.stance !== 'none' && this.book.acts.has(this.stance)
    this.library.sample('Idle_Loop', this.clock, pose)
    if (armed) pose.blend(this.book.sample(this.stance, this.clock, spare), ready(this.alert))
    if (speed < 0.05) return
    let i = own < GAITS[1].pace ? 0 : 1
    const a = GAITS[i], b = GAITS[i + 1], k = MathUtils.clamp((own - a.pace) / (b.pace - a.pace), 0, 1)
    const gait = this.library.sample(a.clip, this.phase * this.library.clip(a.clip).seconds, moving)
    if (k > 0) gait.blend(this.library.sample(b.clip, this.phase * this.library.clip(b.clip).seconds, spare), k)
    const run = MathUtils.clamp((own - 1.2) / 3, 0, 1)
    if (armed) gait.blend(this.book.sample(this.stance + '.run', 0, spare), 0.8 * run, ARMS)
    pose.blend(gait, MathUtils.smoothstep(own, 0, 0.9))
  }

  stride(dt) {
    const own = this.speed / this.rig.size
    if (this.playing || own < 0.15) return
    const i = own < GAITS[1].pace ? 0 : 1, a = GAITS[i], b = GAITS[i + 1], k = MathUtils.clamp((own - a.pace) / (b.pace - a.pace), 0, 1)
    const cycle = MathUtils.lerp(this.library.clip(a.clip).seconds, this.library.clip(b.clip).seconds, k), pace = MathUtils.lerp(a.pace, b.pace, k)
    const next = this.phase + dt * MathUtils.clamp(own / pace, 0.6, 1.5) / cycle
    if (this.onStep) for (const [at, side] of [[0.25, 'L'], [0.75, 'R']]) if (this.phase < at && next >= at) this.onStep(side, this.speed)
    this.phase = next % 1
  }

  react(pose, dt) {
    const f = this.flinch, step = Math.min(dt, 1 / 30)
    for (const [at, rate] of [['pitch', 'vp'], ['roll', 'vr'], ['yaw', 'vy']]) {
      f[rate] += (-260 * f[at] - 17 * f[rate]) * step
      f[at] = MathUtils.clamp(f[at] + f[rate] * step, -0.7, 0.7)
    }
    const g = this.gaze, ease = 1 - Math.exp(-8 * dt), calm = this.playing ? 0.35 : 1
    g.yaw += (g.toYaw * calm - g.yaw) * ease
    g.pitch += (g.toPitch * calm - g.pitch) * ease
    tilt(pose.q[INDEX.Spine], this.lean.ahead + f.pitch * 0.5, f.yaw * 0.4, -this.lean.side + f.roll * 0.5)
    tilt(pose.q[INDEX.Chest], this.lean.ahead * 0.6 + f.pitch * 0.5, f.yaw * 0.6, -this.lean.side * 0.6 + f.roll * 0.5)
    tilt(pose.q[INDEX.Neck], -f.pitch * 0.4 - g.pitch * 0.45, g.yaw * 0.45, f.roll * 0.3)
    tilt(pose.q[INDEX.Head], -f.pitch * 0.3 - g.pitch * 0.55, g.yaw * 0.55, f.roll * 0.3)
  }

  /** Which way the face looks, in the space the model stands in. Face shading needs it. */
  face(forward, right) {
    const turn = this.rig.skeleton.turn[INDEX.Head]
    forward.set(0, 0, 1).applyQuaternion(turn)
    right.set(1, 0, 0).applyQuaternion(turn)
  }

  /** After a jump to another place: hair and cloth start from rest. */
  settle() { this.springs?.reset() }
}

const part = new Quaternion(), about = new Quaternion(), moving = new Pose()
const left = k => (k >= 1 ? 0 : 1 - k * k * k * (k * (6 * k - 15) + 10))
const ready = alert => MathUtils.smoothstep(alert, 0, 0.6)
function tilt(q, pitch, yaw, roll) {
  if (pitch) q.premultiply(about.setFromAxisAngle(X, pitch))
  if (yaw) q.premultiply(about.setFromAxisAngle(Y, yaw))
  if (roll) q.premultiply(about.setFromAxisAngle(Z, roll))
}
/** The game's time on the act's own clock. */
function warp({ t, from, to, length, act }) {
  if (t >= length) return act.seconds + t - length
  let i = 0
  while (i < to.length - 2 && t > to[i + 1]) i++
  const wide = to[i + 1] - to[i]
  return wide > 0 ? from[i] + (from[i + 1] - from[i]) * (t - to[i]) / wide : from[i + 1]
}

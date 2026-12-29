// A face that lives: blinks at uneven times, eyes that run ahead of the head, and a look that suits what the body does.
// Gives plain numbers. The engine's own characters take them with `expression()`.
const MOODS = {
  fight: { Brows: 0.35, wide: 0.1 }, strike: { Brows: 0.5, open: 0.35, wide: 0.15 }, hurt: { Brows: -0.3, open: 0.4, blink: 0.75 },
  cast: { Brows: 0.25, open: 0.2 }, down: { blink: 1 }, calm: { Smile: 0.15 },
}
export class Acting {
  constructor(random = Math.random) {
    this.random = random
    this.until = 1 + random() * 3
    this.closing = 9
    this.now = {}
    this.held = 0
    this.mood = 'calm'
  }

  /** Show a mood for a while, then go back to `mood`. */
  flash(mood, seconds) { this.passing = MOODS[mood]; this.held = seconds }

  update(dt, { yaw = 0, pitch = 0 } = {}) {
    this.until -= dt
    this.closing += dt
    if (this.until <= 0) {
      this.closing = 0
      this.until = this.random() < 0.18 ? 0.28 : 2 + this.random() * 3.5
    }
    this.held -= dt
    const goal = this.held > 0 ? this.passing : MOODS[this.mood] ?? {}, k = 1 - Math.exp(-16 * dt), out = {}
    for (const key of ['Smile', 'Brows', 'open', 'wide', 'blink']) out[key] = this.now[key] = (this.now[key] ?? 0) + ((goal[key] ?? 0) - (this.now[key] ?? 0)) * k
    const lid = this.closing < 0.06 ? this.closing / 0.06 : Math.max(0, 1 - (this.closing - 0.08) / 0.1)
    return { ...out, blink: Math.max(out.blink, Math.min(1, lid)), x: Math.max(-1, Math.min(1, yaw * 1.4)), y: Math.max(-1, Math.min(1, pitch * 1.6)) }
  }
}

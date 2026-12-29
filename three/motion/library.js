// The pack of baked clips. The motion itself is CC0 (Quaternius Universal Animation Library 1 and 2).
import { Quaternion } from 'three'
import { JOINTS, Pose, Skeleton } from './skeleton.js'

export function openLibrary(buffer) {
  const view = new DataView(buffer)
  if (buffer.byteLength < 8 || view.getUint32(0, false) !== 0x4153544d) throw new Error('Not a motion pack')
  const size = view.getUint32(4, true)
  if (8 + size > buffer.byteLength) throw new Error('Motion pack is cut short')
  const header = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 8, size)))
  if (header.version !== 1 || header.joints.join() !== JOINTS.join()) throw new Error('Motion pack is for another runtime')
  const body = 8 + size
  const clips = new Map(Object.entries(header.clips).map(([name, clip]) => {
    const start = body + clip.offset, quats = start + clip.frames * 12
    if (quats + clip.frames * JOINTS.length * 8 > buffer.byteLength) throw new Error('Motion pack is cut short')
    return [name, { ...clip, name, hips: new Float32Array(buffer.slice(start, quats)),
      turns: new Int16Array(buffer.slice(quats, quats + clip.frames * JOINTS.length * 8)) }]
  }))
  return new Library(clips, header)
}

const next = new Quaternion()
class Library {
  constructor(clips, header) {
    this.clips = clips
    this.rest = header.rest
    this.parents = header.parents
  }

  skeleton() { return new Skeleton(this.rest, this.parents) }

  clip(name) {
    const clip = this.clips.get(name)
    if (!clip) throw new Error('Unknown clip ' + name)
    return clip
  }

  /** The pose of a clip at a time in seconds. Loops run on; the others stay on their last frame. */
  sample(name, seconds, out = new Pose()) {
    const clip = this.clip(name), last = clip.frames - 1
    let at = seconds / clip.seconds
    at = (clip.loop ? at - Math.floor(at) : Math.min(1, Math.max(0, at))) * last
    const i = Math.min(last - 1, Math.floor(at)), k = at - i, n = JOINTS.length * 4
    for (let j = 0; j < JOINTS.length; j++) {
      const from = i * n + j * 4
      out.q[j].fromArray(clip.turns, from).normalize()
      out.q[j].slerp(next.fromArray(clip.turns, from + n).normalize(), k)
    }
    const h = clip.hips, a = i * 3
    out.hips.set(h[a] + (h[a + 3] - h[a]) * k, h[a + 1] + (h[a + 4] - h[a + 1]) * k, h[a + 2] + (h[a + 5] - h[a + 2]) * k)
    out.grip = 0
    return out
  }
}

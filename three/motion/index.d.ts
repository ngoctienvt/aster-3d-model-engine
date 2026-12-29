import type { Group, Object3D, Vector3 } from 'three'

export interface Act { keys: object[]; hits?: number[]; seconds?: number; tail?: number; loop?: boolean; stow?: string }
export interface Motion { library: object; book: { acts: Map<string, Act> } }
export function createMotion(buffer: ArrayBuffer, acts?: Record<string, Act>): Motion

export interface AnimatorOptions extends Motion {
  stance?: string
  springs?: boolean
  onStep?: (side: 'L' | 'R', speed: number) => void
}
export class Animator {
  constructor(root: Object3D, options: AnimatorOptions)
  readonly rig: { family: string; size: number; sockets: Record<'L' | 'R', Group> }
  readonly stowed: string
  readonly busy: boolean
  readonly playing: { name: string } | null
  stance: string
  alert: number
  move(speed: number, turning?: number): void
  play(name: string, timing?: { hits?: readonly number[]; seconds?: number; fade?: number }): void
  clip(name: string, options?: { rate?: number; from?: number; fade?: number; hold?: boolean }): void
  stop(fade?: number): void
  freeze(seconds: number): void
  hit(x: number, z: number, power?: number): void
  look(yaw: number, pitch: number): void
  settle(): void
  face(forward: Vector3, right: Vector3): void
  update(dt: number, wind?: Vector3): void
}
export class Acting {
  constructor(random?: () => number)
  mood: string
  flash(mood: string, seconds: number): void
  update(dt: number, gaze?: { yaw?: number; pitch?: number }): Record<string, number>
}
/** Which bone plays which joint. Throws when the model is not a humanoid. */
export function findRig(root: Object3D): { family: string; bones: Map<string, Object3D[]>; carrier: Object3D | null }

// Motion for any humanoid model in Three.js. See docs/motion.md.
import { ActBook } from './acts.js'
import { ACTS } from './combat-acts.js'
import { openLibrary } from './library.js'

export { Animator } from './animator.js'
export { Acting } from './acting.js'
export { findRig } from './rig-names.js'
export { ActBook, ACTS, openLibrary }

/** Open a motion pack once and share it between every character. More acts can be added by name. */
export function createMotion(buffer, acts = {}) {
  const library = openLibrary(buffer)
  return { library, book: new ActBook(library, { ...ACTS, ...acts }) }
}

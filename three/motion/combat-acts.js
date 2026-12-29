// The fighting vocabulary. Places are metres on the common body (hips 0.92, shoulders 1.44, arm 0.55), +Z ahead, +X to its left.
// Angles are degrees: [forward, to the left, to the right side]. `hits` are the moments a blow crosses the middle.
import { APART } from './rig.js'

const two = (at, blade) => ({ R: { at, blade }, L: { at: at.map((v, i) => v - blade[i] * APART), blade, elbow: [0.7, -0.6, 0] }, grip: 1 })

const bladesReady = { hips: [0, -0.13, -0.02], turn: [6, -28, 0], spine: [8, 8, 0], head: [2, 0, 0],
  R: { at: [-0.42, 0.98, -0.02], blade: [-0.42, -0.3, 0.86] }, L: { at: [0.2, 1.14, 0.42], blade: [-0.42, 0.42, 0.8] },
  footL: [0.13, 0.24, 8], footR: [-0.2, -0.24, -48] }
const hammerReady = { hips: [0, -0.14, -0.03], turn: [6, -38, 0], spine: [9, 6, 0], head: [2, 4, 0],
  ...two([-0.3, 1.0, 0.16], [-0.3, 0.52, -0.8]), footL: [0.15, 0.27, 6], footR: [-0.24, -0.27, -58] }

export const STANCES = {
  blades: { keys: [{ t: 0, ...bladesReady }, { t: 1.5, hips: [0.012, -0.145, -0.012], spine: [10, 9, 0], R: { at: [-0.43, 0.96, -0.01], blade: [-0.4, -0.34, 0.86] }, L: { at: [0.2, 1.12, 0.43], blade: [-0.42, 0.38, 0.82] } }, { t: 3, ...bladesReady }], loop: true },
  hammer: { keys: [{ t: 0, ...hammerReady }, { t: 1.7, hips: [0.01, -0.157, -0.03], spine: [11, 7, 0], ...two([-0.3, 0.98, 0.17], [-0.3, 0.5, -0.81]) }, { t: 3.4, ...hammerReady }], loop: true },
  // Only the arms of these are used, laid over the run.
  'blades.run': { keys: [{ t: 0, spine: [14, 0, 0], R: { at: [-0.44, 1.02, -0.4], blade: [-0.3, -0.12, -0.95], elbow: [-0.8, 0.1, -0.5] }, L: { at: [0.44, 1.02, -0.4], blade: [0.3, -0.12, -0.95], elbow: [0.8, 0.1, -0.5] } }, { t: 1 }], loop: true },
  'hammer.run': { keys: [{ t: 0, spine: [12, -14, 0], ...two([-0.36, 1.06, 0.1], [-0.38, 0.3, -0.87]) }, { t: 1 }], loop: true },
}

export const BLADES = {
  // Down from the right shoulder, then back across with the left hand.
  'blades.1': { hits: [0.09, 0.21], seconds: 0.36, tail: 0.42, keys: [
    { t: 0, hips: [-0.03, -0.12, -0.05], turn: [2, -42, 0], spine: [-4, -30, 6], head: [0, 0, 0],
      R: { at: [-0.42, 1.66, -0.2], blade: [-0.25, 0.72, -0.65] }, L: { at: [0.12, 1.08, 0.34], blade: [-0.75, 0.1, 0.6] },
      footL: [0.12, 0.2, 8], footR: [-0.2, -0.26, -50] },
    { t: 0.055, ease: 'out', hips: [-0.04, -0.13, -0.08], turn: [0, -50, 0], spine: [-8, -38, 8] },
    { t: 0.12, ease: 'snap', hips: [0.03, -0.24, 0.12], turn: [10, 26, 0], spine: [20, 38, -8],
      R: { at: [0.3, 0.98, 0.36], blade: [0.86, -0.36, 0.1] }, L: { at: [0.42, 1.5, -0.2], blade: [0.35, 0.6, -0.7] },
      footL: [0.14, 0.46, 12], footR: [-0.18, -0.32, -40, 0.05, 25] },
    { t: 0.16, ease: 'hold', spine: [21, 42, -8], hips: [0.03, -0.245, 0.13] },
    { t: 0.24, ease: 'snap', hips: [0, -0.22, 0.2], turn: [8, -30, 0], spine: [16, -36, 8],
      L: { at: [-0.3, 1.0, 0.38], blade: [-0.88, -0.32, 0.16] }, R: { at: [-0.5, 1.12, -0.22], blade: [-0.6, -0.1, -0.8] },
      footL: [0.14, 0.5, 6], footR: [-0.2, -0.24, -46, 0.03, 15] },
    { t: 0.36, ease: 'out', hips: [0, -0.24, 0.21], spine: [18, -42, 9], L: { at: [-0.36, 0.98, 0.32], blade: [-0.9, -0.34, -0.05] } },
    { t: 0.78, ease: 'smooth', ...bladesReady }] },
  // Up from the right hip, then a level backhand that opens the body.
  'blades.2': { hits: [0.09, 0.2], seconds: 0.36, tail: 0.42, keys: [
    { t: 0, hips: [-0.03, -0.24, 0.02], turn: [8, -44, 0], spine: [16, -30, 10], head: [0, 0, 0],
      R: { at: [-0.44, 0.78, -0.16], blade: [-0.45, -0.55, -0.7] }, L: { at: [-0.2, 1.12, 0.36], blade: [-0.8, 0.2, 0.3] },
      footL: [0.14, 0.24, 8], footR: [-0.22, -0.26, -48] },
    { t: 0.05, ease: 'out', hips: [-0.03, -0.27, 0], spine: [20, -40, 12] },
    { t: 0.115, ease: 'snap', hips: [0.03, -0.05, 0.16], turn: [-4, 24, 0], spine: [-14, 30, -8],
      R: { at: [0.16, 1.82, 0.26], blade: [0.5, 0.85, -0.1] }, L: { at: [-0.12, 1.2, 0.42], blade: [-0.85, 0.1, 0.4] },
      footL: [0.13, 0.42, 14], footR: [-0.16, -0.2, -30, 0.08, 38] },
    { t: 0.15, ease: 'hold', hips: [0.03, -0.045, 0.17], spine: [-15, 32, -8] },
    { t: 0.235, ease: 'snap', hips: [0.02, -0.2, 0.2], turn: [6, 52, 0], spine: [8, 34, 0],
      L: { at: [0.66, 1.3, 0.02], blade: [0.8, 0.02, -0.6] }, R: { at: [-0.12, 1.12, 0.4], blade: [0.7, 0.3, 0.6] },
      footL: [0.2, 0.3, 50], footR: [-0.12, 0.42, 6] },
    { t: 0.36, ease: 'out', spine: [9, 42, 0], L: { at: [0.62, 1.28, -0.12], blade: [0.6, 0, -0.8] } },
    { t: 0.78, ease: 'smooth', ...bladesReady }] },
  // A whirl with both blades out, ended by tearing them apart.
  'blades.3': { hits: [0.09, 0.19, 0.34], seconds: 0.56, tail: 0.5, keys: [
    { t: 0, spin: 0, hips: [0, -0.2, 0], turn: [8, -40, 0], spine: [10, -36, 0], head: [4, 0, 0],
      R: { at: [-0.5, 1.2, -0.2], blade: [-0.6, 0.1, -0.8] }, L: { at: [-0.1, 1.16, 0.42], blade: [-0.9, 0, 0.4] },
      footL: [0.12, 0.16, 8], footR: [-0.16, -0.18, -40] },
    { t: 0.045, ease: 'out', spine: [14, -50, 0], hips: [0, -0.24, 0] },
    { t: 0.1, ease: 'in', spin: 95, hips: [0, -0.16, 0.06], turn: [6, 0, 0], spine: [6, 14, 0],
      R: { at: [-0.62, 1.28, 0.2], blade: [-0.9, 0.05, 0.4] }, L: { at: [0.62, 1.28, -0.02], blade: [0.9, -0.05, -0.4] }, footL: [0.08, 0.1, 0, 0.04, 30], footR: [-0.12, -0.08, 0, 0.1, 40] },
    { t: 0.145, ease: 'hold', spin: 200, hips: [0, -0.12, 0.08] },
    { t: 0.195, ease: 'hold', spin: 300, hips: [0, -0.1, 0.1] },
    { t: 0.27, ease: 'out', spin: 360, hips: [0, 0.02, 0.04], turn: [-6, 0, 0], spine: [-14, 0, 0],
      R: { at: [0.16, 1.62, 0.3], blade: [0.62, 0.75, -0.1] }, L: { at: [-0.16, 1.66, 0.26], blade: [-0.62, 0.75, -0.1] },
      footL: [0.13, 0.1, 6, 0.06, 20], footR: [-0.15, -0.2, -20, 0.04, 30] },
    { t: 0.31, ease: 'hold', spine: [-17, 0, 0], hips: [0, 0.03, 0.02] },
    { t: 0.355, ease: 'snap', hips: [0, -0.36, 0.26], turn: [16, 0, 0], spine: [26, 0, 0], head: [-6, 0, 0],
      R: { at: [-0.62, 0.92, 0.1], blade: [-0.75, -0.3, -0.55] }, L: { at: [0.62, 0.92, 0.1], blade: [0.75, -0.3, -0.55] },
      footL: [0.17, 0.56, 8], footR: [-0.2, -0.42, -30, 0.06, 40] },
    { t: 0.62, ease: 'out', hips: [0, -0.385, 0.28], spine: [28, 0, 0], R: { at: [-0.6, 0.94, -0.06], blade: [-0.6, -0.25, -0.75] }, L: { at: [0.6, 0.94, -0.06], blade: [0.6, -0.25, -0.75] } },
    { t: 1.06, ease: 'smooth', ...bladesReady }] },
  // A dash behind both points, cutting out to the sides.
  'blades.special': { hits: [0.14, 0.23, 0.32], seconds: 0.5, tail: 0.5, keys: [
    { t: 0, hips: [0, -0.3, -0.12], turn: [14, -30, 0], spine: [16, -20, 0], head: [-6, 0, 0],
      R: { at: [-0.4, 0.96, -0.32], blade: [-0.1, 0.1, 1] }, L: { at: [0.3, 1.0, -0.1], blade: [-0.1, 0.1, 1] }, footL: [0.13, 0.26, 6], footR: [-0.2, -0.3, -45] },
    { t: 0.08, ease: 'out', hips: [0, -0.36, -0.16], spine: [22, -30, 0] },
    { t: 0.145, ease: 'snap', hips: [0, -0.4, 0.3], turn: [26, 20, 0], spine: [18, 30, 0],
      R: { at: [-0.08, 1.0, 0.76], blade: [0.05, -0.02, 1] }, L: { at: [0.44, 0.9, -0.24], blade: [0, 0.05, 1] }, footL: [0.13, 0.62, 4], footR: [-0.16, -0.56, -20, 0.1, 55] },
    { t: 0.185, ease: 'hold', hips: [0, -0.4, 0.32] },
    { t: 0.205, ease: 'hold', turn: [26, 0, 0], spine: [20, 0, 0], R: { at: [-0.26, 0.92, 0.36], blade: [0.05, 0.02, 1] }, L: { at: [0.26, 0.9, 0.32], blade: [-0.05, 0.02, 1] } },
    { t: 0.24, ease: 'snap', turn: [26, -20, 0], spine: [18, -34, 0],
      L: { at: [0.06, 1.0, 0.78], blade: [-0.05, -0.02, 1] }, R: { at: [-0.44, 0.94, -0.2], blade: [0, 0.05, 1] } },
    { t: 0.275, ease: 'out', spine: [22, 0, 0], turn: [22, 0, 0], R: { at: [0.18, 0.96, 0.5], blade: [0.85, 0.2, 0.3] }, L: { at: [-0.18, 1.02, 0.48], blade: [-0.85, 0.2, 0.3] } },
    { t: 0.3, ease: 'in', spine: [16, 0, 0], R: { at: [-0.32, 0.98, 0.56], blade: [0.1, 0.1, 1] }, L: { at: [0.32, 0.99, 0.56], blade: [-0.1, 0.1, 1] } },
    { t: 0.34, ease: 'snap', hips: [0, -0.34, 0.34], spine: [4, 0, 0], head: [-4, 0, 0], R: { at: [-0.68, 1.08, 0.12], blade: [-0.85, 0.15, -0.4] }, L: { at: [0.68, 1.08, 0.12], blade: [0.85, 0.15, -0.4] } },
    { t: 0.56, ease: 'out', hips: [0, -0.36, 0.34], spine: [2, 0, 0], R: { at: [-0.64, 1.04, -0.04], blade: [-0.65, 0.1, -0.7] }, L: { at: [0.64, 1.04, -0.04], blade: [0.65, 0.1, -0.7] } },
    { t: 1.0, ease: 'smooth', ...bladesReady }] },
  // The answer to a blow that missed: low along the ground with both blades trailing, then ripped up through it.
  'blades.riposte': { hits: [0.2], seconds: 0.55, tail: 0.5, keys: [
    { t: 0, hips: [0, -0.4, -0.04], turn: [26, 0, 0], spine: [26, 0, 0], head: [-30, 0, 0],
      R: { at: [-0.44, 0.9, -0.36], blade: [-0.28, -0.08, -0.95] }, L: { at: [0.44, 0.9, -0.36], blade: [0.28, -0.08, -0.95] }, footL: [0.13, 0.5, 4], footR: [-0.16, -0.6, -20, 0.1, 55] },
    { t: 0.15, ease: 'hold', hips: [0, -0.44, 0.1], spine: [30, 0, 0] },
    { t: 0.2, ease: 'in', hips: [0, -0.34, 0.24], turn: [16, 0, 0], spine: [16, 0, 0], head: [-14, 0, 0],
      R: { at: [-0.12, 0.96, 0.66], blade: [0.4, 0.02, 0.91] }, L: { at: [0.12, 1.02, 0.66], blade: [-0.4, 0.02, 0.91] } },
    { t: 0.25, ease: 'snap', hips: [0, -0.12, 0.32], turn: [-4, 0, 0], spine: [-14, 0, 0], head: [4, 0, 0],
      R: { at: [0.14, 1.62, 0.4], blade: [0.66, 0.74, -0.1] }, L: { at: [-0.14, 1.56, 0.44], blade: [-0.66, 0.74, -0.1] } },
    { t: 0.36, ease: 'hold', spine: [-15, 0, 0] },
    { t: 0.6, ease: 'out', hips: [0, -0.2, 0.3], turn: [4, 0, 0], spine: [4, 0, 0],
      R: { at: [-0.6, 1.12, 0.1], blade: [-0.8, 0.1, 0.5] }, L: { at: [0.6, 1.16, 0.1], blade: [0.8, 0.1, 0.5] } },
    { t: 1.05, ease: 'smooth', ...bladesReady }] },
}

export const HAMMER = {
  // The whole body winds up, the head of the hammer comes last and drags the body after it.
  'hammer.1': { hits: [0.36], seconds: 0.72, tail: 0.5, keys: [
    { t: 0, ...hammerReady },
    { t: 0.2, ease: 'out', hips: [-0.08, -0.2, -0.12], turn: [4, -66, 0], spine: [2, -48, 8], head: [0, 0, 0], ...two([-0.42, 1.12, -0.26], [-0.46, 0.2, -0.86]), footL: [0.13, 0.24, -10, 0.03, 20], footR: [-0.24, -0.3, -70] },
    { t: 0.31, ease: 'hold', hips: [-0.09, -0.23, -0.14], spine: [3, -54, 9] },
    { t: 0.36, ease: 'in', hips: [0.02, -0.26, 0.1], turn: [10, 8, 0], spine: [16, 4, 0], ...two([-0.1, 1.02, 0.5], [-0.08, -0.06, 0.99]), footL: [0.18, 0.52, 14], footR: [-0.2, -0.3, -46] },
    { t: 0.41, ease: 'hold', hips: [0.06, -0.24, 0.14], turn: [8, 42, 0], spine: [12, 40, -6], ...two([0.3, 1.06, 0.34], [0.93, 0.06, 0.1]), footR: [-0.16, -0.3, -30, 0.05, 30] },
    { t: 0.52, ease: 'snap', spine: [8, 58, -8], turn: [6, 54, 0], ...two([0.4, 1.2, 0.08], [0.7, 0.34, -0.63]) },
    { t: 0.74, ease: 'hold', hips: [0.05, -0.22, 0.13] },
    { t: 1.22, ease: 'smooth', ...hammerReady }] },
  'hammer.2': { hits: [0.36], seconds: 0.72, tail: 0.5, keys: [
    { t: 0, hips: [0.04, -0.2, 0.06], turn: [6, 44, 0], spine: [8, 40, -6], head: [0, 0, 0], ...two([0.36, 1.1, 0.14], [0.76, 0.1, -0.64]), footL: [0.17, 0.3, 30], footR: [-0.2, -0.16, -10] },
    { t: 0.22, ease: 'out', hips: [0.07, -0.28, -0.04], turn: [10, 58, 0], spine: [18, 50, -10], ...two([0.36, 0.84, 0.0], [0.6, -0.36, -0.72]), footR: [-0.18, -0.22, 10] },
    { t: 0.31, ease: 'hold', hips: [0.07, -0.31, -0.06], spine: [21, 54, -11] },
    { t: 0.36, ease: 'in', hips: [0, -0.16, 0.12], turn: [0, 0, 0], spine: [2, 0, 0], ...two([-0.04, 1.04, 0.54], [0.05, 0.12, 0.99]), footL: [0.18, 0.2, 10], footR: [-0.18, 0.36, -8] },
    { t: 0.41, ease: 'hold', hips: [-0.03, -0.06, 0.14], turn: [-4, -36, 0], spine: [-10, -34, 8], ...two([-0.36, 1.42, 0.3], [-0.74, 0.64, 0.2]), footL: [0.16, 0.08, 0, 0.06, 35] },
    { t: 0.52, ease: 'snap', turn: [-6, -46, 0], spine: [-14, -44, 10], ...two([-0.38, 1.6, 0.0], [-0.45, 0.7, -0.56]) },
    { t: 0.74, ease: 'hold', hips: [-0.03, -0.08, 0.13] },
    { t: 1.22, ease: 'smooth', ...hammerReady }] },
  // Lifted right over, and brought down with the whole weight behind it.
  'hammer.3': { hits: [0.5], seconds: 0.95, tail: 0.6, keys: [
    { t: 0, hips: [0, -0.16, 0], turn: [0, -30, 0], spine: [0, -20, 0], head: [0, 0, 0], ...two([-0.34, 1.3, 0.1], [-0.3, 0.7, -0.62]), footL: [0.14, 0.2, 6], footR: [-0.2, -0.24, -40] },
    { t: 0.14, ease: 'out', hips: [0, -0.3, -0.06], spine: [16, -14, 0], turn: [8, -20, 0], ...two([-0.24, 1.3, 0.26], [-0.2, 0.8, -0.55]) },
    { t: 0.32, ease: 'out', hips: [0, 0.12, 0.04], turn: [-10, -6, 0], spine: [-24, -4, 0], head: [6, 0, 0], ...two([-0.1, 1.94, -0.02], [0, 0.08, -0.99]), footL: [0.13, 0.24, 6, 0.16, 40], footR: [-0.15, -0.16, -14, 0.12, 50] },
    { t: 0.44, ease: 'hold', hips: [0, 0.16, 0.1], spine: [-28, 0, 0] },
    { t: 0.5, ease: 'in', hips: [0, -0.4, 0.2], turn: [22, 0, 0], spine: [40, 0, 0], head: [-14, 0, 0], ...two([-0.06, 0.72, 0.66], [0, -0.3, 0.95]), footL: [0.18, 0.52, 10], footR: [-0.2, -0.3, -30, 0.05, 35] },
    { t: 0.54, ease: 'snap', hips: [0, -0.44, 0.2], ...two([-0.06, 0.66, 0.66], [0, -0.28, 0.96]) },
    { t: 0.6, ease: 'out', hips: [0, -0.4, 0.19], ...two([-0.06, 0.72, 0.65], [0, -0.24, 0.97]) },
    { t: 0.96, ease: 'smooth', hips: [0, -0.41, 0.19] },
    { t: 1.55, ease: 'smooth', ...hammerReady }] },
  // A turning leap that lands on the hammer.
  'hammer.special': { hits: [0.45], seconds: 0.85, tail: 0.7, keys: [
    { t: 0, spin: 0, hips: [0, -0.3, 0], turn: [8, -50, 0], spine: [14, -40, 0], head: [0, 0, 0], ...two([-0.36, 1.0, -0.12], [-0.5, 0, -0.86]), footL: [0.13, 0.18, 0], footR: [-0.18, -0.2, -50] },
    { t: 0.09, ease: 'out', hips: [0, -0.42, 0], spine: [20, -50, 0] },
    { t: 0.17, ease: 'out', spin: 100, hips: [0, 0.3, 0.1], turn: [0, 0, 0], spine: [0, 0, 0], ...two([-0.16, 1.7, 0.5], [-0.2, 0.3, 0.93]), footL: [0.12, 0.1, 0, 0.44, 50], footR: [-0.12, -0.14, 0, 0.6, 60] },
    { t: 0.24, ease: 'hold', spin: 220, hips: [0, 0.62, 0.14], footL: [0.12, 0.12, 0, 0.78, 55], footR: [-0.12, -0.2, 0, 0.95, 65] },
    { t: 0.31, ease: 'hold', spin: 330, hips: [0, 0.74, 0.16] },
    { t: 0.37, ease: 'out', spin: 360, hips: [0, 0.76, 0.16], turn: [-16, 0, 0], spine: [-26, 0, 0], ...two([-0.08, 2.52, 0.1], [0, 0.1, -0.99]), footL: [0.13, 0.12, 0, 0.92, 60], footR: [-0.13, -0.24, 0, 1.0, 70] },
    { t: 0.45, ease: 'in', hips: [0, -0.46, 0.14], turn: [24, 0, 0], spine: [40, 0, 0], head: [-16, 0, 0], ...two([-0.06, 0.64, 0.62], [0, -0.26, 0.96]), footL: [0.22, 0.42, 14], footR: [-0.24, -0.3, -30, 0.04, 30] },
    { t: 0.52, ease: 'out', hips: [0, -0.5, 0.14] },
    { t: 0.9, ease: 'smooth', hips: [0, -0.46, 0.14] },
    { t: 1.55, ease: 'smooth', ...hammerReady }] },
}

const palmAhead = { fingers: [0, 0.9, 0.25], palm: [0, 0, 1], shape: 'open' }
export const CASTS = {
  // Fire gathers at the hip and is thrown from the palm.
  'cast.throw': { hits: [0.12], seconds: 0.35, tail: 0.45, stow: 'L', keys: [
    { t: 0, hips: [0, -0.16, -0.08], turn: [2, 40, 0], spine: [-2, 24, 0], head: [0, 0, 0], L: { at: [0.44, 1.02, -0.2], fingers: [0, 0.3, 0.9], palm: [-0.4, 0.8, 0], shape: 'claw' }, R: { at: [-0.3, 1.24, 0.34], fingers: [0.2, 0.3, 0.9], shape: 'relax' }, footL: [0.16, -0.2, 40], footR: [-0.16, 0.24, -6] },
    { t: 0.075, ease: 'out', hips: [0, -0.2, -0.12], spine: [-4, 34, 0] },
    { t: 0.125, ease: 'snap', hips: [-0.02, -0.24, 0.18], turn: [10, -26, 0], spine: [12, -34, 0], L: { at: [0.02, 1.38, 0.68], ...palmAhead }, R: { at: [-0.46, 1.02, -0.26], fingers: [-0.3, -0.7, -0.4], shape: 'relax' }, footL: [0.16, 0.5, 8], footR: [-0.2, -0.26, -46, 0.03, 20] },
    { t: 0.17, ease: 'out', L: { at: [0.02, 1.42, 0.6], ...palmAhead }, hips: [-0.02, -0.23, 0.14] },
    { t: 0.4, ease: 'hold', hips: [-0.02, -0.24, 0.15] },
    { t: 0.8, ease: 'smooth', ...bladesReady }] },
  // An arm raised to call the lightning, brought down on the target.
  'cast.call': { hits: [0.15], seconds: 0.35, tail: 0.5, stow: 'L', keys: [
    { t: 0, hips: [0, -0.06, 0], turn: [-2, 24, 0], spine: [-8, 14, 0], head: [-14, 0, 0], L: { at: [0.26, 1.8, 0.1], fingers: [0, 1, 0.05], palm: [0, 0, 1], shape: 'open' }, R: { at: [-0.44, 1.0, -0.1], fingers: [-0.2, -0.9, 0.1] }, footL: [0.12, 0.02, 14], footR: [-0.16, -0.1, -24] },
    { t: 0.09, ease: 'out', hips: [0, 0.02, 0], spine: [-14, 18, 0], L: { at: [0.24, 1.96, 0.04], fingers: [0, 1, 0], palm: [0, 0, 1], shape: 'open' }, footL: [0.12, 0.02, 14, 0.04, 20], footR: [-0.16, -0.1, -24, 0.04, 20] },
    { t: 0.155, ease: 'snap', hips: [0, -0.24, 0.1], turn: [10, -20, 0], spine: [18, -24, 0], head: [2, 0, 0], L: { at: [0.06, 1.14, 0.62], fingers: [0, -0.2, 1], palm: [0, -1, -0.2], shape: 'open' }, R: { at: [-0.5, 1.08, -0.24], fingers: [-0.4, -0.7, -0.4] }, footL: [0.16, 0.4, 8], footR: [-0.2, -0.24, -44] },
    { t: 0.42, ease: 'out', hips: [0, -0.25, 0.1] },
    { t: 0.85, ease: 'smooth', ...bladesReady }] },
  // Arms cross over the heart, then open to shelter everyone near.
  'cast.shelter': { hits: [0.15], seconds: 0.35, tail: 0.65, stow: 'LR', keys: [
    { t: 0, hips: [0, -0.14, 0], turn: [6, 0, 0], spine: [16, 0, 0], head: [16, 0, 0], L: { at: [-0.1, 1.3, 0.26], fingers: [-0.7, 0.7, 0], palm: [0, 0, -1], shape: 'open' }, R: { at: [0.1, 1.27, 0.3], fingers: [0.7, 0.7, 0], palm: [0, 0, -1], shape: 'open' }, footL: [0.12, 0.08, 10], footR: [-0.12, -0.06, -14] },
    { t: 0.1, ease: 'out', hips: [0, -0.19, 0], spine: [22, 0, 0] },
    { t: 0.17, ease: 'snap', hips: [0, 0.05, 0.03], turn: [-4, 0, 0], spine: [-18, 0, 0], head: [-12, 0, 0], L: { at: [0.62, 1.5, 0.16], fingers: [0.8, 0.5, 0.2], palm: [0, 0.4, 0.9], shape: 'open' }, R: { at: [-0.62, 1.5, 0.16], fingers: [-0.8, 0.5, 0.2], palm: [0, 0.4, 0.9], shape: 'open' }, footL: [0.13, 0.12, 12, 0.07, 32], footR: [-0.13, -0.08, -14, 0.07, 32] },
    { t: 0.5, ease: 'out', hips: [0, 0.03, 0.03], spine: [-20, 0, 0] },
    { t: 1.0, ease: 'smooth', ...bladesReady }] },
  // Power drawn in, and let out through the whole body.
  'cast.surge': { hits: [0.18], seconds: 0.4, tail: 0.75, stow: 'LR', keys: [
    { t: 0, hips: [0, -0.24, 0], turn: [10, 0, 0], spine: [24, 0, 0], head: [22, 0, 0], L: { at: [0.2, 1.08, 0.32], fingers: [-0.6, 0.5, 0.4], shape: 'fist' }, R: { at: [-0.2, 1.08, 0.32], fingers: [0.6, 0.5, 0.4], shape: 'fist' }, footL: [0.22, 0.05, 20], footR: [-0.22, -0.05, -20] },
    { t: 0.13, ease: 'out', hips: [0, -0.32, 0], spine: [30, 0, 0], L: { at: [0.18, 0.88, 0.36], fingers: [-0.6, 0.5, 0.4], shape: 'fist' }, R: { at: [-0.18, 0.88, 0.36], fingers: [0.6, 0.5, 0.4], shape: 'fist' } },
    { t: 0.2, ease: 'snap', hips: [0, -0.16, 0.04], turn: [-6, 0, 0], spine: [-24, 0, 0], head: [-24, 0, 0], L: { at: [0.52, 1.0, -0.14], fingers: [0.5, -0.8, 0], palm: [0, 0, 1], shape: 'claw' }, R: { at: [-0.52, 1.0, -0.14], fingers: [-0.5, -0.8, 0], palm: [0, 0, 1], shape: 'claw' }, footL: [0.26, 0.08, 24], footR: [-0.26, -0.08, -24] },
    { t: 0.62, ease: 'out', hips: [0, -0.15, 0.04], spine: [-26, 0, 0] },
    { t: 1.15, ease: 'smooth', ...bladesReady }] },
  // Held aloft while a great spell gathers, and the arm that brings it down.
  'cast.gather': { loop: true, stow: 'LR', keys: [
    { t: 0, hips: [0, 0.2, 0], turn: [-4, 14, 0], spine: [-12, 6, 0], head: [-18, 0, 0], R: { at: [-0.22, 1.98, 0.12], fingers: [0.05, 1, 0.1], palm: [0, 0.2, 1], shape: 'open' }, L: { at: [0.48, 1.26, 0.18], fingers: [0.6, -0.4, 0.4], palm: [0, -1, 0.2], shape: 'open' }, footL: [0.08, 0.04, 10, 0.26, 55], footR: [-0.09, -0.14, -14, 0.4, 70] },
    { t: 1.3, ease: 'smooth', hips: [0, 0.27, 0], spine: [-15, 8, 2], R: { at: [-0.2, 2.0, 0.08], fingers: [0.05, 1, 0], palm: [0, 0.2, 1], shape: 'open' }, L: { at: [0.5, 1.32, 0.14], fingers: [0.7, -0.3, 0.4], palm: [0, -1, 0.2], shape: 'open' }, footL: [0.08, 0.02, 10, 0.34, 58], footR: [-0.09, -0.18, -14, 0.48, 72] },
    { t: 2.6, ease: 'smooth', hips: [0, 0.2, 0], spine: [-12, 6, 0], R: { at: [-0.22, 1.98, 0.12], fingers: [0.05, 1, 0.1], palm: [0, 0.2, 1], shape: 'open' }, L: { at: [0.48, 1.26, 0.18], fingers: [0.6, -0.4, 0.4], palm: [0, -1, 0.2], shape: 'open' }, footL: [0.08, 0.04, 10, 0.26, 55], footR: [-0.09, -0.14, -14, 0.4, 70] }] },
  'cast.release': { hits: [0.1], seconds: 0.5, tail: 0.7, stow: 'LR', keys: [
    { t: 0, hips: [0, 0.3, -0.04], turn: [-8, -10, 0], spine: [-24, -14, 0], head: [-10, 0, 0], R: { at: [-0.26, 1.98, -0.1], fingers: [0, 0.8, -0.6], palm: [0, 0.6, 0.8], shape: 'open' }, L: { at: [0.34, 1.4, 0.44], fingers: [0.1, 0.2, 1], palm: [0, -1, 0], shape: 'open' }, footL: [0.1, 0.05, 6, 0.36, 50], footR: [-0.1, -0.2, -14, 0.5, 70] },
    { t: 0.12, ease: 'snap', hips: [0, -0.3, 0.16], turn: [16, 20, 0], spine: [28, 26, 0], head: [-6, 0, 0], R: { at: [-0.02, 1.02, 0.66], fingers: [0, -0.3, 1], palm: [0, -1, -0.3], shape: 'open' }, L: { at: [0.52, 1.16, -0.24], fingers: [0.5, -0.6, -0.5], shape: 'relax' }, footL: [0.18, 0.4, 10], footR: [-0.2, -0.32, -36, 0.04, 30] },
    { t: 0.6, ease: 'out', hips: [0, -0.31, 0.16] },
    { t: 1.2, ease: 'smooth', ...bladesReady }] },
}

export const MOVES = {
  // Low and stretched out, with the arms left behind.
  dash: { seconds: 0.32, tail: 0.18, keys: [
    { t: 0, hips: [0, -0.2, 0.05], turn: [22, 0, 0], spine: [16, 0, 0], head: [-14, 0, 0], R: { at: [-0.44, 1.0, -0.3], blade: [-0.3, 0, -0.95] }, L: { at: [0.44, 1.0, -0.3], blade: [0.3, 0, -0.95] }, footL: [0.09, 0.36, 0, 0.06, -10], footR: [-0.1, -0.44, 0, 0.12, 55] },
    { t: 0.07, ease: 'snap', hips: [0, -0.36, 0.16], turn: [38, 0, 0], spine: [20, 0, 0], head: [-34, 0, 0], R: { at: [-0.4, 0.98, -0.42], blade: [-0.2, 0.15, -0.97] }, L: { at: [0.4, 0.98, -0.42], blade: [0.2, 0.15, -0.97] }, footL: [0.09, 0.42, 0, 0.05, -14], footR: [-0.1, -0.68, 0, 0.16, 70] },
    { t: 0.24, ease: 'hold', hips: [0, -0.34, 0.18] },
    { t: 0.34, ease: 'smooth', hips: [0, -0.26, 0.02], turn: [6, -20, 0], spine: [10, 0, 0], head: [-4, 0, 0], footL: [0.13, 0.4, 4], footR: [-0.16, -0.26, -36] },
    { t: 0.5, ease: 'smooth', hips: [0, -0.18, 0] }] },
  'dash.back': { seconds: 0.32, tail: 0.18, keys: [
    { t: 0, hips: [0, -0.24, -0.04], turn: [-6, 0, 0], spine: [18, 0, 0], head: [0, 0, 0], R: { at: [-0.4, 1.16, 0.32], blade: [-0.2, 0.2, 0.95] }, L: { at: [0.4, 1.16, 0.32], blade: [0.2, 0.2, 0.95] }, footL: [0.12, 0.2, 6], footR: [-0.14, 0, -16] },
    { t: 0.08, ease: 'snap', hips: [0, 0.02, -0.06], turn: [-14, 0, 0], spine: [26, 0, 0], head: [6, 0, 0], R: { at: [-0.5, 1.34, 0.26], blade: [-0.5, 0.3, 0.8] }, L: { at: [0.5, 1.34, 0.26], blade: [0.5, 0.3, 0.8] }, footL: [0.1, 0.4, 0, 0.26, 30], footR: [-0.12, 0.16, 0, 0.2, 40] },
    { t: 0.22, ease: 'hold', hips: [0, -0.02, -0.08], footL: [0.12, 0.34, 0, 0.12, 20], footR: [-0.14, -0.08, -10, 0.06, 30] },
    { t: 0.32, ease: 'in', hips: [0, -0.3, -0.08], turn: [10, -10, 0], spine: [18, 0, 0], head: [-6, 0, 0], R: { at: [-0.46, 0.86, 0.1], blade: [-0.5, -0.15, 0.85] }, L: { at: [0.34, 0.96, 0.32], blade: [0.1, 0.25, 0.96] }, footL: [0.17, 0.26, 10], footR: [-0.2, -0.32, -40] },
    { t: 0.5, ease: 'smooth', hips: [0, -0.24, -0.04] }] },
  // For choosing a character: weight on one hip, a hand near the face.
  show: { loop: true, stow: 'LR', keys: [
    { t: 0, hips: [-0.045, -0.015, 0], turn: [-2, 12, 5], spine: [-4, -10, -8], head: [2, 8, 5], L: { at: [0.27, 1.0, 0.06], fingers: [-0.7, -0.4, 0.4], palm: [-0.7, 0, -0.6], elbow: [1, 0, -0.4], shape: 'relax' }, R: { at: [-0.3, 0.9, 0.03], fingers: [-0.1, -0.95, 0.15], palm: [1, 0, 0], shape: 'relax' }, footL: [0.12, 0.1, 20], footR: [-0.06, 0, -8] },
    { t: 2.2, ease: 'smooth', hips: [-0.05, -0.024, 0], spine: [-6, -9, -9], head: [0, 10, 7] },
    { t: 4.4, ease: 'smooth', hips: [-0.045, -0.015, 0], spine: [-4, -10, -8], head: [2, 8, 5] }] },
}

export const ACTS = { ...STANCES, ...BLADES, ...HAMMER, ...CASTS, ...MOVES }

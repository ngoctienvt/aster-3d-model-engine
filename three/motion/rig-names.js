// Which bone plays which joint, for every naming the engine meets. The first table that has every needed joint wins.
import { JOINTS } from './skeleton.js'

const FINGERS = ['Thumb', 'Index', 'Middle', 'Ring', 'Little']
const NEEDED = JOINTS.filter(name => !/^(Toe|Neck|Clavicle|Thumb|Index|Middle|Ring|Little)/.test(name))

function table(name) {
  const map = {}
  for (const joint of JOINTS) map[joint] = name(joint, joint.replace(/\d?[LR]$/, ''), joint.at(-1), Number(joint.at(-2)))
  return map
}

const trunk = names => joint => names[['Hips', 'Spine', 'Chest', 'Neck', 'Head'].indexOf(joint)]
const isTrunk = joint => /^(Hips|Spine|Chest|Neck|Head)$/.test(joint)

const biped = trunk(['Pelvis', 'Spine', 'Spine1', 'Neck', 'Head'])
const mannequin = trunk(['pelvis', 'spine_01', 'spine_03', 'neck_01', 'Head'])
const mixamo = trunk(['Hips', 'Spine', 'Spine2', 'Neck', 'Head'])
const mmd = trunk(['下半身', '上半身', '上半身2', '首', '頭'])
const MMD_LIMBS = { Clavicle: ['肩'], Arm: ['腕'], Elbow: ['ひじ'], Wrist: ['手首'], Thigh: ['足', '足D'], Knee: ['ひざ', 'ひざD'], Foot: ['足首', '足首D'], Toe: ['つま先EX', '足先EX'] }
const MMD_FINGERS = { Thumb: '親指', Index: '人指', Middle: '中指', Ring: '薬指', Little: '小指' }
const WIDE = ['０', '１', '２', '３']
const MIXAMO_LIMBS = { Clavicle: 'Shoulder', Arm: 'Arm', Elbow: 'ForeArm', Wrist: 'Hand', Thigh: 'UpLeg', Knee: 'Leg', Foot: 'Foot', Toe: 'ToeBase' }
const HUMAN_LIMBS = { Clavicle: 'Shoulder', Arm: 'UpperArm', Elbow: 'LowerArm', Wrist: 'Hand', Thigh: 'UpperLeg', Knee: 'LowerLeg', Foot: 'Foot', Toe: 'Toes' }
const UAL_LIMBS = { Clavicle: 'clavicle', Arm: 'upperarm', Elbow: 'lowerarm', Wrist: 'hand', Thigh: 'thigh', Knee: 'calf', Foot: 'foot', Toe: 'ball' }
const BIPED_LIMBS = { Clavicle: 'Clavicle', Arm: 'UpperArm', Elbow: 'Forearm', Wrist: 'Hand', Thigh: 'Thigh', Knee: 'Calf', Foot: 'Foot', Toe: 'Toe0' }
const long = s => (s === 'L' ? 'Left' : 'Right')

export const RIGS = {
  aster: table(joint => [joint]),
  biped: table((joint, part, s, k) => [isTrunk(joint) ? 'Bip001' + biped(joint)
    : 'Bip001' + s + (FINGERS.includes(part) ? 'Finger' + FINGERS.indexOf(part) + (k > 1 ? k - 1 : '') : BIPED_LIMBS[part])]),
  mannequin: table((joint, part, s, k) => [isTrunk(joint) ? mannequin(joint)
    : FINGERS.includes(part) ? `${part === 'Little' ? 'pinky' : part.toLowerCase()}_0${k}_${s.toLowerCase()}` : UAL_LIMBS[part] + '_' + s.toLowerCase()]),
  mixamo: table((joint, part, s, k) => [isTrunk(joint) ? mixamo(joint)
    : FINGERS.includes(part) ? `${long(s)}Hand${part === 'Little' ? 'Pinky' : part}${k}` : long(s) + MIXAMO_LIMBS[part]]),
  humanoid: table((joint, part, s, k) => [isTrunk(joint) ? joint
    : FINGERS.includes(part) ? long(s) + part + (part === 'Thumb' ? ['Metacarpal', 'Proximal', 'Distal'] : ['Proximal', 'Intermediate', 'Distal'])[k - 1] : long(s) + HUMAN_LIMBS[part]]),
  mmd: table((joint, part, s, k) => (isTrunk(joint) ? [mmd(joint)]
    : FINGERS.includes(part) ? [MMD_FINGERS[part] + WIDE[part === 'Thumb' ? k - 1 : k] + s] : MMD_LIMBS[part].map(name => name + s))),
}
/** Bones that carry the whole body where the hip joint does not. */
export const CARRIERS = { mmd: 'センター' }

const plain = name => name.replace(/^mixamorig\d*[:_]?/i, '').replace(/^Bip001[ _]?([LR]?)[ _]?/, 'Bip001$1')

/** @returns {{ family: string, bones: Map<string, import('three').Object3D[]>, carrier: import('three').Object3D | null }} */
export function findRig(root) {
  const named = new Map()
  root.traverse(node => { if (node.name && !node.isMesh && !named.has(plain(node.name))) named.set(plain(node.name), node) })
  let missing = []
  for (const [family, joints] of Object.entries(RIGS)) {
    const absent = NEEDED.filter(joint => !joints[joint].some(name => named.has(name)))
    if (!absent.length) {
      const bones = new Map(JOINTS.map(joint => [joint, joints[joint].flatMap(name => named.get(name) ?? [])]))
      return { family, bones, carrier: named.get(CARRIERS[family]) ?? null }
    }
    if (!missing.length || absent.length < missing.length) missing = absent
  }
  throw new Error('No humanoid rig. Closest match lacks ' + missing.join(', '))
}

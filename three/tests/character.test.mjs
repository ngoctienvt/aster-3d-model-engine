import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'
import { test } from 'node:test'
import { checkContainer } from '../container.js'
import { loadCharacter } from '../character.js'
import validator from 'gltf-validator'

const python = process.platform === 'win32' ? 'py' : 'python3'
const forge = fileURLToPath(new URL('../../forge/', import.meta.url))
const original = execFileSync(python, ['-B','-c',`
import sys
from anime_input import describe
from three_glb import serialize
sys.stdout.buffer.write(serialize(describe('anime, red hair, green eyes, high bun, staff')))
`], { cwd:forge, maxBuffer:96 * 1024 * 1024 })
const bytes = original.buffer.slice(original.byteOffset, original.byteOffset + original.length)
const doc = checkContainer(bytes)

function edited(change) {
  const copy = structuredClone(doc)
  change(copy)
  const json = Buffer.from(JSON.stringify(copy))
  const length = Math.ceil(json.length/4)*4
  const payload = original.subarray(20 + original.readUInt32LE(12))
  const result = Buffer.alloc(20 + length + payload.length, 32)
  original.copy(result,0,0,20)
  result.writeUInt32LE(result.length,8)
  result.writeUInt32LE(length,12)
  json.copy(result,20)
  payload.copy(result,20+length)
  return result.buffer
}

test('a generated binary is valid glTF with one rig, face morphs and a free left hand', async () => {
  const result = await validator.validateBytes(new Uint8Array(bytes))
  assert.equal(result.issues.numErrors,0)
  assert.equal(result.issues.numWarnings,0)
  assert.equal(doc.skins.length,1)
  assert.equal(doc.skins[0].joints.length,80)
  assert.deepEqual(doc.animations.map(a => a.name).sort(),['Idle','Salute','Walk'])
  assert.equal(doc.meshes.find(m => m.name==='anime').extras.targetNames.length,9)
  const slots = doc.scenes[0].extras.aster.slots
  assert.equal(slots.hair,'anime-swept')
  assert.equal(slots.weapon,'staff')
  const keys = doc.animations.flatMap(a => a.channels.map(c => doc.nodes[c.target.node].name))
  assert.ok(keys.includes('Index1L'))
  assert.ok(!keys.includes('Index1R'))
})

test('reject malformed lengths, chunk tags and nonbinary inputs', async () => {
  for (const offset of [0,4,8,12,16,20 + original.readUInt32LE(12)]) {
    const bad = bytes.slice()
    new DataView(bad).setUint32(offset,0,true)
    await assert.rejects(loadCharacter(bad),/Invalid Aster GLB/)
  }
  for (const input of [null,'file.glb',new ArrayBuffer(16),new Uint8Array(42)]) {
    await assert.rejects(loadCharacter(input),/size/)
  }
})

test('untrusted resources never reach the loader', async () => {
  const cases = [
    scene => { scene.buffers[0].uri='external.bin' },
    scene => { scene.images[0].uri='https://example.invalid/external.png' },
    scene => { scene.nodes[0].extensions={extra:{}} },
    scene => { scene.accessors[0].count=2**29 },
    scene => { scene.bufferViews[7].byteLength=2**31 },
    scene => { scene.images[1].bufferView=1 },
    scene => { scene.scenes[0].extras.aster.maps.face_sdf=1 },
    scene => { scene.scenes[0].extras.aster.art.gloss=42 },
    scene => { scene.scenes[0].extras.aster.dyes.hair='invalid' },
    scene => { scene.scenes[0].extras.aster.version=2 }
  ]
  for (const change of cases) await assert.rejects(loadCharacter(edited(change)),/Invalid Aster GLB/)
})

test('skeleton and equipped slots have a consistent shape', () => {
  for (const change of [
    scene => { scene.nodes[2].children=[0] },
    scene => { scene.nodes[1].name=scene.nodes[2].name },
    scene => { scene.nodes[5].name='Unknown' },
    scene => { scene.skins[0].joints.pop() },
    scene => { scene.nodes[80].extras.slot='missing' }
  ]) assert.throws(() => checkContainer(edited(change)),/Invalid Aster GLB/)
})

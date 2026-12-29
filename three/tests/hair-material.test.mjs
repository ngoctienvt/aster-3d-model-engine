import test from 'node:test'
import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { resolve } from 'node:path'
import { checkContainer } from '../container.js'
import { loadCharacter } from '../character.js'

const ROOT = resolve(import.meta.dirname, '..', '..')

// Minimal browser bitmap shim so GLTFLoader texture decoding runs cleanly under Node's test runner.
function withBitmapShim(fn) {
  const prevSelf = globalThis.self
  const prevCreate = globalThis.createImageBitmap
  globalThis.self = globalThis
  globalThis.createImageBitmap = async () => ({ width: 1, height: 1, close() {} })
  return Promise.resolve().then(fn).finally(() => {
    if (prevSelf === undefined) delete globalThis.self
    else globalThis.self = prevSelf
    if (prevCreate === undefined) delete globalThis.createImageBitmap
    else globalThis.createImageBitmap = prevCreate
  })
}

function patchGlbJson(buf, mutator) {
  const view = new DataView(buf)
  const jsonLen = view.getUint32(12, true)
  const doc = JSON.parse(new TextDecoder('utf-8').decode(new Uint8Array(buf, 20, jsonLen)))
  mutator(doc)
  const raw = Buffer.from(JSON.stringify(doc))
  const paddedLen = Math.ceil(raw.length / 4) * 4
  const binChunk = Buffer.from(buf, 20 + jsonLen)
  const out = Buffer.alloc(20 + paddedLen + binChunk.length, 32)
  Buffer.from(buf, 0, 20).copy(out, 0)
  out.writeUInt32LE(out.length, 8)
  out.writeUInt32LE(paddedLen, 12)
  raw.copy(out, 20)
  binChunk.copy(out, 20 + paddedLen)
  return out.buffer.slice(out.byteOffset, out.byteOffset + out.byteLength)
}

test('legacy R3 GLB loads cleanly with hairMatVersion=0 and two characters keep isolated uniforms', async () => {
  await withBitmapShim(async () => {
    const bytes = await readFile(resolve(ROOT, 'results/van-tuoc-r3/v1/character.glb'))
    const bufA = bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength)
    const bufB = bufA.slice(0)
    const a = await loadCharacter(bufA)
    const b = await loadCharacter(bufB)
    try {
      const hairA = a.meshes.find(m => m.material.name === 'anime-hair')
      const hairB = b.meshes.find(m => m.material.name === 'anime-hair')
      assert.ok(hairA && hairB, 'Both characters should expose anime-hair mesh')
      assert.equal(hairA.material.uniforms.hairMatVersion.value, 0)
      assert.equal(hairB.material.uniforms.hairMatVersion.value, 0)
      // Mutating hairMaterial on A must not leak into B
      a.setHairMaterial({ version: 1, specularStrength: 0.91, transmission: 0.25, colorMode: 'gradient', tipColor: '#237e89' })
      assert.equal(hairA.material.uniforms.hairMatVersion.value, 1)
      assert.equal(hairA.material.uniforms.hmSpecStrength.value, 0.91)
      assert.equal(hairB.material.uniforms.hairMatVersion.value, 0)
      assert.notEqual(hairB.material.uniforms.hmSpecStrength.value, 0.91)
    } finally {
      a.dispose()
      b.dispose()
    }
  })
})

test('hairMaterial version fallback and container validation', async () => {
  await withBitmapShim(async () => {
    const bytes = await readFile(resolve(ROOT, 'results/van-tuoc-r3/v1/character.glb'))
    const base = bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength)
    // Bad v1 field must be rejected by container validator
    const bad = patchGlbJson(base, doc => {
      doc.scenes[0].extras.aster.hairMaterial = {
        version: 1, preset: 'anime-silk', colorMode: 'invalid',
        rootColor: '#171827', baseColor: '#292c43', tipColor: '#237e89',
        tipStart: 0.68, strandDetail: 0.65, specularStrength: 0.55,
        specularWidth: 0.32, rimStrength: 0.35, occlusion: 0.6, transmission: 0.12
      }
    })
    assert.throws(() => checkContainer(bad), /Invalid Aster GLB/)
    // Unsupported future version warns and safely falls back to legacy branch (0)
    const future = patchGlbJson(base, doc => {
      doc.scenes[0].extras.aster.hairMaterial = { version: 99, preset: 'future-hair' }
    })
    const warns = []
    const origWarn = console.warn
    console.warn = (...args) => warns.push(args.join(' '))
    let hero
    try {
      hero = await loadCharacter(future)
      const hair = hero.meshes.find(m => m.material.name === 'anime-hair')
      assert.equal(hair.material.uniforms.hairMatVersion.value, 0)
      assert.ok(warns.some(w => w.includes('Unsupported hairMaterial version')))
    } finally {
      console.warn = origWarn
      hero?.dispose()
    }
  })
})

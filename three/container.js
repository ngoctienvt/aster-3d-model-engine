// The studio file picker accepts Aster's embedded format. Inspect all dependencies
// before allowing GLTFLoader to parse a local document or create image bitmaps.
const index = n => Number.isSafeInteger(n) && n >= 0
const record = v => v && typeof v === 'object' && !Array.isArray(v)
function requireField(ok, field) {
  if (!ok) throw new Error('Invalid Aster GLB: ' + field)
}

export function checkContainer(buffer) {
  requireField(buffer instanceof ArrayBuffer && buffer.byteLength >= 32 &&
    buffer.byteLength <= 96 * 1024 * 1024, 'size')
  const data = new DataView(buffer)
  const end = data.getUint32(12, true) + 20
  requireField(data.getUint32(0, true) === 0x46546c67 && data.getUint32(4, true) === 2 &&
    data.getUint32(8, true) === data.byteLength && data.getUint32(16, true) === 0x4e4f534a &&
    end + 8 <= data.byteLength && end < 2e6 && end % 4 === 0, 'header')
  const size = data.byteLength - end - 8
  requireField(data.getUint32(end, true) === size && data.getUint32(end + 4, true) === 0x004e4942, 'binary chunk')
  const doc = JSON.parse(new TextDecoder('utf-8', {fatal:true}).decode(new Uint8Array(buffer, 20, end - 20)),
    (key, value) => {
      requireField(!['uri','extensions','__proto__','constructor','prototype'].includes(key), 'external or unsupported data')
      return value
    })
  const info = doc?.scenes?.[0]?.extras?.aster
  requireField(doc?.asset?.version === '2.0' && doc.scene === 0 && doc.scenes?.length === 1 &&
    info?.version === 1 && doc.buffers?.length === 1 && !doc.extensionsUsed?.length &&
    !doc.extensionsRequired?.length && index(doc.buffers[0].byteLength) &&
    size >= doc.buffers[0].byteLength && size - doc.buffers[0].byteLength < 4, 'schema')
  requireField([info.maps,info.art,info.dyes,info.profile,info.slots].every(record) &&
    info.slots.head === 'anime' && info.slots.body === 'body' && Number.isFinite(info.centimetres) &&
    info.centimetres >= 60 && info.centimetres <= 225 && Object.values(info.profile).every(Number.isFinite) &&
    Object.values(info.dyes).every(v => typeof v === 'string' && /^#?[a-f\d]{6}$/i.test(v)) &&
    Object.entries(info.art).every(([k,v]) => k === 'tips' ? typeof v === 'string' && /^[a-f\d]{6}$/i.test(v)
      : Number.isFinite(v) && v >= 0 && v <= 1), 'material or profile')
  if (info.hairMaterial != null) {
    const hm = info.hairMaterial
    requireField(record(hm) && Number.isSafeInteger(hm.version) && hm.version >= 1, 'hairMaterial version')
    if (hm.version === 1) {
      const hex = v => typeof v === 'string' && /^#[a-f\d]{6}$/i.test(v)
      const unitVal = v => typeof v === 'number' && Number.isFinite(v) && v >= 0 && v <= 1
      requireField(typeof hm.preset === 'string' && ['source', 'dye', 'gradient'].includes(hm.colorMode) &&
        hex(hm.rootColor) && hex(hm.baseColor) && hex(hm.tipColor) &&
        ['tipStart','strandDetail','specularStrength','specularWidth','rimStrength','occlusion','transmission']
          .every(k => unitVal(hm[k])), 'hairMaterial')
    }
  }
  if (info.hairPhysics != null) {
    requireField(typeof info.hairPhysics === 'string' &&
      ['short-hair', 'medium-hair', 'long-hair', 'none'].includes(info.hairPhysics), 'hairPhysics')
  }
  requireField(Array.isArray(doc.bufferViews) && doc.bufferViews.length <= 4096 &&
    Array.isArray(doc.accessors) && doc.accessors.length <= 4096, 'buffers')
  for (const view of doc.bufferViews) {
    requireField(view.buffer === 0 && index(view.byteOffset) && index(view.byteLength) &&
      view.byteOffset + view.byteLength <= doc.buffers[0].byteLength && !view.byteStride, 'buffer range')
  }
  for (const accessor of doc.accessors) {
    const stride = {5121:1,5123:2,5125:4,5126:4}[accessor.componentType] *
      {SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16}[accessor.type]
    requireField(!accessor.sparse && !accessor.byteOffset && index(accessor.count) && index(accessor.bufferView) &&
      stride * accessor.count === doc.bufferViews[accessor.bufferView]?.byteLength, 'accessor')
  }
  const maps = {face_sdf:[512,512],ramp:[512,16],brocade:[768,768],shadow:[768,768],hair_strand:[512,512]}
  const required = ['face_sdf','ramp','brocade']
  if (info.slots.hair?.startsWith('anime-')) required.push('shadow')
  if (info.slots.hair === 'anime-hairdeck' && info.maps.hair_strand !== undefined) required.push('hair_strand')
  requireField(Array.isArray(doc.images) && doc.images.length === required.length &&
    doc.textures?.length === required.length && Object.keys(info.maps).length === required.length, 'maps')
  for (const name of required) {
    const id = info.maps[name]
    const image = doc.images[id]
    const view = doc.bufferViews[image?.bufferView]
    requireField(index(id) && image?.mimeType === 'image/png' && image.name === name &&
      doc.textures[id]?.source === id && view?.byteLength >= 24, 'image')
    const pos = end + 8 + view.byteOffset
    requireField(data.getUint32(pos) === 0x89504e47 && data.getUint32(pos + 12) === 0x49484452 &&
      data.getUint32(pos + 16) === maps[name][0] && data.getUint32(pos + 20) === maps[name][1], 'PNG bounds')
  }
  requireField(doc.skins?.length === 1 && doc.skins[0].joints?.length === 80 &&
    doc.skins[0].joints.every((id,i) => id === i) && Array.isArray(doc.nodes) &&
    doc.nodes.length <= 128 && doc.nodes.length === 80 + doc.meshes?.length, 'rig')
  const visited = new Set()
  function visit(id) {
    requireField(index(id) && doc.nodes[id] && !visited.has(id), 'scene graph')
    visited.add(id)
    const node = doc.nodes[id]
    requireField(typeof node.name === 'string' && /^[A-Za-z][\w-]{0,63}$/.test(node.name), 'node name')
    for (const child of node.children ?? []) visit(child)
  }
  for (const root of doc.scenes[0].nodes) visit(root)
  const bones = new Set(doc.nodes.slice(0,80).map(n => n.name))
  requireField(visited.size === doc.nodes.length && bones.size === 80 &&
    ['Head','Root','Hips','WristL','WristR'].every(name => bones.has(name)), 'bones')
  for (const node of doc.nodes.slice(80)) {
    const slot = node.extras?.slot
    requireField(node.skin === 0 && index(node.mesh) && typeof slot === 'string' && info.slots[slot] &&
      doc.meshes[node.mesh]?.name === info.slots[slot], 'part')
  }
  return doc
}

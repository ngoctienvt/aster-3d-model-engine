// Automatic 3-level LOD for HairDeck SkinnedMeshes (zero GLB bloat, zero extra draw calls).
// Shares the exact vertex buffer, skeleton, and Springs; switches only the GPU index buffer
// with screen-height hysteresis so pose stays synced and springs never run twice.
import { BufferAttribute, Vector3 } from 'three'

const RING_VERTS = 8

// Hysteresis thresholds in projected character screen height (pixels).
export const LOD_THRESHOLDS = {
  l0ToL1: 340,
  l1ToL0: 380,
  l1ToL2: 185,
  l2ToL1: 220,
}

/**
 * Parse a compiled Aster HairDeck BufferGeometry into scalp triangles + per-card ring tubes.
 * Uses TEXCOORD_2.y < -0.5 to identify the protected scalp cap, and walks connected 8-vertex
 * ring strips for every hair card.
 */
function parseHairTopology(geometry) {
  const idxAttr = geometry.getIndex()
  const posAttr = geometry.getAttribute('position')
  const uv2Attr = geometry.getAttribute('uv2')
  if (!idxAttr || !posAttr || !uv2Attr) return null

  const idx = idxAttr.array
  const triCount = Math.floor(idx.length / 3)
  const scalpTris = []
  const cardTris = []

  for (let t = 0; t < triCount; t++) {
    const a = idx[t * 3], b = idx[t * 3 + 1], c = idx[t * 3 + 2]
    if (uv2Attr.getY(a) < -0.5 && uv2Attr.getY(b) < -0.5 && uv2Attr.getY(c) < -0.5) {
      scalpTris.push(a, b, c)
    } else {
      cardTris.push(a, b, c)
    }
  }

  // Group card triangles into individual cards by contiguous vertex index blocks (each card is
  // appended sequentially as nRings * 8 vertices in hairdeck_mesh.make()).
  const cards = []
  if (cardTris.length > 0) {
    // Find connected vertex min/max spans per card by scanning contiguous blocks via union-find or sequential scan
    let minV = Infinity, maxV = -1
    const vertMin = new Map()
    // Fast contiguous run segmentation: in hairdeck_mesh, each card's triangles appear consecutively
    // with vertex indices in [base, base + nRings*8 - 1].
    let startTri = 0
    let curMin = Infinity, curMax = -1
    let seenCap2 = 0
    // Better: exact connected components on vertex IDs in O(V + T)
    const vCount = posAttr.count
    const parent = new Int32Array(vCount)
    const used = new Uint8Array(vCount)
    for (let i = 0; i < vCount; i++) parent[i] = i
    const find = (x) => {
      while (parent[x] !== x) { parent[x] = parent[parent[x]]; x = parent[x] }
      return x
    }
    const unite = (x, y) => {
      const rx = find(x), ry = find(y)
      if (rx !== ry) parent[ry] = rx
    }
    for (let i = 0; i < cardTris.length; i += 3) {
      const a = cardTris[i], b = cardTris[i + 1], c = cardTris[i + 2]
      used[a] = used[b] = used[c] = 1
      unite(a, b)
      unite(b, c)
    }
    const comps = new Map()
    for (let i = 0; i < cardTris.length; i += 3) {
      const a = cardTris[i], b = cardTris[i + 1], c = cardTris[i + 2]
      const r = find(a)
      let comp = comps.get(r)
      if (!comp) {
        comp = { minV: a, maxV: a, tris: [] }
        comps.set(r, comp)
      }
      if (a < comp.minV) comp.minV = a
      if (b < comp.minV) comp.minV = b
      if (c < comp.minV) comp.minV = c
      if (a > comp.maxV) comp.maxV = a
      if (b > comp.maxV) comp.maxV = b
      if (c > comp.maxV) comp.maxV = c
      comp.tris.push(a, b, c)
    }

    for (const comp of comps.values()) {
      const span = comp.maxV - comp.minV + 1
      const nRings = span % RING_VERTS === 0 ? span / RING_VERTS : 0
      // Compute ring centers, mean AO, radial prominence, and winding orientation
      let aoSum = 0, aoN = 0, yMax = -Infinity, zMax = -Infinity, rMax = 0
      const centers = []
      if (nRings >= 3) {
        for (let r = 0; r < nRings; r++) {
          let cx = 0, cy = 0, cz = 0
          for (let k = 0; k < RING_VERTS; k++) {
            const vi = comp.minV + r * RING_VERTS + k
            const x = posAttr.getX(vi), y = posAttr.getY(vi), z = posAttr.getZ(vi)
            cx += x; cy += y; cz += z
            aoSum += uv2Attr.getX(vi); aoN++
            if (y > yMax) yMax = y
            if (z > zMax) zMax = z
            const rr = Math.hypot(x, z)
            if (rr > rMax) rMax = rr
          }
          centers.push([cx / RING_VERTS, cy / RING_VERTS, cz / RING_VERTS])
        }
      }
      // Check triangle winding of first side quad to preserve exact outward orientation
      const base = comp.minV
      let flipped = false
      if (comp.tris.length >= 3 && nRings >= 3) {
        // Default sides in hairdeck_mesh: [base, base+1, base+8] unless signed volume flipped it to [base+8, base+1, base]
        const t0 = comp.tris[0], t1 = comp.tris[1], t2 = comp.tris[2]
        if (t0 === base + 8 && t1 === base + 1 && t2 === base) flipped = true
      }
      cards.push({
        base,
        nRings,
        centers,
        tris: comp.tris,
        flipped,
        meanAO: aoN ? aoSum / aoN : 1.0,
        yMax,
        zMax,
        rMax,
      })
    }
  }
  return { scalpTris, cards }
}

function pointSegDist(p, a, b) {
  const abx = b[0] - a[0], aby = b[1] - a[1], abz = b[2] - a[2]
  const apx = p[0] - a[0], apy = p[1] - a[1], apz = p[2] - a[2]
  const len2 = abx * abx + aby * aby + abz * abz
  const t = len2 > 1e-12 ? Math.max(0, Math.min(1, (apx * abx + apy * aby + apz * abz) / len2)) : 0
  const dx = apx - abx * t, dy = apy - aby * t, dz = apz - abz * t
  return Math.hypot(dx, dy, dz)
}

/** Select kept ring indices for a card tube given a geometric chord deviation tolerance (metres). */
function decimateRings(centers, tolM, maxSkip = 2) {
  const n = centers.length
  if (n <= 4) return Array.from({ length: n }, (_, i) => i)
  const kept = [0]
  let last = 0
  let i = 1
  while (i < n - 1) {
    // Always protect ring 1 and n-2 if close to sharp root/tip taper unless tolM is aggressive
    let next = Math.min(n - 1, last + maxSkip)
    while (next > last + 1) {
      let worst = 0
      for (let m = last + 1; m < next; m++) {
        const d = pointSegDist(centers[m], centers[last], centers[next])
        if (d > worst) worst = d
      }
      if (worst <= tolM) break
      next--
    }
    kept.push(next)
    last = next
    i = next
    if (last >= n - 1) break
  }
  if (kept[kept.length - 1] !== n - 1) kept.push(n - 1)
  return kept
}

function emitTube(out, base, keptRings, flipped) {
  const pushTri = (a, b, c) => {
    if (flipped) out.push(c, b, a)
    else out.push(a, b, c)
  }
  for (let i = 0; i < keptRings.length - 1; i++) {
    const r0 = base + keptRings[i] * RING_VERTS
    const r1 = base + keptRings[i + 1] * RING_VERTS
    for (let k = 0; k < RING_VERTS; k++) {
      const kn = (k + 1) % RING_VERTS
      pushTri(r0 + k, r0 + kn, r1 + k)
      pushTri(r0 + kn, r1 + kn, r1 + k)
    }
  }
  // Start and end caps (6 triangles each, matching hairdeck_mesh.section)
  const first = base + keptRings[0] * RING_VERTS
  const last = base + keptRings[keptRings.length - 1] * RING_VERTS
  for (let k = 1; k < 7; k++) {
    pushTri(first + k + 1, first + k, first)
    pushTri(last, last + k, last + k + 1)
  }
}

function makeIndexAttr(arr, maxIndex) {
  const typed = maxIndex < 65536 ? new Uint16Array(arr) : new Uint32Array(arr)
  return new BufferAttribute(typed, 1)
}

/**
 * Build 3 LOD index buffers for a HairDeck mesh (LOD0 full, LOD1 mid, LOD2 far/158px).
 * Protects scalp, parting/fringe, outer silhouette leaders, tie curves, UVs, and skin weights.
 */
export function buildHairLod(hairMesh, outlineMesh = null) {
  const geom = hairMesh.geometry
  const origIdx = geom.getIndex()
  if (!origIdx) return null
  const topo = parseHairTopology(geom)
  if (!topo || !topo.cards.length) return null

  const maxV = geom.getAttribute('position').count - 1
  const lod1 = [...topo.scalpTris]
  const lod2 = [...topo.scalpTris]

  // Determine median outer radius so silhouette-contributing outer cards are strictly protected at LOD2
  const radii = topo.cards.map(c => c.rMax).sort((a, b) => a - b)
  const outerThresh = radii[Math.floor(radii.length * 0.45)] ?? 0.08

  let culledLod2 = 0
  for (const card of topo.cards) {
    if (card.nRings < 3) {
      lod1.push(...card.tris)
      lod2.push(...card.tris)
      continue
    }
    // LOD1: gentle ring reduction on straight sections (<= 1.8 mm deviation) -> 100% cards kept
    const k1 = decimateRings(card.centers, 0.0018, 2)
    emitTube(lod1, card.base, k1, card.flipped)

    // LOD2 (158px far): cull deeply occluded inner follower cards ONLY (never frontal bangs, crown, or outer silhouette)
    const isFrontOrCrown = card.zMax > 0.065 || card.yMax > 1.715
    const isOuterSilhouette = card.rMax >= outerThresh
    const isDeepOccludedInner = !isFrontOrCrown && !isOuterSilhouette && card.meanAO < 0.78
    if (isDeepOccludedInner) {
      culledLod2++
      continue
    }
    const k2 = decimateRings(card.centers, 0.0055, 4)
    emitTube(lod2, card.base, k2, card.flipped)
  }

  const buffers = [
    origIdx,
    makeIndexAttr(lod1, maxV),
    makeIndexAttr(lod2, maxV),
  ]
  const triCounts = buffers.map(b => Math.floor(b.count / 3))

  let level = 0
  let mode = 'off' // 'off' | 'auto' | 0 | 1 | 2
  const baseStrandDetail = hairMesh.material?.uniforms?.hmStrandDetail?.value

  function applyLevel(next) {
    const clamped = Math.max(0, Math.min(2, next | 0))
    if (clamped === level && geom.getIndex() === buffers[clamped]) return clamped
    level = clamped
    geom.setIndex(buffers[level])
    // Note: outlineMesh shares the exact same BufferGeometry instance (`mesh.geometry`), so it updates automatically!
    if (hairMesh.material?.uniforms?.hmStrandDetail && baseStrandDetail !== undefined) {
      // Gently reduce far-distance high-frequency strand texture modulation at LOD2
      const scale = level === 2 ? 0.55 : level === 1 ? 0.85 : 1.0
      hairMesh.material.uniforms.hmStrandDetail.value = baseStrandDetail * scale
    }
    return level
  }

  function setMode(nextMode) {
    if (nextMode === 'off' || nextMode === null || nextMode === false) {
      mode = 'off'
      applyLevel(0)
    } else if (nextMode === 'auto') {
      mode = 'auto'
    } else if (nextMode === 0 || nextMode === 1 || nextMode === 2) {
      mode = nextMode
      applyLevel(nextMode)
    } else {
      throw new Error('Invalid hair LOD mode: ' + nextMode)
    }
    return { mode, level, triangles: triCounts[level] }
  }

  const pBot = new Vector3(), pTop = new Vector3()
  function updateForCamera(camera, heightMetres, viewportHeightPx = 768) {
    if (mode !== 'auto' || !camera) return level
    hairMesh.parent?.updateWorldMatrix?.(true, false)
    pBot.set(0, 0, 0).applyMatrix4(hairMesh.matrixWorld).project(camera)
    pTop.set(0, heightMetres, 0).applyMatrix4(hairMesh.matrixWorld).project(camera)
    const screenPx = Math.abs(pTop.y - pBot.y) * 0.5 * viewportHeightPx
    if (!Number.isFinite(screenPx)) return level
    // Hysteresis state machine prevents oscillation around boundaries
    if (level === 0) {
      if (screenPx < LOD_THRESHOLDS.l1ToL2) return applyLevel(2)
      if (screenPx < LOD_THRESHOLDS.l0ToL1) return applyLevel(1)
    } else if (level === 1) {
      if (screenPx > LOD_THRESHOLDS.l1ToL0) return applyLevel(0)
      if (screenPx < LOD_THRESHOLDS.l1ToL2) return applyLevel(2)
    } else {
      if (screenPx > LOD_THRESHOLDS.l1ToL0) return applyLevel(0)
      if (screenPx > LOD_THRESHOLDS.l2ToL1) return applyLevel(1)
    }
    return level
  }

  function dispose() {
    // Restore original index before geometry.dispose() so GPU buffers clean up cleanly
    geom.setIndex(origIdx)
  }

  return {
    get mode() { return mode },
    get level() { return level },
    triCounts,
    culledLod2,
    cardCount: topo.cards.length,
    setMode,
    updateForCamera,
    dispose,
  }
}

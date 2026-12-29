"""Light mesh -> snapped skin, normals, textures, bone weights: python finish.py dusk_wolf OUT_DIR [texture]"""
import json
import sys
import time
from pathlib import Path
import numpy as np
from numba import njit
from PIL import Image
from scipy import ndimage, sparse
import eye
from field import mirror
from load import load
from sculpt import Grid
import parts
import surface


@njit(cache=True)
def texels(uv, size, tri, bary, layers):
    for i in range(len(uv)):
        a, b, c = uv[i, 0] * size - .5, uv[i, 1] * size - .5, uv[i, 2] * size - .5
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(area) < 1e-9:
            continue
        x0, x1 = max(0, int(min(a[0], b[0], c[0]))), min(size - 1, int(max(a[0], b[0], c[0])) + 1)
        y0, y1 = max(0, int(min(a[1], b[1], c[1]))), min(size - 1, int(max(a[1], b[1], c[1])) + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                u = ((b[0] - x) * (c[1] - y) - (b[1] - y) * (c[0] - x)) / area
                v = ((c[0] - x) * (a[1] - y) - (c[1] - y) * (a[0] - x)) / area
                if min(u, v, 1 - u - v) >= -1e-4:
                    tri[y, x] = i
                    layers[y, x] += min(u, v, 1 - u - v) > 1e-3
                    bary[y, x, 0], bary[y, x, 1], bary[y, x, 2] = u, v, 1 - u - v


def texture(spec, grid, v, f, uv, size, n0, flow):
    """Colour, normal and occlusion-roughness-metal pictures plus UV use. `flow` is the hair direction per vertex."""
    tri, bary = np.full((size, size), -1), np.zeros((size, size, 3))
    layers = np.zeros((size, size), np.int32)
    texels(uv.astype(float), size, tri, bary, layers)
    hit = tri >= 0
    p = (v[f[tri[hit]]] * bary[hit][:, :, None]).sum(1).astype(np.float32)
    p = grid.snap(p, 2).astype(np.float32)
    c = spec.paint(p)
    n, _ = grid.normal(p)
    open_air = sum(np.clip(grid.distance(p + n * d) / d, 0, 1) for d in (.015, .04, .08)) / 3
    shade = np.clip((open_air - .25) / .60, 0, 1)[:, None]
    c = c * (np.array([.74, .72, .86]) * (1 - shade) + shade)       # Cool painted creases.
    near = ndimage.distance_transform_edt(~hit, return_distances=False, return_indices=True)

    def spread(values):
        img = np.zeros((size, size, 3), np.float32)
        img[hit] = values
        return img[near[0], near[1]][::-1]
    t, b = tri[hit], bary[hit][:, :, None]
    unit = lambda x: x / (np.linalg.norm(x, axis=1, keepdims=True) + 1e-12)
    rough = surface.roughness(spec, spec.paint, p)
    corner, sign = surface.corner_tangents(v, n0, f, uv)
    smooth = unit((n0[f[t]] * b).sum(1))
    tangent = (corner[t] * b).sum(1)
    tangent = unit(tangent - smooth * np.einsum('ij,ij->i', tangent, smooth)[:, None])
    detail = surface.strands(p, grid.normal(p, .006)[0], (flow[f[t]] * b).sum(1), np.clip((rough - .70) / .15, 0, 1))
    normal = surface.tangent_space(detail, smooth, tangent, sign[t])
    orm = np.stack([np.ones(len(p)), rough, np.zeros(len(p))], 1)       # Creases are already in the colour.
    return spread(c), spread(normal), spread(orm), hit, (layers > 1).sum() / hit.sum()


def triangles(sizes, loops, uv, v, n):
    """Split each quad along the diagonal that follows the surface best."""
    start = np.concatenate([[0], np.cumsum(sizes)[:-1]])
    out = [start[sizes == 3][:, None] + [0, 1, 2]]
    q = start[sizes == 4][:, None] + [0, 1, 2, 3]
    p, m = v[loops[q]], n[loops[q]]

    def worst(a, b, c):
        g = np.cross(p[:, b] - p[:, a], p[:, c] - p[:, a])
        g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-12
        return np.einsum('ij,ij->i', g, m[:, a] + m[:, b] + m[:, c])
    first = np.minimum(worst(0, 1, 2), worst(0, 2, 3)) >= np.minimum(worst(0, 1, 3), worst(1, 2, 3))
    out += [q[first][:, [0, 1, 2]], q[first][:, [0, 2, 3]], q[~first][:, [0, 1, 3]], q[~first][:, [1, 2, 3]]]
    k = np.concatenate(out)
    return loops[k], uv[k]


def sharpen(spec, grid, v):
    """Even quads blunt the fur points: stretch each end back to its designed tip, then settle on the skin.
    A pull ends before the neighbouring point, so close points do not tear each other."""
    goals = [np.array(t) * [s, 1, 1] for t in spec.tips() for s in ((1, -1) if t[0] else (1,))]
    apart = np.linalg.norm(np.array(goals)[:, None] - goals, axis=2) + 9 * np.eye(len(goals)) if goals else ()
    v, ends, lost = v.astype(float), {}, 0
    for p, gap in zip(goals, np.min(apart, axis=1) if goals else ()):
        d = np.linalg.norm(v - p, axis=1)
        d[list(ends)] = 9
        k = int(d.argmin())
        if d[k] > .09:
            lost += 1
            continue
        near = np.linalg.norm(v - v[k], axis=1)
        v = v + (p - v[k]) * (np.clip(1 - near / min(.10, .7 * gap), 0, 1)**2)[:, None]
        ends[k] = p
    for _ in range(3):
        v = grid.snap(v)
        for k, p in ends.items():
            v[k] = p
    if lost:
        raise SystemExit(f'{lost} of {len(goals)} fur points are missing from the light mesh')
    return v, ends


def turned(v, n, f):
    """Triangles facing against the skin around them; the ink line shows through each one."""
    flat = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    return np.einsum('ij,ij->i', flat, n[f].sum(1)) <= 0


def unfold(grid, m, v, ends, rounds=25):
    """Settle folded triangles: their corners move to the middle of their neighbours and back onto the skin. Fur tips stay."""
    for turn in range(rounds + 1):
        n, _ = grid.normal(v, .004)
        f, uv = triangles(m['sizes'], m['loops'], m['uv'], v, n)
        bad = turned(v, n, f)
        if not bad.any() or turn == rounds:
            break
        move = np.setdiff1d(f[bad], list(ends))
        e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
        e = np.concatenate([e, e[:, ::-1]])
        e = e[np.isin(e[:, 0], move)]
        total, count = np.zeros_like(v), np.zeros(len(v))
        np.add.at(total, e[:, 0], v[e[:, 1]])
        np.add.at(count, e[:, 0], 1)
        v = v.copy()
        v[move] = grid.snap(.4 * v[move] + .6 * total[move] / count[move][:, None])
    return v, n, f, uv, int(bad.sum())


def segment(P, a, b):
    d = b - a
    t = np.clip(((P - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(P - a - t[:, None] * d, axis=1)


def bones(spec):
    out = []
    for name, parent, a, b in spec.BONES:
        if not name.endswith('.L'):
            out.append((name, parent, a, b))
            continue
        for side, s in (('.L', 1), ('.R', -1)):
            p = parent[:-2] + side if parent.endswith('.L') else parent
            out.append((name[:-2] + side, p, (a[0] * s, *a[1:]), (b[0] * s, *b[1:])))
    e = spec.EYE
    c, o = np.array(e['centre']), np.array(e['out']) / np.linalg.norm(e['out'])
    for side, s in (('.L', 1), ('.R', -1)):
        m = np.array([s, 1, 1])
        out.append(('lid' + side, 'head', tuple(c * m), tuple((c + o * .05) * m)))
    return out


REACH = [['hips', 'chest', 'neck'], ['chest', 'arm', 'fore', 'hand'], ['hips', 'thigh', 'shin', 'hock', 'foot'],
         ['hips', 'tail1', 'tail2', 'tail3', 'tail4'], ['chest', 'neck'], ['chest', 'neck'], ['head'],
         ['head', 'ear'], ['head'], ['jaw']]


def weights(spec, rig, v, f, rounds=7):
    """Each body part listens only to its own bones, then the seams are relaxed over the surface."""
    names = [b[0] for b in rig]
    owner = spec.owners(mirror(v.astype(np.float32)))
    w = np.zeros((len(v), len(rig)))
    side = np.where(v[:, 0] >= 0, '.L', '.R')
    for k, allowed in enumerate(getattr(spec, 'REACH', REACH)):
        for s in ('.L', '.R'):
            at = (owner == k) & (side == s)
            if not at.any():
                continue
            for b in allowed:
                i = names.index(b if b in names else b + s)
                w[at, i] = 1 / (segment(v[at], *map(np.array, rig[i][2:])) + .004)**5
    w /= w.sum(1, keepdims=True)
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    e = np.concatenate([e, e[:, ::-1]])
    length = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1)
    A = sparse.csr_matrix((1 / (length + .004), (e[:, 0], e[:, 1])), (len(v), len(v)))
    A = sparse.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
    for _ in range(rounds):
        w = .5 * w + .5 * (A @ w)
    face = np.isin(owner, (6, 8)) & (v[:, 1] < spec.JAW[1] - .005)
    w[face] = 0
    w[face, names.index('head')] = 1
    lip = owner == 9
    hinge = np.clip((spec.JAW[1] + .025 - v[lip, 1]) / .06, 0, 1)
    w[lip] = 0
    w[lip, names.index('jaw')] = hinge
    w[lip, names.index('head')] = 1 - hinge
    small = np.sort(w, 1)[:, -4][:, None]
    w = np.where(w >= small, w, 0)
    return w / w.sum(1, keepdims=True)


def fangs(spec):
    """Small closed cones; jaw pair is turned into the open bind pose."""
    from field import turn_x
    out = []
    for base, tip, r, bone in spec.FANGS:
        a, b = np.array(base), np.array(tip)
        t = np.arange(6) / 6 * 2 * np.pi
        ring = a + np.stack([np.cos(t) * r, np.sin(t) * r, 0 * t], 1)
        v = np.vstack([ring, b]).astype(np.float32)
        n = np.vstack([ring - a, b - a])
        n = n / np.linalg.norm(n, axis=1, keepdims=True)
        f = np.array([(k, (k + 1) % 6, 6) for k in range(6)])
        if b[2] < a[2]:
            f = f[:, ::-1]
        if bone == 'jaw':
            v = turn_x(v, spec.JAW, spec.JAW_OPEN)
        for s in (1, -1):
            out.append((v * [s, 1, 1], n * [s, 1, 1], f if s > 0 else f[:, ::-1], bone))
    return out


def nose(spec, around=18, down=10):
    """Smooth ball, slightly flattened on top like a real snout tip."""
    c, r = map(np.array, spec.NOSE[:2])
    taper = spec.NOSE[2] if len(spec.NOSE) > 2 else 0.
    a, b = np.meshgrid(np.arange(around) / around * 2 * np.pi, np.arange(1, down) / down * np.pi)
    u = np.vstack([np.stack([np.cos(a) * np.sin(b), np.cos(b), np.sin(a) * np.sin(b)], -1).reshape(-1, 3), [[0, 1, 0], [0, -1, 0]]])
    n = u / r
    u = u * np.stack([1 + taper * u[:, 2], np.ones(len(u)), np.ones(len(u))], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    top, end, f = len(u) - 2, len(u) - 1, []
    for k in range(around):
        j = (k + 1) % around
        f += [(top, k, j), (end, (down - 2) * around + j, (down - 2) * around + k)]
        for i in range(down - 2):
            p, q = i * around, (i + 1) * around
            f += [(p + k, q + k, q + j), (p + k, q + j, p + j)]
    f, v = np.array(f), c + u * r
    out = np.einsum('ij,ij->i', np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), n[f[:, 0]]) < 0
    f[out] = f[out][:, ::-1]
    return v, n, f


def emit_map(spec, grid, v, f, uv, size):
    """Optional emissive mask for glowing jade runes, meridians, and cores."""
    emit_keys = set(getattr(spec, 'EMIT', ()))
    if not emit_keys:
        return None
    tri, bary = np.full((size, size), -1), np.zeros((size, size, 3))
    layers = np.zeros((size, size), np.int32)
    texels(uv.astype(float), size, tri, bary, layers)
    hit = tri >= 0
    p = (v[f[tri[hit]]] * bary[hit][:, :, None]).sum(1).astype(np.float32)
    p = grid.snap(p, 2).astype(np.float32)
    colours = spec.COLORS
    keep = dict(colours)
    try:
        colours.update({k: (keep[k] if k in emit_keys else np.zeros(3, np.float32)) for k in keep})
        em = spec.paint(p)
    finally:
        colours.update(keep)
    near = ndimage.distance_transform_edt(~hit, return_distances=False, return_indices=True)
    img = np.zeros((size, size, 3), np.float32)
    img[hit] = em
    return img[near[0], near[1]][::-1]


def main(name, folder, size=None):
    start = time.time()
    spec, out = load(name), Path(folder)
    size = int(size or getattr(spec, 'TEX_SIZE', 2048))
    grid = Grid(spec, getattr(spec, 'CELL', .005), out / 'grid.npy')
    m = np.load(out / 'light.npz')
    v = grid.snap(m['v'].astype(np.float32))
    v, ends = sharpen(spec, grid, v)
    v, n, f, uv, folded = unfold(grid, m, v, ends)
    body_type = getattr(spec, 'BODY', 'quadruped')
    if body_type not in ('quadruped', 'static'):
        raise ValueError(f'Unsupported body: {body_type}')
    if body_type == 'static':
        maps = texture(spec, grid, v, f, uv, size, n, np.tile([0., 0., 1.], (len(v), 1)))
        for image, tag in zip(maps, ('color', 'normal', 'orm')):
            Image.fromarray((np.clip(image, 0, 1) * 255 + .5).astype(np.uint8)).save(out / f'{spec.NAME}_{tag}.png')
        np.savez(out / 'game.npz', v=v, n=n, f=f, uv=uv, w=np.empty((len(v), 0)), m=np.zeros(len(f), int))
        (out / 'rig.json').write_text(json.dumps(dict(name=spec.NAME, body=body_type, bones=[], has_eye=False)))
        return
    if size == 512 and getattr(spec, 'PARTS', ()):
        uv = uv.copy()
        uv[..., 1] *= .84
    rig = bones(spec)
    w = weights(spec, rig, v, f)
    way = np.array([np.subtract(r[3], r[2]) for r in rig], float)
    flow = w @ (way / np.linalg.norm(way, axis=1, keepdims=True))
    *maps, taken, twice = texture(spec, grid, v, f, uv, size, n, flow)
    used, strips = taken.mean(), {}
    for part in getattr(spec, 'PARTS', ()):                   # Same colours, same strip.
        key = (part['colours'], part.get('rough'), part.get('rings'))
        if key not in strips:
            strips[key] = parts.free_strip(taken)
            parts.paint(spec, part, [img[::-1] for img in maps], strips[key])
    for img, tag in zip(maps, ('color', 'normal', 'orm')):
        img = img if tag != 'orm' else img.reshape(size // 2, 2, size // 2, 2, 3).mean((1, 3))
        Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8)).save(out / f'{spec.NAME}_{tag}.png', optimize=True)
    em_img = emit_map(spec, grid, v, f, uv, size)
    if em_img is not None:
        Image.fromarray((np.clip(em_img, 0, 1) * 255 + .5).astype(np.uint8)).save(out / f'{spec.NAME}_emit.png', optimize=True)
    eye_pic = eye.picture(spec)
    Image.fromarray((np.clip(eye_pic, 0, 1) * 255 + .5).astype(np.uint8)).save(out / f'{spec.NAME}_eye.png', optimize=True)
    if spec.EYE.get('emit'):
        e_em = np.zeros_like(eye_pic)
        h_e, w_e = eye_pic.shape[:2]
        # Glowing iris on the open eye (left half only), dark outside pupil/sclera edges.
        left = eye_pic[:, :w_e // 2]
        glow_mask = np.clip((left[:, :, 1] - left[:, :, 0] * .7) * 2.2, 0, 1)
        e_em[:, :w_e // 2] = left * glow_mask[:, :, None]
        Image.fromarray((np.clip(e_em, 0, 1) * 255 + .5).astype(np.uint8)).save(out / f'{spec.NAME}_eye_emit.png', optimize=True)
    wet = np.full((128, 256, 3), (1., .95, 0.))               # Eyes carry painted glints; only the nose corner shines.
    wet[:3, :3, 1] = surface.ROUGH['nose']
    Image.fromarray((wet * 255 + .5).astype(np.uint8)).save(out / f'{spec.NAME}_eye_orm.png', optimize=True)
    names = [b[0] for b in rig]
    # Extra pieces share one mesh; piece 0 uses the skin picture, piece 1 the eye picture.
    V, N, F, UV, W, M = [v], [n], [f], [uv], [w], [np.zeros(len(f), int)]

    def add(p, q, t, corner, bone, mat):
        k = sum(map(len, V))
        V.append(p), N.append(q), F.append(t + k), UV.append(corner), M.append(np.full(len(t), mat))
        one = np.zeros((len(p), len(rig)))
        for b in [bone] if isinstance(bone, str) else bone:
            i = names.index(b)
            one[:, i] = 1 / (segment(p, *map(np.array, rig[i][2:])) + .004)**5
        W.append(one / one.sum(1, keepdims=True))
    for p, q, t, at, part, side in parts.pieces(spec):
        key = (part['colours'], part.get('rough'), part.get('rings'))
        add(p, q, t, parts.place(at, strips[key], size), [b if b in names else b + side for b in part['bones']], 0)
    for lift, half, bone in ((None, 0, 'head'), (.0042, 1, 'lid')):
        p, t, box, q = eye.patch(spec, grid, 5, 24, lift)
        box = np.stack([((box[:, 0] / 1.04 + 1) / 2 + half) / 2, (box[:, 1] / 1.04 + 1) / 2], 1)
        for s, tag in ((1, '.L'), (-1, '.R')):
            turn = t if s > 0 else t[:, ::-1]
            add(p * [s, 1, 1], q * [s, 1, 1], turn, box[turn], bone if bone == 'head' else bone + tag, 1)
    white = eye_white(eye.picture(spec, 256))
    for p, q, t, bone in fangs(spec):
        add(p, q, t, np.broadcast_to(white, (len(t), 3, 2)), bone, 1)
    p, q, t = nose(spec)
    add(p, q, t, np.broadcast_to([.004, .996], (len(t), 3, 2)), 'head', 1)      # The dark corner of the eye picture.
    np.savez(out / 'game.npz', v=np.concatenate(V), n=np.concatenate(N), f=np.concatenate(F), uv=np.concatenate(UV),
             w=np.concatenate(W), m=np.concatenate(M))
    (out / 'rig.json').write_text(json.dumps({'name': spec.NAME, 'body': body_type, 'motion_module': getattr(spec, 'MOTION_MODULE', 'motion'), 'fitted': bool(spec.warp.lattices or spec.strokes), 'bones': rig, 'jaw_open': spec.JAW_OPEN, 'clips': getattr(spec, 'CLIPS', None),
                                              'game_clips': getattr(spec, 'GAME_CLIPS', None),
                                              'springs': getattr(spec, 'SPRINGS', ()), 'tail_scale': getattr(spec, 'TAIL_SCALE', 1.),
                                              'lid_out': [float(x) for x in np.array(spec.EYE['out']) / np.linalg.norm(spec.EYE['out'])]}))
    print('FINISH', json.dumps({'turned_faces': folded, 'triangles': int(sum(map(len, F))), 'bones': len(rig), 'uv_used': round(float(used), 2), 'uv_overlap': round(float(twice), 4), 'tips_kept': len(ends),
                               
                                'skin_error_mm_p95': round(float(np.percentile(np.abs(grid.distance(v[f].mean(1))), 95) * 1000), 1),
                                'seconds': round(time.time() - start, 1)}))


def eye_white(img):
    """Texture spot whose neighbourhood is purest white, for the teeth."""
    half = img[:, :img.shape[1] // 2].mean(2)
    y, x = np.unravel_index(ndimage.minimum_filter(half, 5).argmax(), half.shape)
    return np.array([(x + .5) / img.shape[1], 1 - (y + .5) / img.shape[0]])


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)

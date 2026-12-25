"""Numbers read from a delivered model and its design sheet. No opinions here, only measurements."""
import numpy as np
from numba import njit
from scipy import ndimage, sparse
from scipy.sparse import csgraph
from skimage.color import deltaE_ciede2000, rgb2lab

STEP = .003                                    # Picture-plane sampling, metres.


@njit(cache=True)
def paint_depth(S, F, W, H, depth, ids, bary):
    for i in range(len(F)):
        a, b, c = S[F[i, 0]], S[F[i, 1]], S[F[i, 2]]
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if area == 0:
            continue
        x0, x1 = max(0, int(np.floor(min(a[0], b[0], c[0])))), min(W - 1, int(max(a[0], b[0], c[0])) + 1)
        y0, y1 = max(0, int(np.floor(min(a[1], b[1], c[1])))), min(H - 1, int(max(a[1], b[1], c[1])) + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                u = ((b[0] - x) * (c[1] - y) - (b[1] - y) * (c[0] - x)) / area
                v = ((c[0] - x) * (a[1] - y) - (c[1] - y) * (a[0] - x)) / area
                w = 1 - u - v
                if u >= 0 and v >= 0 and w >= 0:
                    d = u * a[2] + v * b[2] + w * c[2]
                    if d > depth[y, x]:
                        depth[y, x], ids[y, x] = d, i
                        bary[y, x, 0], bary[y, x, 1], bary[y, x, 2] = u, v, w


def axes(yaw):
    """Right and towards-camera directions for a camera turned by yaw degrees around the creature."""
    a = np.radians(yaw)
    return np.array([np.cos(a), np.sin(a), 0]), np.array([np.sin(a), -np.cos(a), 0])


def plane(half=.95, top=1.35, step=STEP):
    u, z = np.arange(-half, half + step / 2, step), np.arange(0, top + step / 2, step)
    return np.meshgrid(u, z)


def look(pieces, yaw, images=None, step=STEP):
    """Outline and, when images are given, unlit colours of the model on the picture plane."""
    U, Z = plane(step=step)
    right, back = axes(yaw)
    H, W = U.shape
    depth, colour = np.full((H, W), -1e9), np.zeros((H, W, 3), np.float32)
    for p in pieces:
        S = np.stack([(p['v'] @ right - U[0, 0]) / step, p['v'][:, 2] / step, p['v'] @ back], 1)
        ids, bary = np.full((H, W), -1), np.zeros((H, W, 3))
        paint_depth(S, p['f'], W, H, depth, ids, bary)
        hit = ids >= 0
        if images is None or not hit.any() or p['uv'] is None or images.get(p['material']) is None:
            continue
        img = images[p['material']]
        uv = (p['uv'][p['f'][ids[hit]]] * bary[hit][:, :, None]).sum(1)
        h, w = img.shape[:2]
        colour[hit] = img[np.clip(uv[:, 1] * h, 0, h - 1).astype(int), np.clip(uv[:, 0] * w, 0, w - 1).astype(int)]
    return depth > -1e8, colour, U, Z


def overlap(a, b):
    return float((a & b).sum() / max((a | b).sum(), 1))


def outline(pieces, sheet, view):
    """Share of the joint area covered by both the model and the drawing."""
    mask, _, U, Z = look(pieces, sheet.views[view]['yaw'])
    want, use = sheet.sample(view, U, Z), sheet.usable(view, Z)
    return overlap(mask & use, want & use), mask & use, want & use


def nearest_yaw(pieces, sheet, view):
    """Camera angle that explains the drawing best, whatever the sheet claims. Slides sideways to forgive the centre."""
    def score(yaw):
        mask, _, U, Z = look(pieces, yaw, step=.008)
        want, use = sheet.sample(view, U, Z), sheet.usable(view, Z)
        return max((overlap(np.roll(mask, k, 1) & use, want & use), k * .008) for k in range(-24, 25, 2))
    coarse = max(range(0, 91, 10), key=lambda y: score(y)[0])
    yaw = max(range(max(coarse - 8, 0), min(coarse + 8, 90) + 1, 2), key=lambda y: score(y)[0])
    share, slide = score(yaw)
    return {'yaw': yaw, 'overlap': round(share, 3), 'slide': round(slide, 3)}


def landmarks(spec, sheet):
    """Distance between drawn and built eye and nose, as a share of the drawn height."""
    built = {'eye': np.array(spec.EYE['centre']), 'nose': np.array(spec.NOSE[0])}
    out = {}
    for name, v in sheet.views.items():
        right, _ = axes(v['yaw'])
        for key, pixel in v.get('landmarks', {}).items():
            here = np.array([built[key] @ right, built[key][2]])
            out[f'{name}.{key}'] = round(float(np.linalg.norm(here - sheet.point(name, pixel)) / sheet.height(name)), 4)
    return out


def tips(pieces, goals, reach=.006):
    """Designed fur points that the delivered mesh does not reach."""
    v = pieces[0]['v']
    return [[round(float(x), 3) for x in g] for g in goals if np.linalg.norm(v - g, axis=1).min() > reach]


def buried(spec, goals, limit=.55, radius=.02):
    """Fur points swallowed by the body: more than `limit` of a small ball around the end is solid."""
    ball = np.random.default_rng(0).normal(size=(600, 3))
    ball *= radius * np.random.default_rng(1).random((600, 1))**(1 / 3) / np.linalg.norm(ball, axis=1, keepdims=True)
    out = []
    for g in goals:
        P = (np.asarray(g) + ball).astype(np.float32)
        P[:, 0] = np.abs(P[:, 0])
        if (spec.shape(P) < 0).mean() > limit:
            out.append([round(float(x), 3) for x in g])
    return out


def both_sides(points):
    return [np.array(t) * [s, 1, 1] for t in points for s in ((1, -1) if t[0] else (1,))]


def shells(piece):
    """Separate closed parts and open edges of the main skin; seams are welded by position."""
    _, same = np.unique(np.round(piece['v'], 6), axis=0, return_inverse=True)
    f = same.reshape(-1)[piece['f']]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    e = np.sort(np.concatenate([f[:, :2], f[:, 1:], f[:, [2, 0]]]), 1)
    n = same.max() + 1
    used = np.unique(f)
    label = csgraph.connected_components(sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)[1]
    count = np.unique(e[:, 0] * n + e[:, 1], return_counts=True)[1]
    return {'pieces': int(len(np.unique(label[used]))), 'open_edges': int((count == 1).sum())}


def palette(pieces, images, sheet, view, colours):
    """Share of each named colour on the model and on the drawing, over the area both cover."""
    mask, seen, U, Z = look(pieces, sheet.views[view]['yaw'], images)
    both = mask & sheet.sample(view, U, Z) & sheet.usable(view, Z)
    names = list(colours)
    lab = rgb2lab(np.array([colours[n] for n in names])[None])[0]

    def share(rgb):
        d = np.stack([deltaE_ciede2000(rgb2lab(rgb[both][None])[0], np.broadcast_to(c, (both.sum(), 3))) for c in lab])
        return np.bincount(d.argmin(0), minlength=len(names)) / both.sum()
    drawn = ndimage.grey_closing(sheet.sample(view, U, Z, picture=True), (7, 7, 1)).astype(np.float32)      # Drops the ink lines.
    a, b = share(seen), share(drawn)
    return {n: {'built': round(float(x), 3), 'drawn': round(float(y), 3)} for n, x, y in zip(names, a, b)}


def budget(glb):
    """What a game pays: triangles, surfaces, bones, texture sizes, file size."""
    doc = glb.doc
    maps = {'normal': any('normalTexture' in m for m in doc.get('materials', [])),
            'orm': any('metallicRoughnessTexture' in m.get('pbrMetallicRoughness', {}) for m in doc.get('materials', []))}
    pieces = glb.pieces()
    return {'triangles': int(sum(len(p['f']) for p in pieces)), 'surfaces': len(pieces), 'bones': sum(len(s['joints']) for s in doc.get('skins', [])),
            'clips': [a.get('name') for a in doc.get('animations', [])], 'megabytes': round(glb.bytes / 1e6, 2), 'maps': maps,
            'without_uv': sum(p['uv'] is None for p in pieces)}

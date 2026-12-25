"""Light mesh, atlas and baked pictures for one garment piece: python props/finish/piece.py cuirass [--size 2048]

The wardrobe generators build pieces from regular patches of rows and columns. Dropping the rows and columns that carry no shape keeps
that order, so bone weights and body changes are worked out again by the generator's own rules instead of being copied across.
Everything the dropped points knew, plus relief from detail.py, goes into colour, normal and ORM pictures.
Result: props/out/pieces/<name>/. The delivered wardrobe in models/ and godot/character/parts/ is never touched.
"""
import argparse
import json
import sys
import time
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'forge'), str(ROOT / 'props' / 'finish')]
import build                                     # noqa: E402
import detail                                    # noqa: E402
import drape                                     # noqa: E402
import occlusion                                 # noqa: E402
from drape import between, flat                  # noqa: E402
from glb import Part                             # noqa: E402
from morph import deltas, targets                # noqa: E402
from shape import normals                        # noqa: E402, F401

TOLERANCE = .20                                  # Centimetres a dropped point may leave the light surface.
CLOTH = .12                                      # Same for cloth, which carries cords thinner than plate trims.
HEM = .06                                        # Same for cloth below its first covered row: trousers and skirts end just under it and show through.
COVERED = .4                                     # Openness below which a point counts as lying under a plate.
CORD = .07                                       # A cord may leave its path by this part of its girth, less than half its thickness.
STUD = 6                                         # Largest girth of a stud or bead.
TIGHT = .03                                      # Smallest limit for a cloth layer lying close over another one.
FORMS = ({'Junior': 1.}, {'Build': 1., 'Frame': .82})      # Bodies that bend a garment most.
GAP, SMALL = 4, 8                                # Pixels between atlas strips and the narrowest strip.


def patches(name):
    """Every regular patch of a piece as (rows, columns) arrays in centimetres."""
    part = Part(name)
    build.PARTS[name](part)
    out = []
    for mat, items in part.surfaces.items():
        for p, n, c, uv, j, w, tris in items:
            wide = int(tris[0].max())
            pg, ng, cg, jg, wg, uvg = (a.reshape(-1, wide, a.shape[-1]) for a in (p, n, c, j, w, uv))
            g = pg * 100
            if len(p) % wide or len(tris) != 2 * (wide - 1) * (len(p) // wide - 1):
                raise ValueError(f'{name}: a {mat} patch is not a regular grid')
            out.append(dict(mat=mat, p=g, n=ng, c=cg, j=jg, w=wg, uv=uvg, flip=tris[0][1] == wide,
                            wrap=bool(np.allclose(g[:, 0], g[:, -1], atol=1e-6))))
    for q in out:
        change = dict(zip(targets(name), deltas(name, q['p'].reshape(-1, 3) * .01, q['j'].reshape(-1, 4), q['w'].reshape(-1, 4), q['mat'])))
        q['forms'] = [sum(change[k] * x for k, x in mix.items()).reshape(q['p'].shape) * 100 for mix in FORMS if set(mix) <= set(change)]
    cloth = [q for q in out if q['mat'] == 'cloth']
    for q, weave in zip(cloth, detail.chosen(name, len(cloth))):
        q['weave'] = weave
    return part, out


def kept(forms, limit, least, closed=False):
    """Rows to keep. Greedy: always drop the row whose loss moves the surface least, while every point stays inside its own limit.
    Inside a patch only the step out of the surface counts, on its two open edges any step does.
    `forms` holds (points, normals) for every body the piece must fit: what is flat on one can be bent on another."""
    keep = list(range(len(limit)))
    def cost(a, b):
        t = ((np.arange(a + 1, b) - a) / (b - a))[:, None, None]
        worst = 0.
        for p, n in forms:
            off = p[a + 1:b] - (p[a] * (1 - t) + p[b] * t)
            out = np.abs((off * n[a + 1:b]).sum(-1))
            if not closed:
                out[:, [0, -1]] = np.linalg.norm(off[:, [0, -1]], axis=2)
            worst = max(worst, float((out / limit[a + 1:b]).max()))
        return worst
    price = {k: cost(k - 1, k + 1) for k in keep[1:-1]}
    while len(keep) > least and price:
        k = min(price, key=price.get)
        if price[k] > 1:
            break
        i = keep.index(k)
        keep.pop(i)
        del price[k]
        for m in (i - 1, i):
            if 0 < m < len(keep) - 1:
                price[keep[m]] = cost(keep[m - 1], keep[m + 1])
    return np.array(keep)


def lighter(parts):
    """For every patch: rows and columns worth keeping, and its points after settling on the light patches below it. Wide patches go first."""
    done, trees = {}, {}
    for k in sorted(range(len(parts)), key=lambda k: -np.linalg.norm(np.diff(parts[k]['p'], axis=1), axis=2).sum(1).mean()):
        q = parts[k]
        p, wrap = drape.follow(q, list(trees), parts, done, trees), q['wrap']
        girth = np.linalg.norm(np.diff(p, axis=1), axis=2).sum(1).max()
        length = np.linalg.norm(np.diff(p, axis=0), axis=2).sum(0).max()
        if wrap and length < 1.5 * girth and girth < STUD:             # Studs and beads are small and round: nothing to gain, a lot to lose.
            done[k] = np.arange(p.shape[0]), np.arange(p.shape[1]), p
            continue
        room = drape.clearance(q, list(trees), parts, trees) if q['mat'] in drape.HOSTS else None
        limit = min(HEM if q.get('hem') else CLOTH if q['mat'] == 'cloth' else TOLERANCE, girth * CORD if wrap else TOLERANCE, max(room * .45, TIGHT) if room else TOLERANCE)
        limit = np.full(p.shape[:2], limit)
        way = np.sign((normals(q['p'], wrap) * q['n']).sum(-1).mean()) or 1.
        forms = [(p, q['n'])] + [(p + d, normals(q['p'] + d, wrap) * way) for d in q['forms']]
        rows = kept(forms, limit, 2, wrap)
        cord = min(TOLERANCE, girth * .14) if wrap and girth < 6 else 0
        cols = kept([(a[rows].transpose(1, 0, 2), b[rows].transpose(1, 0, 2)) for a, b in forms], np.maximum(limit, cord)[rows].T, 5 if wrap else 2)
        done[k] = rows, cols, p
        if q['mat'] in drape.HOSTS:
            trees[k] = drape.search(q)
    return [done[k] for k in range(len(parts))]


def split_hem(parts, shade):
    """Cut cloth in two rows above the first fully covered row, so the hem can keep its columns while the hidden rest gets light. The step between them is out of sight."""
    out = []
    for q, a in zip(parts, shade):
        hidden = np.flatnonzero((a < COVERED).all(1)) if q['mat'] == 'cloth' else []
        inner = [r for r in hidden if (a[:r] >= COVERED).any() and r + 1 in hidden and r + 2 < len(a)]
        if not inner:
            out.append((q, a))
            continue
        for rows, hem in ((slice(0, inner[0] + 2), True), (slice(inner[0], None), False)):
            out.append(({**{k: v[rows] if k in ('p', 'n', 'c', 'j', 'w', 'uv') else v for k, v in q.items()}, 'hem': hem, 'forms': [d[rows] for d in q['forms']]}, a[rows]))
    return [q for q, _ in out], [a for _, a in out]


def pack(sizes, side):
    """Shelves of strips, tallest first. Returns corners, or None when the strips do not fit."""
    at, x, y, shelf = [None] * len(sizes), GAP, GAP, 0
    for k in sorted(range(len(sizes)), key=lambda k: -sizes[k][1]):
        w, h = sizes[k]
        if x + w + GAP > side:
            x, y, shelf = GAP, y + shelf + 2 * GAP, 0
        if x + w + GAP > side or y + h + GAP > side:
            return None
        at[k] = (x, y)
        x, shelf = x + w + 2 * GAP, max(shelf, h)
    return at


def layout(parts, side):
    """Largest common density (pixels per centimetre) at which all strips fit. Long strips are laid down."""
    size = [(np.linalg.norm(np.diff(q['p'], axis=1), axis=2).sum(1).mean(), np.linalg.norm(np.diff(q['p'], axis=0), axis=2).sum(0).mean()) for q in parts]
    low, high, best = .5, 80., None
    for _ in range(24):
        mid = (low + high) / 2
        boxes = [tuple(int(np.clip(round(x * mid), SMALL, side - 2 * GAP)) for x in s) for s in size]
        turned = [b[1] > b[0] for b in boxes]
        at = pack([b[::-1] if t else b for b, t in zip(boxes, turned)], side)
        if at:
            low, best = mid, (mid, boxes, turned, at)
        else:
            high = mid
    if best is None:
        raise ValueError('The atlas is too small for this piece')
    return size, *best


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c**(1 / 2.4) - .055)


def strip(q, shade, choice, size, box, seed):
    """Pictures of one patch, with a border of GAP pixels that continues the surface."""
    (w, h), (wide, long) = box, size
    rows, cols, settled = choice
    H, W = q['p'].shape[:2]
    u, v = np.meshgrid((np.arange(-GAP, w + GAP) + .5) / w, (np.arange(-GAP, h + GAP) + .5) / h)
    in_u, in_v = (u % 1 if q['wrap'] else np.clip(u, 0, 1)), np.clip(v, 0, 1)
    x, y = in_u * (W - 1), in_v * (H - 1)
    height, tone, rough = np.zeros(u.shape), np.ones(u.shape), np.full(u.shape, .7)
    if q['mat'] in detail.KINDS:
        height, tone, rough = (detail.CLOTH[q['weave']] if q['mat'] == 'cloth' else detail.KINDS[q['mat']])(in_u * wide, in_v * long, wide, long, seed, w / wide, q['wrap'])
    dense_n, colour, ao = unit(between(q['n'], x, y)), between(q['c'], x, y), between(shade[..., None], x, y)[..., 0]
    step = [np.maximum(1, a) for a in (W - 1, H - 1)]
    along, down = (unit(between(np.gradient(q['p'], axis=a), x, y)) for a in (1, 0))
    slope_v, slope_u = np.gradient(height, long / h, wide / w)
    inside = np.zeros(u.shape, bool)
    inside[GAP:-GAP, GAP:-GAP] = True
    wanted = unit(dense_n - along * slope_u[..., None] - down * slope_v[..., None])
    # The light mesh's own frame, built exactly as the shader does from screen derivatives of position and UV.
    n = unit(flat(q['n'], rows, cols, x, y)[0])
    _, px, py = flat(settled, rows, cols, x, y)
    pu, pv = px * step[0], py * step[1]
    a, b = np.cross(pv, n), np.cross(n, pu)
    sign = np.sign((a * pu).sum(-1, keepdims=True))
    a, b = a * sign, b * sign
    return dict(normal=wanted, frame=(a, b, n), colour=srgb(colour * tone[..., None]), orm=np.stack([ao, rough, np.full(u.shape, float(q['mat'] in ('steel', 'gold')))], -1), inside=inside)


def solved(frame, wanted, w, h):
    """Wanted direction as (x, y, z) in the frame T = a / height, B = b / width, both scaled by the longer one."""
    a, b, n = frame
    a, b = a / h, b / w                          # a comes from the change along v and b from the change along u, both per pixel.
    big = np.maximum(np.linalg.norm(a, axis=-1), np.linalg.norm(b, axis=-1))[..., None]
    M = np.stack([a / np.maximum(big, 1e-12), b / np.maximum(big, 1e-12), n], -1)
    weak = np.abs(np.linalg.det(M)) < .02        # Collapsed corners have no direction of their own.
    M[weak] = np.eye(3)
    x = np.linalg.solve(M, wanted[..., None])[..., 0]
    x[weak] = (0, 0, 1)
    return unit(np.where(x[..., 2:] < .05, np.concatenate([x[..., :2], np.full((*x.shape[:-1], 1), .05)], -1), x))


def shades(parts):
    """Contact shadow on the full mesh of the whole piece, so trims darken the plate under them."""
    p = np.concatenate([q['p'].reshape(-1, 3) for q in parts]) * .01
    n = np.concatenate([q['n'].reshape(-1, 3) for q in parts])
    faces, at = [], 0
    for q in parts:
        faces.append(triangles(*q['p'].shape[:2], False) + at)
        at += q['p'].shape[0] * q['p'].shape[1]
    value, out, at = occlusion.visibility(p, n, np.concatenate(faces)), [], 0
    for q in parts:
        h, w = q['p'].shape[:2]
        out.append(value[at:at + h * w].reshape(h, w))
        at += h * w
    return out


def triangles(h, w, flip):
    i = np.arange(w * h).reshape(h, w)[:-1, :-1].ravel()[:, None]
    return (i + ([0, w, 1, 1, w, w + 1] if flip else [0, 1, w, 1, w + 1, w])).reshape(-1, 3)


def bake(name, side):
    part, parts = patches(name)
    plain = [q for q in parts if q['mat'] not in detail.KINDS]        # Ink and gems are painted by the shader alone.
    parts = [q for q in parts if q['mat'] in detail.KINDS]
    if not parts:
        raise SystemExit(f'{name} has no cloth, steel or gold to bake')
    parts, shade = split_hem(parts, shades(parts))
    size, density, boxes, turned, at = layout(parts, side)
    maps = {'color': np.full((side, side, 3), .5), 'normal': np.full((side, side, 3), (.5, .5, 1.)), 'orm': np.full((side, side, 3), (1., .7, 0.))}
    light, used = Part(name), 0
    choice = lighter(parts)
    for k, q in enumerate(parts):
        (rows, cols, settled), (w, h), (x, y) = choice[k], boxes[k], at[k]
        s = strip(q, shade[k], choice[k], size[k], boxes[k], 100 + k)
        n = solved(s['frame'], s['normal'], w, h)
        if turned[k]:                            # Laid down: atlas x follows the patch length.
            n = n[..., [1, 0, 2]]
        for key, picture in (('color', s['colour']), ('normal', n * .5 + .5), ('orm', s['orm'])):
            tile = picture.transpose(1, 0, 2) if turned[k] else picture
            maps[key][y - GAP:y - GAP + tile.shape[0], x - GAP:x - GAP + tile.shape[1]] = tile
        used += w * h
        u, v = np.meshgrid(cols / (q['p'].shape[1] - 1) * w, rows / (q['p'].shape[0] - 1) * h)
        uv = np.stack([v, u] if turned[k] else [u, v], -1) + [x, y]
        cut = np.ix_(rows, cols)
        light.surfaces[q['mat']].append((*((settled if a == 'p' else q[a])[cut].reshape(-1, q[a].shape[-1]) * (.01 if a == 'p' else 1) for a in ('p', 'n', 'c')), (uv / side).reshape(-1, 2),
                                         q['j'][cut].reshape(-1, 4), q['w'][cut].reshape(-1, 4), triangles(len(rows), len(cols), q['flip'])))
    for mat in {q['mat'] for q in plain}:
        light.surfaces[mat] = part.surfaces[mat]
    return part, light, maps, dict(density_px_per_cm=round(density, 1), atlas_used=round(used / side**2, 2), patches=len(parts)), (parts, choice)


def main():
    args = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    args.add_argument('name', choices=sorted(build.PARTS))
    args.add_argument('--size', type=int, default=2048, choices=(1024, 2048, 4096))
    a = args.parse_args()
    start = time.time()
    out = ROOT / 'props' / 'out' / 'pieces' / a.name
    out.mkdir(parents=True, exist_ok=True)
    full, light, maps, info, _ = bake(a.name, a.size)
    before, after = (sum(len(x[-1]) for items in p.surfaces.values() for x in items) for p in (full, light))
    saved = light.save(out / f'{a.name}.glb')
    for key, picture in maps.items():
        spread = np.random.default_rng(0).random(picture.shape) if key == 'normal' else .5   # Dither: 256 steps alone show as bands on smooth steel.
        Image.fromarray(np.clip(np.clip(picture, 0, 1) * 255 + spread, 0, 255).astype(np.uint8)).save(out / f'{a.name}_{key}.png')
    report = dict(piece=a.name, triangles_before=before, triangles_after=after, less=round(1 - after / before, 3), glb_bytes_before=(ROOT / 'models' / f'{a.name}.glb').stat().st_size,
                  glb=saved, pictures_bytes=sum((out / f'{a.name}_{k}.png').stat().st_size for k in maps), size=a.size, **info, seconds=round(time.time() - start, 1))
    (out / 'report.json').write_text(json.dumps(report, indent=1) + '\n', encoding='utf8')
    print('PIECE', json.dumps(report))


if __name__ == '__main__':
    main()

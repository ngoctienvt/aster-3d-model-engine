"""Does the light piece move like the full one? python props/tests/check_piece.py cuirass

Compares both meshes point by point on every sampled animation frame and at every body change, and their outlines from eight sides.
"""
import json
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / d) for d in ('props/finish', 'props/creature')]
import drape                                     # noqa: E402
import piece                                     # noqa: E402
from morph import deltas, targets                # noqa: E402
from peek import raster                          # noqa: E402
from rig import NAMES                            # noqa: E402

BODIES = {'plain': {}, 'broad': {'Build': 1., 'Frame': .82}, 'slim': {'Frame': -.28, 'Waist': -.24}, 'child': {'Junior': 1.}}


def moved(name, grid, q, mix, bones):
    p, j, w = grid * .01, q['j'].reshape(-1, 4), q['w'].reshape(-1, 4)
    p = p + sum(mix[k] * d for k, d in zip(targets(name), deltas(name, p, j, w, q['mat'])) if mix.get(k)) if any(mix.values()) else p
    m = (bones[j] * w[..., None, None]).sum(1)
    return (np.einsum('nij,nj->ni', m[:, :3, :3], p) + m[:, :3, 3]) * 100


def outline(meshes, yaw, scale=6., side=1100):
    a = np.radians(yaw)
    right, back = np.array([np.cos(a), 0, -np.sin(a)]), np.array([np.sin(a), 0, np.cos(a)])
    z, ids, bary = np.full((side, side), -1e9), np.full((side, side), -1), np.zeros((side, side, 3))
    for p, f in meshes:
        raster(np.stack([side / 2 + p @ right * scale, side - (p[:, 1] - 60) * scale, p @ back], 1), f.astype(np.int64), side, side, z, ids, bary)
    return ids >= 0


def sunk(parts, choice, ties, full, light):
    """Share of trim points that stood over their cloth and are now level with it or under it, and the worst single trim."""
    def normal(k, x, y):
        return piece.unit(drape.between(piece.normals(full[k], parts[k]['wrap']) * parts[k]['way'], x, y))

    lost, seen, worst = 0, 0, 0.
    for k, tie in ties.items():
        x, y = drape.spots(full[k].shape)
        a = drape.heights(full[k].reshape(-1, 3), tie, lambda h, x, y: drape.between(full[h], x, y), normal)
        b = drape.heights(drape.flat(light[k], *choice[k][:2], x, y)[0].reshape(-1, 3), tie, lambda h, x, y: drape.flat(light[h], *choice[h][:2], x, y)[0], normal)
        over = a > .08
        gone = over & (b < .02)
        lost, seen = lost + gone.sum(), seen + over.sum()
        worst = max(worst, gone.sum() / over.sum()) if over.sum() > 8 else worst
    return lost / max(seen, 1), worst


def check(name):
    _, parts = piece.patches(name)
    parts = [q for q in parts if q['mat'] in piece.detail.KINDS]
    parts, _ = piece.split_hem(parts, piece.shades(parts))
    choice, poses = piece.lighter(parts), json.loads((ROOT / 'logs' / 'poses.json').read_text(encoding='utf8'))
    hosts = [k for k, q in enumerate(parts) if q['mat'] in drape.HOSTS]
    trees = {k: drape.search(parts[k]) for k in hosts}
    for q in parts:
        q['way'] = np.sign((piece.normals(q['p'], q['wrap']) * q['n']).sum(-1).mean()) or 1.
    wide = [np.linalg.norm(np.diff(q['p'], axis=1), axis=2).sum(1).mean() for q in parts]
    ties = {k: drape.tied(q['p'].reshape(-1, 3), [h for h in hosts if wide[h] > wide[k] * 1.05], trees) for k, q in enumerate(parts)}
    order = [poses['names'].index(k) for k in NAMES]
    frames = [(f'{r["clip"]}', np.asarray(r['transforms'], float)[order]) for r in poses['frames'][::6]]
    frames = [(c, m if m.shape[1] == 4 else np.concatenate([m, np.tile([[[0, 0, 0, 1.]]], (len(m), 1, 1))], 1)) for c, m in frames]
    gaps, outlines, under = {}, [], []
    for body, mix in BODIES.items():
        for clip, bones in frames:
            full = [moved(name, q['p'].reshape(-1, 3), q, mix, bones).reshape(q['p'].shape) for q in parts]
            light = [moved(name, c[2].reshape(-1, 3), q, mix, bones).reshape(q['p'].shape) for q, c in zip(parts, choice)]
            off = np.concatenate([np.linalg.norm(drape.flat(b, r, c, *drape.spots(a.shape))[0] - a, axis=2).ravel() for a, b, (r, c, _) in zip(full, light, choice)]) * 10
            gaps.setdefault((body, clip), []).append((np.percentile(off, 95), off.max()))
        under.append(sunk(parts, choice, ties, full, light))
        meshes = [[(g.reshape(-1, 3), piece.triangles(*g.shape[:2], q['flip'])) for g, q in zip(full, parts)],
                  [(g[np.ix_(r, c)].reshape(-1, 3), piece.triangles(len(r), len(c), q['flip'])) for g, q, (r, c, _) in zip(light, parts, choice)]]
        for yaw in range(0, 360, 45):
            a, b = (outline(m, yaw) for m in meshes)
            outlines.append((a ^ b).sum() / (a | b).sum())
    out = {f'{b}/{c}': dict(p95_mm=round(float(np.max([g[0] for g in v])), 2), max_mm=round(float(np.max([g[1] for g in v])), 2)) for (b, c), v in gaps.items()}
    return dict(frames=len(frames), still=out, outline_worst=round(float(max(outlines)), 4), sunk=round(float(max(u[0] for u in under)), 4), sunk_worst_trim=round(float(max(u[1] for u in under)), 3))


if __name__ == '__main__':
    r = check(sys.argv[1])
    print('PIECE_MOVES', r['frames'], 'frames, worst outline change', f'{r["outline_worst"]:.2%}', 'trim points sunk', f'{r["sunk"]:.2%}', 'worst trim', f'{r["sunk_worst_trim"]:.0%}')
    for k, v in r['still'].items():
        print('  ', k, v)

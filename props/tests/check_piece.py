"""Does the light piece move like the full one? python props/tests/check_piece.py cuirass

Compares both meshes point by point on every sampled animation frame and at every body change, and their outlines from eight sides.
"""
import json
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / d) for d in ('props/finish', 'props/creature')]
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


def check(name):
    _, parts = piece.patches(name)
    parts = [q for q in parts if q['mat'] in piece.detail.KINDS]
    parts, shade = piece.split_hem(parts, piece.shades(parts))
    choice, poses = piece.lighter(parts, shade), json.loads((ROOT / 'logs' / 'poses.json').read_text(encoding='utf8'))
    order = [poses['names'].index(k) for k in NAMES]
    frames = [(f'{r["clip"]}', np.asarray(r['transforms'], float)[order]) for r in poses['frames'][::6]]
    frames = [(c, m if m.shape[1] == 4 else np.concatenate([m, np.tile([[[0, 0, 0, 1.]]], (len(m), 1, 1))], 1)) for c, m in frames]
    gaps, outlines = {}, []
    for body, mix in BODIES.items():
        for clip, bones in frames:
            full, light, off = [], [], []
            for q, (rows, cols) in zip(parts, choice):
                h, w = q['p'].shape[:2]
                a = moved(name, q['p'].reshape(-1, 3), q, mix, bones).reshape(h, w, 3)
                y, x = np.meshgrid(np.arange(h, dtype=float), np.arange(w, dtype=float), indexing='ij')
                off.append(np.linalg.norm(piece.flat(a, rows, cols, x, y)[0] - a, axis=2).ravel())
                full.append((a.reshape(-1, 3), piece.triangles(h, w, q['flip'])))
                light.append((a[np.ix_(rows, cols)].reshape(-1, 3), piece.triangles(len(rows), len(cols), q['flip'])))
            off = np.concatenate(off) * 10
            gaps.setdefault((body, clip), []).append((np.percentile(off, 95), off.max()))
        for yaw in range(0, 360, 45):
            a, b = outline(full, yaw), outline(light, yaw)
            outlines.append((a ^ b).sum() / (a | b).sum())
    out = {f'{b}/{c}': dict(p95_mm=round(float(np.max([g[0] for g in v])), 2), max_mm=round(float(np.max([g[1] for g in v])), 2)) for (b, c), v in gaps.items()}
    return dict(frames=len(frames), still=out, outline_worst=round(float(max(outlines)), 4))


if __name__ == '__main__':
    r = check(sys.argv[1])
    print('PIECE_MOVES', r['frames'], 'frames, worst outline change', f'{r["outline_worst"]:.2%}')
    for k, v in r['still'].items():
        print('  ', k, v)

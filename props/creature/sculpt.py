"""Creature numbers -> dense surface: python sculpt.py dusk_wolf OUT_DIR"""
import json
import sys
import time
from pathlib import Path
import numpy as np
from scipy import ndimage, sparse
from scipy.sparse import csgraph
from skimage.measure import marching_cubes
from field import mirror
from load import load
import eye


class Grid:
    """Cached half-space distance field; answers distance and normal at any point."""
    def __init__(self, spec, cell, saved=None):
        lo, hi = (np.array(v, np.float32) for v in spec.BOUNDS)
        lo = lo - [3 * cell, 0, 0]
        n = np.ceil((hi - lo) / cell).astype(int) + 1
        self.lo, self.cell = lo, cell
        if saved:
            self.d = np.load(saved)
            return
        axes = [lo[k] + np.arange(n[k]) * cell for k in range(3)]
        P = np.stack(np.meshgrid(*axes, indexing='ij'), -1).reshape(-1, 3).astype(np.float32)
        self.d = spec.shape(mirror(P)).reshape(n).astype(np.float32)

    def distance(self, P):
        q = (mirror(P.astype(np.float32)) - self.lo) / self.cell
        return ndimage.map_coordinates(self.d, q.T, order=1, mode='nearest')

    def normal(self, P, e=None):
        e = e or self.cell
        g = np.stack([self.distance(P + v) - self.distance(P - v) for v in np.eye(3) * e], 1) / (2 * e)
        size = np.linalg.norm(g, axis=1, keepdims=True)
        return g / np.maximum(size, 1e-6), size[:, 0]

    def snap(self, P, rounds=3):
        for _ in range(rounds):
            n, size = self.normal(P)
            P = P - n * np.clip(self.distance(P) / np.maximum(size, .5), -.01, .01)[:, None]
        return P


def regions(spec, P, n):
    """Texture sheets: one body part, one side, front or back."""
    q = mirror(P)
    o = spec.owners(q)
    split = np.where(np.isin(o, (1, 2)), q[:, 0] > getattr(spec, 'LEG_X', .114), 0)
    split = np.where(np.isin(o, (7, 8)), n[:, 1] < 0, split)
    split = np.where(o == 9, n[:, 2] > .35, split)
    return o * 4 + (P[:, 0] >= 0) * 2 + split


def surface(grid):
    full = np.concatenate([grid.d[:3:-1], grid.d[3:]], 0)
    v, f, _, _ = marching_cubes(full, 0., spacing=(grid.cell,) * 3)
    v[:, 0] -= (len(grid.d) - 4) * grid.cell
    v[:, 1:] += grid.lo[1:]
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0:
        f = f[:, ::-1]
    return v, f


def check(v, f):
    """Closed, one piece, no tunnels; QuadriFlow hangs and eats memory on anything else."""
    e = np.sort(np.concatenate([f[:, :2], f[:, 1:], f[:, [2, 0]]]), 1).astype(np.int64)
    key, count = np.unique(e[:, 0] * len(v) + e[:, 1], return_counts=True)
    links = sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v), len(v)))
    pieces = csgraph.connected_components(links, directed=False)[0]
    tunnels = pieces - (len(v) - len(key) + len(f)) // 2
    if (count != 2).any():
        spot = v[e[np.isin(e[:, 0] * len(v) + e[:, 1], key[count != 2])]].reshape(-1, 3)
        raise SystemExit(f'Surface is open between {spot.min(0).round(3)} and {spot.max(0).round(3)}')
    return {'pieces': int(pieces), 'tunnels': int(tunnels)}


if __name__ == '__main__':
    start = time.time()
    spec = load(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    grid = Grid(spec, float(sys.argv[3]) if len(sys.argv) > 3 else .005)
    np.save(out / 'grid.npy', grid.d)
    v, f = surface(grid)
    health = check(v, f)
    n0 = grid.normal(v)[0]
    np.savez(out / 'dense.npz', v=v.astype(np.float32), f=f, region=regions(spec, v.astype(np.float32), n0))
    # A look at the design before any retopology: skin plus finely cut eye patches.
    if getattr(spec, 'BODY', 'quadruped') == 'static':
        print('STATIC', health)
        sys.exit(0)
    p, t, uv, n = eye.patch(spec, grid, 60, 160)
    ec = eye.sample(eye.picture(spec, 256), uv, 0)
    flip = np.array([-1, 1, 1])
    k = len(v)
    np.savez(out / 'look.npz', v=np.concatenate([v, p, p * flip]), n=np.concatenate([n0, n, n * flip]),
             f=np.concatenate([f, t + k, t[:, ::-1] + k + len(p)]), c=np.concatenate([spec.paint(v.astype(np.float32)), ec, ec]))
    print('SCULPT', json.dumps({**health, 'verts': len(v), 'faces': len(f), 'seconds': round(time.time() - start, 1)}))

"""Keep trims on top of the cloth they lie on.

A light cloth surface cuts corners, so it sinks a little under every trim. Each trim point is tied to the closest place on the cloth or
plate below it and follows that place when it moves. The same ties tell how many trim points ended up under the cloth.
"""
import numpy as np
from scipy.spatial import cKDTree

NEAR, FAR = .8, 1.8                              # Centimetres: full follow up to NEAR, none beyond FAR.
FINE = 4                                         # Places looked at per grid cell when searching the closest one.
HOSTS = ('cloth', 'steel')


def between(grid, x, y):
    """Smooth lookup on a grid of (rows, columns, values) at fractional positions."""
    h, w = grid.shape[:2]
    i, j = np.clip(y.astype(int), 0, h - 2), np.clip(x.astype(int), 0, w - 2)
    fy, fx = (y - i)[..., None], (x - j)[..., None]
    return (grid[i, j] * (1 - fx) + grid[i, j + 1] * fx) * (1 - fy) + (grid[i + 1, j] * (1 - fx) + grid[i + 1, j + 1] * fx) * fy


def flat(grid, rows, cols, x, y):
    """Lookup on the light mesh itself, split into the same two triangles per cell. Also the change along x and y of the patch."""
    g = grid[np.ix_(rows, cols)].astype(float)
    i, j = np.clip(np.searchsorted(rows, y, 'right') - 1, 0, len(rows) - 2), np.clip(np.searchsorted(cols, x, 'right') - 1, 0, len(cols) - 2)
    dy, dx = (rows[i + 1] - rows[i]).astype(float), (cols[j + 1] - cols[j]).astype(float)
    fy, fx = ((y - rows[i]) / dy)[..., None], ((x - cols[j]) / dx)[..., None]
    a, b, c, d = g[i, j], g[i, j + 1], g[i + 1, j], g[i + 1, j + 1]
    near = fx + fy <= 1
    ex, ey = np.where(near, b - a, d - c), np.where(near, c - a, d - b)
    return np.where(near, a + ex * fx + ey * fy, d - ex * (1 - fx) - ey * (1 - fy)), ex / dx[..., None], ey / dy[..., None]


def spots(shape):
    """Fractional positions (x, y) of every grid point."""
    y, x = np.meshgrid(np.arange(shape[0], dtype=float), np.arange(shape[1], dtype=float), indexing='ij')
    return x, y


def search(q):
    h, w = q['p'].shape[:2]
    y, x = np.meshgrid(np.linspace(0, h - 1, (h - 1) * FINE + 1), np.linspace(0, w - 1, (w - 1) * FINE + 1), indexing='ij')
    return cKDTree(between(q['p'], x, y).reshape(-1, 3)), x.ravel(), y.ravel()


def tied(points, hosts, trees):
    """For every point: which host is closest, where on it (x, y) and how far away."""
    best, who = np.full(len(points), np.inf), np.full(len(points), -1)
    x, y = np.zeros(len(points)), np.zeros(len(points))
    for k in hosts:
        tree, tx, ty = trees[k]
        d, i = tree.query(points, distance_upper_bound=FAR)
        better = d < best
        best[better], who[better], x[better], y[better] = d[better], k, tx[i[better]], ty[i[better]]
    return who, x, y, best


def heights(points, tie, surface, normal):
    """Height of points over their places. `surface(k, x, y)` and `normal(k, x, y)` read host k."""
    who, x, y, _ = tie
    out = np.full(len(points), np.nan)
    for k in np.unique(who[who >= 0]):
        m = who == k
        out[m] = ((points[m] - surface(k, x[m], y[m])) * normal(k, x[m], y[m])).sum(-1)
    return out


def clearance(q, hosts, parts, trees):
    """Height of a cloth layer over the layers below it, low end. None when nothing is close."""
    points = q['p'].reshape(-1, 3)
    tie = tied(points, hosts, trees)
    up = heights(points, tie, lambda k, x, y: between(parts[k]['p'], x, y), lambda k, x, y: between(parts[k]['n'], x, y))
    up = up[(tie[3] < NEAR) & (up > 0)]
    return float(np.percentile(up, 10)) if len(up) > 8 else None


def follow(q, hosts, parts, done, trees):
    """New dense points of a trim after its hosts became light. Thin cords and studs move as solid things."""
    p = q['p']
    small = np.ptp(p.reshape(-1, 3), axis=0).max() < 2.5
    cord = q['wrap'] and np.linalg.norm(np.diff(p, axis=1), axis=2).sum(1).max() < 6
    points = p[:, :-1].mean(1) if cord else p.reshape(-1, 3)
    who, x, y, far = tied(points, hosts, trees)
    shift = np.zeros_like(points)
    for k in np.unique(who[who >= 0]):
        m = who == k
        n = between(parts[k]['n'], x[m], y[m])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        rows, cols, grid = done[k]
        step = ((flat(grid, rows, cols, x[m], y[m])[0] - between(parts[k]['p'], x[m], y[m])) * n).sum(-1, keepdims=True)
        shift[m] = n * step * np.clip((FAR - far[m]) / (FAR - NEAR), 0, 1)[:, None]
    if small:
        return p + shift.mean(0)
    return p + (shift[:, None] if cord else shift.reshape(p.shape))

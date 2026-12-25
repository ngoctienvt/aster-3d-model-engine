"""Signed distance shapes for smooth creatures. Units are metres, +Z up, the creature faces -Y."""
import numpy as np
from numba import njit, prange


def curve(points, steps=18):
    """Catmull-Rom through control rows (x, y, z, radius)."""
    p = np.asarray(points, float)
    if len(p) == 2:
        t = np.linspace(0, 1, steps + 1)[:, None]
        return (p[0] * (1 - t) + p[1] * t).astype(np.float32)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(q) - 2):
        t = np.linspace(0, 1, steps, endpoint=False)[:, None]
        a, b, c, d = q[i - 1:i + 3]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    out = np.vstack([*out, p[-1:]])
    out[:, 3] = np.maximum(out[:, 3], p[:, 3].min())
    return out.astype(np.float32)


@njit(parallel=True, fastmath=True, cache=True)
def _tube(P, C, n, flat, reach, out):
    lo = np.array([C[:, k].min() - C[:, 3].max() for k in range(3)], np.float32)
    hi = np.array([C[:, k].max() + C[:, 3].max() for k in range(3)], np.float32)
    for i in prange(len(P)):
        x, y, z = P[i]
        ex = max(lo[0] - x, x - hi[0], 0.)
        ey = max(lo[1] - y, y - hi[1], 0.)
        ez = max(lo[2] - z, z - hi[2], 0.)
        far = np.sqrt(ex * ex + ey * ey + ez * ez)
        if far > reach:
            out[i] = far
            continue
        best = 1e9
        for s in range(len(C) - 1):
            ax, ay, az, ar = C[s]
            bx, by, bz, br = C[s + 1]
            dx, dy, dz = bx - ax, by - ay, bz - az
            L = dx * dx + dy * dy + dz * dz + 1e-12
            t = min(1., max(0., ((x - ax) * dx + (y - ay) * dy + (z - az) * dz) / L))
            vx, vy, vz = x - ax - t * dx, y - ay - t * dy, z - az - t * dz
            side = vx * n[0] + vy * n[1] + vz * n[2]
            d = np.sqrt(vx * vx + vy * vy + vz * vz + (flat * flat - 1) * side * side) - (ar + t * (br - ar))
            best = min(best, d)
        out[i] = best


TIPS = set()                                   # Every sharp end drawn so far, for the light mesh to keep.


def tube(P, points, flat=1., normal=(1, 0, 0), steps=18, reach=.09):
    """Round limb or, with flat > 1, a blade squeezed along `normal`."""
    if points[-1][3] < .006:
        TIPS.add(tuple(points[-1][:3]))
    out = np.empty(len(P), np.float32)
    n = np.asarray(normal, np.float32)
    _tube(P, curve(points, steps), n / np.linalg.norm(n), float(flat), reach, out)
    return out


def stroke(a, b, points):
    """Distance to a tapered brush line drawn on a flat projection."""
    out = np.empty(len(a), np.float32)
    flat = np.stack([a, b, np.zeros_like(a)], 1).astype(np.float32)
    _tube(flat, curve([(u, v, 0, r) for u, v, r in points]), np.array([0, 0, 1], np.float32), 1., .02, out)
    return out


def ball(P, centre, radii):
    r = np.asarray(radii, np.float32)
    q = P - np.asarray(centre, np.float32)
    a = np.linalg.norm(q / r, axis=1)
    b = np.linalg.norm(q / r**2, axis=1)
    return a * (a - 1) / np.maximum(b, 1e-6)


def blend(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25


def carve(a, b, k):
    return -blend(-a, b, k)


def mirror(P):
    Q = P.copy()
    Q[:, 0] = np.abs(Q[:, 0])
    return Q


def turn_x(P, pivot, degrees):
    a = np.radians(degrees)
    c, s = np.float32(np.cos(a)), np.float32(np.sin(a))
    q = P - np.asarray(pivot, np.float32)
    return np.stack([q[:, 0], c * q[:, 1] - s * q[:, 2], s * q[:, 1] + c * q[:, 2]], 1) + np.asarray(pivot, np.float32)


def step(edge, value, soft=.0016):
    t = np.clip((value - edge) / (2 * soft) + .5, 0, 1)
    return t * t * (3 - 2 * t)

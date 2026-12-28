"""Shared parts for living-tree bosses: twisted-strand limbs, eye-like balls and flat needle or blossom clouds.

A character's COLORS must hold: ink, bark, bark_pale, dead, dead_dark, jade_glow. Front is -Y.
"""
import numpy as np
from meshkit import curve, _norm, _grid_quads, _smooth_normals


def heading(deg):
    a = np.radians(deg)
    return np.array([np.sin(a), -np.cos(a), 0.0])


def strand(U, T, count, twist):
    s = U * count + twist * T + .30 * np.sin(2 * np.pi * U + 5 * T) + .16 * np.sin(4 * np.pi * U - 9 * T)
    return np.floor(s), s - np.floor(s)


def lobe(frac):
    return np.sin(np.pi * np.clip(frac, 0, 1)) ** .62


def bark(U, V, C, count, twist, pale_at):
    n, f = strand(U, V, count, twist)
    n = np.mod(n, count)
    grain = .5 + .5 * np.sin(f * 21 + 3.5 * np.sin(V * 17 + n * 2.1) + n)
    body = lobe(f)[..., None]
    img = C['ink'] * (1 - body) + (C['bark'] * (1 - .35 * grain[..., None]) + C['bark_pale'] * (.35 * grain[..., None])) * body
    for which, lo, hi in pale_at:
        width = .62 * np.clip((V - lo) / .10, 0, 1) * np.clip((hi - V) / .14, 0, 1) + .02 * np.sin(V * 60)
        m = ((n == which) & (np.abs(f - .5) < width)).astype(np.float32)[..., None]
        wood = C['dead'] * (1 - .38 * (grain[..., None] > .78)) + C['dead_dark'] * (.38 * (grain[..., None] > .78))
        img = img * (1 - m) + (wood * (.55 + .45 * body) + C['dead_dark'] * (.45 * (1 - body))) * m
    return img


def crack(U, V, count, twist, chosen):
    n, f = strand(U, V, count, twist)
    n = np.mod(n, count)
    out = np.zeros(U.shape, np.float32)
    for which, lo, hi in chosen:
        way = .5 + .20 * np.sin(V * 34 + which) + .08 * np.sin(V * 83)
        w = .055 * np.clip((V - lo) / .06, 0, 1) * np.clip((hi - V) / .08, 0, 1)
        out = np.maximum(out, np.clip((w - np.abs(f - way)) / .02, 0, 1) * (n == which))
    return out[..., None]


def grooved(b, points, bones, paint, around, steps, count, twist, depth, flare=0., emit=None, rough=.86, tile=(256, 512)):
    """Curved limb whose surface is made of twisted strands."""
    c = curve(points, steps).astype(np.float64)
    k = len(c)
    way = _norm(np.gradient(c[:, :3], axis=0))
    side = _norm(np.cross(way[0], (0., 1., 0.) if abs(way[0, 1]) < .85 else (1., 0., 0.)))
    u = np.linspace(0, 1, around + 1)
    ang = 2 * np.pi * u
    V, UV = [], []
    for i, (pt, d) in enumerate(zip(c, way)):
        side = _norm(side - d * np.dot(side, d))
        up = np.cross(d, side)
        t = i / (k - 1)
        _, f = strand(u, t, count, twist)
        deep = depth + flare * max(0., 1 - t / .22) ** 2
        r = max(pt[3], .004) * (1 - deep + 1.35 * deep * lobe(f))
        V.append(pt[:3] + (np.cos(ang)[:, None] * side + np.sin(ang)[:, None] * up) * r[:, None])
        UV.append(np.stack([u, np.full_like(u, t)], 1))
    V, UV = np.vstack(V), np.vstack(UV)
    F = _grid_quads(around + 1, k)
    centre = np.repeat(c[:, :3], around + 1, 0)
    a, bb, cc = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    if np.einsum('ij,ij->i', np.cross(bb - a, cc - a), a - centre[F[:, 0]]).sum() < 0:
        F = F[:, ::-1]
    N = _smooth_normals(V, F).reshape(k, around + 1, 3)
    N[:, 0] = N[:, -1] = _norm(N[:, 0] + N[:, -1])          # The seam is doubled for the picture, not for the light.
    b._add(V, F, UV, bones, paint, rough=rough, emit=emit, n=N.reshape(-1, 3), tile=tile)


def ball(b, centre, radii, bones, paint, nu, nv, span=(0, 2 * np.pi), bump=None, emit=None, rough=.86, tile=(256, 256)):
    """Ellipsoid measured from the front (-Y); `span` cuts out a shell for an eye cover."""
    u, v = np.linspace(0, 1, nu), np.linspace(0, 1, nv)
    U, W = np.meshgrid(u, v)
    a, h = span[0] + U * (span[1] - span[0]), (W - .5) * np.pi
    d = np.stack([np.sin(a) * np.cos(h), -np.cos(a) * np.cos(h), np.sin(h)], -1)
    grow = 1 if bump is None else bump(d)[..., None]
    P = np.asarray(centre) + d * np.asarray(radii) * grow
    F = _grid_quads(nu, nv)
    V = P.reshape(-1, 3)
    n = _smooth_normals(V, F).reshape(nv, nu, 3)
    if (n * d).sum() < 0:
        n = -n
    if span[1] - span[0] > 6:
        n[:, 0] = n[:, -1] = _norm(n[:, 0] + n[:, -1])
    n[0], n[-1] = (0, 0, -1), (0, 0, 1)
    b._add(V, F, np.stack([U, W], -1).reshape(-1, 2), bones, paint, rough=rough, emit=emit, n=n.reshape(-1, 3), tile=tile)


def tuft_paint(dark, mid, pale, count=1500, size=.021, seed=3):
    """Leaf or blossom cloud seen from above: brush dabs laid from dark to pale, denser light on the upper side."""
    def paint(U, V, C):
        rng = np.random.default_rng(seed)
        h, w = U.shape
        img = (np.broadcast_to(C[dark] * .55 + C[mid] * .45, (h, w, 3))).copy()
        for layer, (tint, share) in enumerate(((C[dark], .30), (C[mid], .42), (C[mid] * .5 + C[pale] * .5, .18), (C[pale], .10))):
            for _ in range(int(count * share)):
                x, y, a = rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0, np.pi)
                long, thin = size * rng.uniform(.8, 1.5) * (1.15 - .12 * layer), size * rng.uniform(.34, .52)
                x0, x1, y0, y1 = int((x - long) * w), int((x + long) * w) + 1, int((y - long) * h), int((y + long) * h) + 1
                window = (slice(max(y0, 0), max(y1, 0)), slice(max(x0, 0), max(x1, 0)))
                dx, dy = U[window] - x, V[window] - y
                p, q = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
                on = np.abs(q) < thin * np.clip(1 - (p / long) ** 2, 0, 1)
                img[window] = np.where(on[..., None], tint * rng.uniform(.93, 1.06), img[window])
        return img
    return paint


def foliage(b, centre, width, bone, seed, paint, tile=(420, 420), lumps=9):
    """Cloud pad of overlapping lumps. The picture is laid flat from above, where the game camera looks from."""
    rng = np.random.default_rng(seed)
    c = np.asarray(centre, float)
    spots = [(0, 0, .20, .52), (.24, -.10, .26, .36), (-.26, .08, .24, .38)]
    for i in range(lumps):
        a = 2 * np.pi * (i + rng.uniform(-.25, .25)) / lumps
        r = rng.uniform(.56, .74)
        spots.append((r * np.cos(a), .74 * r * np.sin(a), rng.uniform(-.12, .05), rng.uniform(.26, .40)))
    for x, y, z, s in spots:
        ph = rng.uniform(0, 6, 3)

        def bump(d):
            a = np.arctan2(d[..., 0], -d[..., 1])
            side = np.clip(1 - np.abs(d[..., 2]), 0, 1)
            return (1 + .15 * side * np.abs(np.sin(a * 6.5 + ph[0])) + .05 * np.sin(5 * d[..., 2] + 3 * a + ph[1])) * np.where(d[..., 2] < 0, 1 - .5 * -d[..., 2], 1)
        before = len(b.parts)
        ball(b, c + np.array([x, y, z]) * width, np.array([s, s * .88, s * .56]) * width, bone, paint, 40, 10, bump=bump, rough=.92, tile=tile)
        part = b.parts[before]
        flat = (part['v'][:, :2] - c[:2]) / (2.3 * width) + .5
        part['uv'] = np.clip(np.stack([flat[:, 0], flat[:, 1] + .10 * (part['v'][:, 2] - c[2]) / width], 1), 0, 1).astype(np.float32)

"""Heavy knight: arming sword and heater shield, drawn in the grip frame like the other equipment."""
import numpy as np
from grasp import SOCKETS
from plate import plate, facet, OLD_GOLD, SILVER, SHINE, DARK, CLOTH, HIDE
from shape import vec, grid, oval, tube, surface, mix, sin, cos, TAU, SIDES
from weapons import mount

RIGHT, LEFT = 'WristR', 'WristL'
SOOT = '2a2531'


def bar(obj, rings, color, bind, mat='gold'):
    """Beam with flat sides and sharp edges. `rings` is a list of closed cross sections with the same point count."""
    g = np.asarray(rings, float)
    for i in range(len(g) - 1):
        middle = g[i:i + 2].mean((0, 1))
        for j in range(g.shape[1]):
            k = (j + 1) % g.shape[1]
            facet(obj, np.array([[g[i, j], g[i, k]], [g[i + 1, j], g[i + 1, k]]]), color, bind, mat, middle)
    for ring, other in ((g[0], g[1]), (g[-1], g[-2])):
        c = ring.mean(0)
        for j in range(len(ring)):
            k = (j + 1) % len(ring)
            facet(obj, np.array([[ring[j], ring[k]], [c, c]]), color, bind, mat, other.mean(0))


def box(y, x, half_x, half_z, chamfer=.35):
    """Eight-sided section at height y, seen along Y."""
    a, b, c = half_x, half_z, chamfer * min(half_x, half_z)
    pts = [(a - c, b), (a, b - c), (a, c - b), (a - c, -b), (c - a, -b), (-a, c - b), (-a, b - c), (c - a, b)]
    return [(x + px, y, pz) for px, pz in pts]


def handle(obj, lo, hi, bind):
    y = np.linspace(lo, hi, 40)[:, None]
    a = np.linspace(0, TAU, 17)[None]
    twist = 1.5 + .16 * cos(y * 4.4 + a)
    surface(obj, vec(twist * sin(a), y, twist * cos(a)), mix(SOOT, HIDE, .5 + .5 * cos(y * 4.4 + a)), bind, 'leather', wrap=True)


def sword(obj):
    handle(obj, -10.5, 9.5, RIGHT)
    # Blade: bright edge bevel, broad flat, dark sunk fuller. Every face is its own plane.
    rows = [(9., 4.3, 1.05), (12., 4.3, 1.05), (45., 3.9, .95), (76., 3.3, .8), (84., 2.9, .7), (95.5, .05, .1)]
    q = np.array([0, .17, .27, .7, 1.])
    h = np.array([.42, .42, .95, .8, .05])
    tone = [DARK, SILVER, SILVER, SHINE]
    for s in SIDES:
        for k in SIDES:
            for (y0, w0, t0), (y1, w1, t1) in zip(rows, rows[1:]):
                for i in range(4):
                    # The fuller ends before the point.
                    dip = [h if y < 70 else np.r_[.95, .95, .95, h[3:]] for y in (y0, y1)]
                    cell = np.array([[[k * w * q[j], y, s * t * d[j]] for j in (i, i + 1)] for y, w, t, d in ((y0, w0, t0, dip[0]), (y1, w1, t1, dip[1]))])
                    facet(obj, cell, tone[i] if y0 < 70 or i else SILVER, RIGHT, 'plate', np.array([0, (y0 + y1) / 2, -4. * s if i < 2 else 0]))
    # Guard: a heavy block with arms that widen and turn up towards the blade.
    bar(obj, [box(7.6, 0, 3.1, 2.), box(8.4, 0, 3.7, 2.5), box(12.2, 0, 3.7, 2.4), box(13.6, 0, 2.6, 1.7)], OLD_GOLD, RIGHT)
    for s in SIDES:
        stations = [(2.6, 10.1, 1.35, 1.35), (8., 10.2, 1.1, 1.05), (11.6, 11.2, 1.25, 1.1), (13.2, 12.8, 1.9, 1.3), (14.8, 14.3, .5, .5)]
        rings = []
        for x, y, half, z in stations:
            c = .35 * min(half, z)
            rings.append([(s * x, y + py, pz) for py, pz in [(half - c, z), (half, z - c), (half, c - z), (half - c, -z), (c - half, -z), (-half, c - z), (-half, z - c), (c - half, z)]])
        bar(obj, rings, OLD_GOLD, RIGHT)
        # Enamel lozenge on both faces of the block.
        jewel(obj, np.array([0, 10.4, 2.4 * s]), (1.5, 2., 1.), RIGHT, s)
        jewel(obj, np.array([0, -13.2, 1.5 * s]), (1.1, 1.3, .7), RIGHT, s)
    bar(obj, [[(r * sin(t), -13.2 + r * cos(t), z) for t in np.linspace(0, TAU, 9)[:-1]] for z, r in ((-1.6, 2.1), (-1.1, 3.1), (1.1, 3.1), (1.6, 2.1))], OLD_GOLD, RIGHT)
    center, axis = SOCKETS['GripR']
    mount(obj, axis, center)


def jewel(obj, center, size, bind, s=1):
    a, b, d = size
    ring = [(0, b), (a, 0), (0, -b), (-a, 0)]
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        cell = np.array([[[x0, y0, 0], [x1, y1, 0]], [[0, 0, s * d], [0, 0, s * d]]]) + center
        facet(obj, cell, CLOTH, bind, 'crystal', center - [0, 0, s * 3.])


def heater(n=384):
    """Outline from the middle of the top edge round, and where its three corners fall."""
    y = np.linspace(19, -31, 200)
    x = 17.6 * np.where(y > 2, 1., np.sqrt(np.clip(1 - (np.maximum(2 - y, 0) / 33.) ** 1.9, 0, 1)))
    top = np.stack([np.linspace(0, 17.6, 60), 19 + 1.6 * (1 - np.linspace(0, 1, 60) ** 2)], 1)
    right = np.vstack([top, np.stack([x, y], 1)[1:]])
    loop = np.vstack([right, (right * [-1, 1])[::-1][1:]])
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(loop, axis=0), axis=1))]
    at = np.linspace(0, run[-1], n + 1)
    corners = [run[59] / run[-1], .5, 1 - run[59] / run[-1]]
    return np.stack([np.interp(at, run, loop[:, i]) for i in (0, 1)], 1), corners


def bend(x, y, lift=0.):
    return vec(x, y, 8.6 + lift - x * x / 62. - y * y / 420.)


def shield(obj):
    handle(obj, -7, 7, LEFT)
    for i in SIDES:
        tube(obj, [(0, i * 6., 0), (0, i * 6., 8.2)], 1.2, OLD_GOLD, LEFT, 'gold')
    outline, corners = heater()
    shrink = np.linspace(1, .06, 120)[:, None]
    x, y = (outline[None, :, i] * shrink for i in (0, 1))
    front = bend(x, y)
    plate(obj, front, LEFT, front - [0, 0, 20.], .9, .45, 2.1, .5, step=1.6, color=CLOTH, trim=OLD_GOLD, creases=corners, closed=True)
    back = bend(x[::8, ::6], y[::8, ::6], -.3)
    surface(obj, back, mix(SOOT, HIDE, np.full(back.shape[:2], .55)), LEFT, 'leather', norm=np.tile([0., 0, -1], (*back.shape[:2], 1)))
    # Steel cross, bent with the board, arms wider at the ends.
    u, v = grid(80, 200)
    k = 2 * u - 1
    for upright in (True, False):
        along = (-26.5 + 43.2 * v) if upright else 15.2 * (2 * v - 1)
        far = abs(along) / (26.5 if upright and along.min() < -20 else 16)
        across = k * (2.5 + 1.5 * np.clip(far, 0, 1) ** 2) if not upright else k * np.where(along > 0, 2.5 + 1.5 * (along / 16.7) ** 2, 2.5 - 1.6 * (along / 26.5) ** 2)
        p = bend(across, along, .55) if upright else bend(along, across + 2.5, .55)
        plate(obj, p, LEFT, p - [0, 0, 20.], .75 + .06 * upright, .3, .75, .18, step=1.3, color=SILVER, creases=(.5,))
    # Boss.
    ring = np.linspace(0, TAU, 9)[:-1] + TAU / 16
    bar(obj, [[(r * sin(t), 2.5 + r * cos(t), z) for t in ring] for z, r in ((8., 5.4), (10., 5.4), (10.8, 4.5))], OLD_GOLD, LEFT)
    jewel(obj, np.array([0, 2.5, 10.7]), (2.7, 3.6, 1.7), LEFT)
    for px, py in ((12.5, 14.5), (-12.5, 14.5), (11.2, -8.), (-11.2, -8.), (0, 0)):
        if px:
            oval(obj, bend(np.array(px), np.array(py), .5), [.8, .8, .7], SHINE, LEFT, 'plate', 10, 6)
    center, axis = SOCKETS['GripL']
    mount(obj, axis, center, front=(.63, .04, .86))

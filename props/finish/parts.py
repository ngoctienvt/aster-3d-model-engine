"""Thin separate pieces: antlers, whiskers, claws. Too slim for remeshing, so each is its own closed tube.

A character lists them as PARTS = [dict(line=[(x, y, z, radius), ...], colours=(base, tip), bones=(...), rough=.4, rings=0)].
Lines with x > 0 are mirrored. All pieces share the skin picture, in strips the skin left empty.
"""
import numpy as np
from field import curve, tube

WIDE, TALL, GAP = 24, 96, 8                    # Strip for one part in the skin picture, and clear space around it, in pixels.


def distance(spec, P):
    """All parts as one distance field, for outline fitting. P must already be mirrored."""
    d = np.full(len(P), 9., np.float32)
    for part in getattr(spec, 'PARTS', ()):
        line = [(*p[:3], max(p[3], .0061)) for p in part['line']]              # Blunt ends: these are not fur points.
        d = np.minimum(d, tube(P, line))
    return d


def count(spec):
    return sum(2 if part['line'][0][0] > 0 else 1 for part in getattr(spec, 'PARTS', ()))


def tubular(line, around, steps):
    """Closed tube: vertices, normals, triangles, and (across, along) picture places per corner."""
    c = curve(line, steps).astype(float)
    way = np.gradient(c[:, :3], axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    side = np.cross(way[0], [0, 0, 1.] if abs(way[0, 2]) < .9 else [0, 1., 0])
    turn = np.arange(around) / around * 2 * np.pi
    v, n = [], []
    for p, d in zip(c, way):                   # The frame is carried along, so the tube never twists.
        side = side - d * (side @ d)
        side /= np.linalg.norm(side)
        ring = np.cos(turn)[:, None] * side + np.sin(turn)[:, None] * np.cross(d, side)
        v.append(p[:3] + ring * p[3])
        n.append(ring)
    k, m = len(c), around
    v, n = np.vstack([*v, c[:1, :3], c[-1:, :3]]), np.vstack([*n, -way[:1], way[-1:]])
    at = np.array([(abs(2 * j / m - 1), i / (k - 1)) for i in range(k) for j in range(m)] + [(.5, 0), (.5, 1)])
    f = []
    for j in range(m):
        q = (j + 1) % m
        f += [(k * m, q, j), (k * m + 1, (k - 1) * m + j, (k - 1) * m + q)]
        for i in range(k - 1):
            a, b, e, g = i * m + j, i * m + q, (i + 1) * m + j, (i + 1) * m + q
            f += [(a, b, g), (a, g, e)]
    f = np.array(f)
    return v, n, f, at[f]


def pieces(spec):
    """Every part on both sides: vertices, normals, triangles, picture places, the part, its side (.L, .R or none)."""
    for part in getattr(spec, 'PARTS', ()):
        v, n, f, at = tubular(part['line'], part.get('around', 8), part.get('steps', 4))
        if part['line'][0][0] > 0:
            yield v, n, f, at, part, '.L'
            flip = np.array([-1, 1, 1])
            yield v * flip, n * flip, f[:, ::-1], at[:, ::-1], part, '.R'
        else:
            yield v, n, f, at, part, ''


def free_strip(used, wide=WIDE, tall=TALL, gap=GAP):
    """Lowest empty rectangle in the picture; marks it as used."""
    w, h = wide + 2 * gap, tall + 2 * gap
    total = np.pad(used.astype(np.int64).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    full = total[h:, w:] - total[:-h, w:] - total[h:, :-w] + total[:-h, :-w]
    spots = np.argwhere(full == 0)
    if not len(spots):
        raise SystemExit('No empty room left in the skin picture for a separate part')
    y, x = spots[0]
    used[y:y + h, x:x + w] = True
    return x, y


def paint(spec, part, maps, corner):
    """Fill a strip: base colour to tip colour with optional growth rings, a flat normal, one roughness."""
    x, y = corner
    box = np.s_[y:y + TALL + 2 * GAP, x:x + WIDE + 2 * GAP]
    t = np.clip((np.arange(TALL + 2 * GAP) - GAP + .5) / TALL, 0, 1)[:, None, None]
    a, b = (spec.COLORS[c] for c in part['colours'])
    k = np.clip((t - .10) / .55, 0, 1)
    ring = .5 + .5 * np.cos(2 * np.pi * t * part.get('rings', 0)) if part.get('rings') else np.zeros_like(t)
    colour, normal, orm = maps
    colour[box] = (a * (1 - k) + b * k) * (1 - .16 * ring**6)
    normal[box] = (.5, .5, 1.)
    orm[box] = (1., part.get('rough', .4), 0.)


def place(at, corner, size):
    """Picture places of a part -> uv of the whole picture. Rows count upwards, as uv does."""
    return (np.array(corner) + GAP + .5 + at * [WIDE - 1, TALL - 1]) / size

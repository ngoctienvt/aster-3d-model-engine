"""Solid armour plates: real edge thickness, bevel, raised border and sunk panel. Every break is a hard edge."""
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from shape import surface, rgb, smooth, unit, oval, vec, sin, cos
from palette import GOLD
from rig import NAMES

SILVER, SHINE, DARK = 'a9afbd', 'f3f2ec', '3a3b49'
OLD_GOLD = 'd9a04e'
CLOTH, DEEP, HIDE = '9c2433', '3a1424', '6b3d25'


def both(a, b, share):
    """A stiff part carried by two bones at a fixed share."""
    def give(p):
        j, w = np.zeros((len(p), 4), np.uint8), np.zeros((len(p), 4), np.float32)
        j[:, 0], j[:, 1] = NAMES.index(a), NAMES.index(b)
        w[:, 0], w[:, 1] = 1 - share, share
        return j, w
    return give


def dome(s, center, radii, a, e):
    x, y, z = center
    return vec(s * (x + radii[0] * cos(e) * cos(a)), y + radii[1] * sin(e), z + radii[2] * cos(e) * sin(a))


def facet(obj, cell, color, bind, mat, away):
    """One flat four-cornered face, turned away from a point."""
    across, up = cell[0, 1] - cell[0, 0], cell[1] - cell[0]
    n = np.cross(across if across @ across > 1e-9 else cell[1, 1] - cell[1, 0], up[0] if up[0] @ up[0] > 1e-9 else up[1])
    if n @ n < 1e-12:
        return
    n = unit(n)
    surface(obj, cell, color, bind, mat, norm=np.tile(n, (2, 2, 1)), flip=bool(n @ (cell.mean((0, 1)) - away) < 0))


def spread(length, marks, step):
    """Distances along one direction: the marks from both ends, and even steps between."""
    m = np.array(marks) * min(1., .42 * length / marks[-1])
    n = 2 * max(1, round((length - 2 * m[-1]) / step / 2))       # Even, so a ridge in the middle keeps equal steps.
    inner = np.linspace(m[-1], length - m[-1], n + 1)
    return np.r_[m[:-1], inner, (length - m[:-1])[::-1]], m


def facing(p, away):
    """Unit normals of a grid, turned away from a point or from the matching points of an inner line."""
    n = unit(np.cross(np.gradient(p, axis=1), np.gradient(p, axis=0)) + 1e-12)
    return (n, False) if (n * (p - away)).sum(-1).mean() > 0 else (-n, True)


def plate(obj, p, bind, away, thick=.7, bevel=.35, border=1.3, sunk=.28, step=1.5, color=SILVER, trim=None,
          creases=(), rivets=0, closed=False, mat='plate'):
    """`p` is the inner face as a dense (rows, columns) grid in centimetres. `creases` are column fractions of sharp ridges.
    `trim` paints the raised border in gold. `rivets` is the spacing of studs on the border, 0 for none.
    `closed` is a ring: its two ends meet, so they carry no border."""
    p = np.asarray(p, float)
    h, w = p.shape[:2]
    n = facing(p, away)[0]
    tall = np.linalg.norm(np.diff(p, axis=0), axis=2).sum(0).mean()
    wide = np.linalg.norm(np.diff(p, axis=1), axis=2).sum(1).mean()
    marks = [0., bevel, border, border + sunk]
    rows, rm = spread(tall, marks, step)
    cols, cm = spread(wide, marks, step)
    if closed:
        cols, cm = np.linspace(0, wide, max(8, round(wide / step)) + 1), np.zeros(1)
    ridge = [np.argmin(abs(cols - f * wide)) for f in creases]
    for k, f in zip(ridge, creases):
        cols[k] = f * wide
    look = [RegularGridInterpolator((np.linspace(0, 1, h), np.linspace(0, 1, w)), a) for a in (p, n)]
    # The first and last line are doubled: the wall that shows the thickness.
    r = np.r_[rows[0], rows, rows[-1]]
    c = cols if closed else np.r_[cols[0], cols, cols[-1]]
    at = np.stack(np.meshgrid(r / tall, c / wide, indexing='ij'), -1).clip(0, 1)
    base, out = look[0](at), unit(look[1](at))
    dr = np.minimum(r, tall - r) / rm[-1]
    dc = np.full(len(c), np.inf) if closed else np.minimum(c, wide - c) / cm[-1]
    d = np.minimum(dr[:, None], dc[None]) * marks[-1]
    lift = np.interp(d, marks, [thick * .45, thick, thick, thick - sunk])
    lift[[0, -1]] = -.25
    if not closed:
        lift[:, [0, -1]] = -.25
    q = base + out * lift[..., None]
    fall = .74 + .34 * smooth(r / tall * (1 if q[-1, :, 1].mean() > q[0, :, 1].mean() else -1) + (0 if q[-1, :, 1].mean() > q[0, :, 1].mean() else 1))

    def lines(k, extra):
        return sorted({0, 1, 2, 3, 4, k - 5, k - 4, k - 3, k - 2, k - 1, *extra})

    rl = lines(len(r), [])
    cl = sorted({0, len(c) - 1, *ridge}) if closed else lines(len(c), [k + 1 for k in ridge])
    for i0, i1 in zip(rl, rl[1:]):
        for j0, j1 in zip(cl, cl[1:]):
            if not closed and i0 in (0, len(r) - 2) and j0 in (0, len(c) - 2):
                continue                         # Two walls meet here in a line, there is no face.
            cell = q[i0:i1 + 1, j0:j1 + 1]
            if min(np.linalg.norm(np.ptp(cell, axis=0), axis=1).max(), np.linalg.norm(np.ptp(cell, axis=1), axis=1).max()) < 1e-4:
                continue
            ring = min(i0, len(r) - 1 - i1) if closed else min(i0, j0, len(r) - 1 - i1, len(c) - 1 - j1)
            tint, kind = [(DARK, mat), (SHINE, mat), (trim or color, 'gold' if trim else mat), (DARK, mat)][ring] if ring < 4 else (color, mat)
            if ring == 1 and trim:
                tint, kind = trim, 'gold'
            m = out[i0:i1 + 1, j0:j1 + 1]
            norm = unit(np.cross(np.gradient(cell, axis=1), np.gradient(cell, axis=0)) + m * 1e-9)
            turn = (norm * m).sum(-1).mean() < 0 if ring else (norm * (cell - q[2:-2, 2:-2].mean((0, 1)))).sum(-1).mean() < 0
            # Painted fall-off: the lower end of every plate is darker, so stacked plates stay apart from afar.
            tone = np.broadcast_to(fall[i0:i1 + 1, None], cell.shape[:2])[..., None] if ring > 2 else 1.
            surface(obj, cell, np.broadcast_to(rgb(tint) * tone, cell.shape), bind, kind, norm=norm, flip=bool(turn))
    if rivets:
        middle = (bevel + border) / 2 / marks[-1]
        for side in (0, 1):
            line = np.stack([np.full(60, abs(side - middle * rm[-1] / tall)), np.linspace(.06, .94, 60)], -1)
            pts, up = look[0](line), look[1](line)
            run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
            for x in np.linspace(0, run[-1], max(2, round(run[-1] / rivets))):
                k = np.argmin(abs(run - x))
                oval(obj, pts[k] + unit(up[k]) * thick, [.36, .36, .36], GOLD if not trim else SHINE, bind, 'gold' if not trim else mat, 7, 4)
    return q[2:-2, 2:-2]

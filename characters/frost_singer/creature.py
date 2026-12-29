"""Frost Singer (Kẻ Hát Sương): parted choir coat over a dark robe, engraved frost mantle, broken halo, bell lantern."""
from __future__ import annotations
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / 'props' / 'creature')]

import motion_frost_singer as motion
from anime_textures import TILES
from glb_exporter import export_glb
from kit_carved import Carved, unit
from kit_frost import _closed_loft_uv, hem_weights, limb_weights, spine_weights

NAME = 'frost_singer'
OUT = ROOT / 'props' / 'out' / NAME / 'next'

SOCKETS = [
    ('glint', 'hand.R', [0.0, 0.62, 0.0]),
    ('cast',  'hand.R', [0.0, 0.62, 0.0]),
    ('halo',  'halo',   [0.0, 0.06, 0.0]),
]
ATTACHMENTS = {
    'halo': ('halo', True),
}


def around(rx, rz, y, a, zc=0.):
    return np.array([np.sin(a) * rx, y, zc + np.cos(a) * rz])


def sculpt() -> dict[str, list[tuple]]:
    g = Carved(('body', 'ice', 'halo'))
    skirt_w = hem_weights(0.04, 1.08, 'hips', 'robe_f', 'robe_b')
    torso_w = spine_weights([('hips', 0.96), ('spine', 1.14), ('chest', 1.34)])
    ROBE, MANTLE, ICE = TILES['cloth_robe'], TILES['ice_mantle'], TILES['ice_crystal']
    PLATE, TRIM, GLOW, DARK, VIS = TILES['basalt_plate'], TILES['basalt_trim'], TILES['glow_crystal'], TILES['leather_dark'], TILES['stone_visage']
    F = (0, 0, 1)
    pi = np.pi

    # 1. Under-robe spreading on the floor, and the long coat over it, open in front
    def cone(y0, y1, r0, r1, folds, amp, hem=.0, back=.02):
        def f(u, v, a0=0., a1=2 * pi):
            a = a0 + (a1 - a0) * u
            w = 1 - v
            r = (r1[0] + (r0[0] - r1[0]) * w ** 1.15, r1[1] + (r0[1] - r1[1]) * w ** 1.15)
            k = 1 + amp * w ** 1.2 * np.cos(folds * a)
            return around(r[0] * k, r[1] * k, y0 + (y1 - y0) * v + hem * np.cos(folds * a) * w ** 6, a, -back * w)
        return f
    under = cone(.012, .62, (.375, .325), (.215, .185), 9, .065, .012)
    g.sheet(skirt_w, lambda u, v: under(u, v, pi, 3 * pi), 36, 5, .02, ROBE, uv=lambda u, v: (1 - abs(2 * u - 1), v * .55), crease=70)
    coat = cone(.215, 1.10, (.345, .285), (.142, .128), 8, .045, .010)
    g.sheet(skirt_w, lambda u, v: coat(u, v, .30 - .06 * v, 2 * pi - .30 + .06 * v), 36, 9, .02, ROBE, uv=lambda u, v: (1 - abs(2 * u - 1), .08 + v * .92), crease=70)
    g.loft(torso_w, [(0, .60, .0, .205, .175, .19), (0, 1.00, .0, .148, .128, .13), (0, 1.15, .0, .142, .122, .12), (0, 1.32, .0, .168, .128, .13), (0, 1.46, -.005, .165, .105, .115), (0, 1.55, -.01, .09, .08, .08)],
           tile=ROBE, n=20, steps=2, crease=70)
    # the coat's grey facing, and the band its crystals hang from
    facing = cone(.205, 1.34, (.357, .297), (.130, .138), 8, .045, .010)
    for s in (-1, 1):
        lo, hi = (.25, .43) if s > 0 else (2 * pi - .43, 2 * pi - .25)
        g.sheet(skirt_w, lambda u, v, lo=lo, hi=hi: facing(u, v, lo, hi), 3, 12, .014, TRIM, uv=lambda u, v: (.05 + .6 * min(u, 1 - u), .35 + .3 * v), crease=60)
    band = cone(.215, 1.10, (.356, .296), (.153, .139), 8, .045, .010)
    g.sheet(skirt_w, lambda u, v: band(u, .015 + .055 * v, .30, 2 * pi - .30), 36, 1, .014, TRIM, uv=lambda u, v: (.05, .5 + .4 * v), crease=60)
    for k in range(9):  # great crystals, small ones between
        a = .37 + (2 * pi - .74) * k / 8
        at = band(a / (2 * pi), .06)
        out = unit((at[0], 0, at[2]))
        g.gem(skirt_w, at + out * .014, unit(np.array([0, 1, 0]) - out * .22), .27, .135, .046, ICE, sides=6, flat=.75, belt=.2)
        if k < 8:
            a += (2 * pi - .74) / 16
            at = band(a / (2 * pi), .075)
            out = unit((at[0], 0, at[2]))
            g.gem(skirt_w, at + out * .010, unit(np.array([0, 1, 0]) - out * .22), .105, .055, .020, ICE, sides=5, flat=.75)

    # 2. Frost mantle: engraved cape and a short collar cape, both parted at the breast over a dark pendant
    for y0, y1, r0, r1, gap, dip, t in ((1.185, 1.50, (.405, .255), (.190, .135), .27, .055, .018), (1.360, 1.555, (.300, .208), (.118, .108), .10, .045, .020)):
        def cape(u, v, y0=y0, y1=y1, r0=r0, r1=r1, gap=gap, dip=dip):
            a = gap + (2 * pi - 2 * gap) * u
            w = (1 - v) ** .62
            point = dip * (np.exp(-((a - pi) / .55) ** 2) + .9 * np.exp(-((a - gap) / .30) ** 2) + .9 * np.exp(-((a - 2 * pi + gap) / .30) ** 2))
            k = 1 + .028 * (1 - v) * np.cos(7 * a)
            return around((r1[0] + (r0[0] - r1[0]) * w) * k, (r1[1] + (r0[1] - r1[1]) * w) * k, y0 + (y1 - y0) * v - point * (1 - v) ** 2, a, -.012)
        g.sheet('chest', cape, 40, 6, t, MANTLE, 'ice', uv=lambda u, v: (1 - abs(2 * u - 1), v), crease=60)
    g.slab('chest', [(0, 1.485, 0), (.040, 1.44, 0), (.030, 1.36, 0), (0, 1.27, 0), (-.030, 1.36, 0), (-.040, 1.44, 0)], F, .012, PLATE, crown=.016, sink=.02)

    # 3. Cowl: a deep hood drawn to a point behind, black inside; carved half mask and two lit eyes
    g.loft('head', [(0, 1.50, .0, .085, .075, .08), (0, 1.60, .0, .108, .100, .10), (0, 1.70, -.005, .110, .095, .10), (0, 1.785, -.02, .060, .05, .06)], tile=DARK, n=16, steps=2)
    def hood(u, v):
        h = [(.00, .152, .150, .60, -.010), (.18, .176, .172, .70, -.012), (.42, .180, .180, .74, -.018), (.66, .152, .168, .62, -.026), (.86, .096, .125, .36, -.040), (1.0, .020, .030, .05, -.055)]
        t = [r[0] for r in h]
        rx, rz, gap, zc = (np.interp(v, t, [r[i] for r in h]) for i in (1, 2, 3, 4))
        a = gap + (2 * pi - 2 * gap) * u
        behind = np.exp(-((a - pi) / .55) ** 2)
        edge = np.exp(-(min(a - gap, 2 * pi - gap - a) / .20) ** 2)
        p = around(rx, rz * (1 + .07 * edge), 1.475 + .375 * v, a, zc)
        return p + np.array([0, .035 * v * edge - .02 * behind * v, -.075 * behind * v ** 2.2 + .018 * edge])
    g.sheet('head', hood, 28, 12, .022, ROBE, uv=lambda u, v: (1 - abs(2 * u - 1), .12 + .85 * v), crease=60)
    rim = [hood(0, v) for v in np.linspace(0, 1, 9)]
    for mirror in (1, -1):
        g.tube('head', [(p[0] * mirror, p[1], p[2] + .004, .013) for p in rim], tile=TRIM, sides=6, smooth_steps=2)
    for r, y in ((.150, 1.490), (.128, 1.525)):  # folds of cloth at the throat
        g.tube('neck', [(np.sin(a) * r, y - .035 * np.cos(a), np.cos(a) * r * .88, .026) for a in np.linspace(-pi, pi, 19)], tile=ROBE, sides=6)
    g.fresh()
    g.loft('head', [(0, 1.525, .055, .030, .055, .05), (0, 1.565, .045, .062, .078, .05), (0, 1.625, .035, .080, .078, .05), (0, 1.665, .03, .078, .072, .05)], tile=MANTLE, part='ice', n=14, steps=2, power=1.7, crease=30)
    g.slab('head', [(0, 1.680, 0), (.022, 1.650, 0), (.062, 1.655, 0), (.066, 1.605, 0), (.034, 1.548, 0), (0, 1.520, 0), (-.034, 1.548, 0), (-.066, 1.605, 0), (-.062, 1.655, 0), (-.022, 1.650, 0)], F, .008, ICE, 'ice', crown=.020, bevel=.18, ridge=(.05, .8))
    for s in (-1, 1):
        g.crack('head', [(s * .045, 1.625, 0), (s * .038, 1.59, 0), (s * .022, 1.565, 0)], F, .007, DARK, raise_by=.003)
    g.fresh(False)
    for s in (-1, 1):
        g.gem('head', (s * .046, 1.688, .100), (s * .95, .28, -.25), .036, .034, .0145, GLOW, sides=6, flat=.6)

    # 4. Halo of broken ice arcs, five long crystals set between them
    hy, hz, R = 1.765, -.10, .235
    for a0, a1 in ((-28, 2), (14, 42), (56, 80), (100, 124), (138, 166), (178, 208)):
        pts = [(np.cos(t) * R, hy + np.sin(t) * R, hz) for t in np.radians(np.linspace(a0, a1, 7))]
        rings = []
        for p in pts:
            d = unit((p[0], p[1] - hy, 0))
            c = np.array(p)
            rings.append(np.array([c + d * .022, c + (0, 0, .015), c - d * .020, c - (0, 0, .015)]))
        faces, uvs = _closed_loft_uv(rings)
        g.add_faces('halo', 'halo', ICE, faces, uvs, 20)
    for deg, up, r in ((90, .125, .030), (48, .095, .024), (132, .095, .024), (8, .115, .024), (172, .115, .024)):
        d = np.array([np.cos(np.radians(deg)), np.sin(np.radians(deg)), 0])
        g.gem('halo', np.array([0, hy, hz]) + d * (R + .01), d, up, .085, r, ICE, 'halo', sides=6, flat=.7)

    # 5. Bell sleeves, open at the wrist and hanging to a point; pale hands
    for s in (-1, 1):
        q = '.L' if s > 0 else '.R'
        aw = limb_weights('arm' + q, 'fore' + q, 1.22, .09)
        w = np.array([s * (.455 if s < 0 else .435), 1.045, .125])
        path = np.array([(s * .12, 1.42, -.005), (s * .24, 1.345, .005), (s * .335, 1.23, .045), w - (w - (s * .335, 1.23, .045)) * .12])
        radius = (.052, .066, .082, .096)
        def sleeve(u, v, s=s, path=path, radius=radius):
            t = v * 3
            i = min(int(t), 2)
            c = path[i] + (path[i + 1] - path[i]) * (t - i)
            r = radius[i] + (radius[i + 1] - radius[i]) * (t - i)
            d = unit(path[i + 1] - path[i]) if v < .99 else unit(path[3] - path[2])
            side = unit(np.cross(d, (0, 1, 0)))
            top = unit(np.cross(side, d))
            a = 2 * pi * u * -1
            down = max(0, -np.cos(a)) ** 2.2
            open_ = max(0, (v - .45) / .55) ** 1.3
            return c + side * np.sin(a) * r * (1 - .35 * open_ * down) + top * np.cos(a) * r + np.array([s * .01, -.21, -.055]) * down * open_
        g.sheet(aw, sleeve, 18, 9, .014, ROBE, uv=lambda u, v: (1 - abs(2 * u - 1), 1 - v), crease=70)
        lip = [sleeve(u, 1.0) for u in np.linspace(0, 1, 19)]
        g.tube('fore' + q, [(*p, .011) for p in lip], tile=TRIM, sides=5)
        g.tube(aw, [(s * .32, 1.24, .04, .040), (*(w - unit(w - path[2]) * .02), .031)], tile=DARK, sides=8)
        way = np.array([0, -.35, .94]) if s < 0 else np.array([.45, .15, .88])
        g.sculpted_hand('hand' + q, w, way, side=s, scale=.92, tile=ICE, part='ice', grip=.95 if s < 0 else .22)

    # 6. Bell-lantern staff
    sx, sz, H = -.46, .20, 'hand.R'
    g.tube(H, [(sx, .20, sz, .013), (sx, .80, sz, .013), (sx, 1.24, sz, .014)], tile=PLATE, sides=8)
    g.gem(H, (sx, .27, sz), (0, 1, 0), .07, .06, .024, TRIM, 'body', sides=6)
    g.gem(H, (sx, .15, sz), (0, 1, 0), .06, .13, .024, ICE, sides=6)
    g.gem(H, (sx, 1.36, sz), (0, 1, 0), .11, .13, .032, ICE, sides=6)
    for y, r, h in ((1.255, .023, .018), (1.445, .026, .018)):
        g.loft(H, [(sx, y - h, sz, r * .8, r * .8, r * .8), (sx, y, sz, r, r, r), (sx, y + h, sz, r * .8, r * .8, r * .8)], tile=TRIM, n=8, crease=25)
    g.loft(H, [(sx, 1.455, sz, .020, .020, .020), (sx, 1.50, sz, .066, .066, .066), (sx, 1.525, sz, .084, .084, .084), (sx, 1.542, sz, .076, .076, .076)], tile=TRIM, n=6, crease=20)
    for k in range(6):
        d = np.array([np.sin(k * pi / 3 + pi / 6), 0, np.cos(k * pi / 3 + pi / 6)])
        n = np.array([np.sin((k + 1) * pi / 3 + pi / 6), 0, np.cos((k + 1) * pi / 3 + pi / 6)])
        c = np.array([sx, 0, sz])
        up = lambda y: np.array([0, y, 0])
        g.bar(H, c + d * .070 + up(1.53), c + d * .070 + up(1.705), .0068, TRIM, sides=5)
        g.gem(H, c + d * .072 + up(1.715), (0, 1, 0), .055, .02, .010, ICE, sides=4)
        g.tube(H, [(*(c + d * .070 + up(1.70)), .0065), (*(c + d * .062 + up(1.76)), .0065), (*(c + d * .034 + up(1.815)), .006), (*(c + up(1.845)), .005)], tile=TRIM, sides=5, smooth_steps=2)
        apex = (d + n) * .5 * .068 + up(1.755)
        g.bar(H, c + d * .070 + up(1.69), c + apex, .005, TRIM, sides=4)
        g.bar(H, c + n * .070 + up(1.69), c + apex, .005, TRIM, sides=4)
    g.gem(H, (sx, 1.865, sz), (0, 1, 0), .105, .03, .018, ICE, sides=6)
    g.gem(H, (sx, 1.62, sz), (0, 1, 0), .085, .075, .036, GLOW, sides=6)
    for s in (-1, 1):
        g.loft('foot' + ('.L' if s > 0 else '.R'), [(s * .10, .035, -.05, .035, .03, .035), (s * .10, .035, .08, .036, .025, .035), (s * .10, .03, .14, .015, .012, .02)], tile=DARK, axis='z', n=8)
    return g.parts


def build(out_dir: Path = OUT) -> Path:
    return export_glb(
        NAME,
        sculpt(),
        Path(out_dir) / 'game',
        motion.REST,
        motion,
        tex_size=1024,
        sockets=SOCKETS,
        attachments=ATTACHMENTS,
        ice_parts={'ice', 'halo'},
        has_metal=False,
    )


if __name__ == '__main__':
    build()

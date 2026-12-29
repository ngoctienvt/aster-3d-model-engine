"""Frost Cantor (Ca Trưởng Sương): gaunt choirmaster in parted vestments, glacier mitre, a broken bronze organ on the back."""
from __future__ import annotations
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / 'props' / 'creature')]

import motion_frost_cantor as motion
from anime_textures import TILES
from glb_exporter import export_glb
from kit_carved import Carved, unit
from kit_frost import _closed_loft_uv, hem_weights, limb_weights, spine_weights

NAME = 'frost_cantor'
OUT = ROOT / 'props' / 'out' / NAME / 'next'

SOCKETS = [
    ('glint',     'hand.R', [0.0, 1.18, 0.0]),
    ('staff_tip', 'hand.R', [0.0, 1.48, 0.0]),
    ('organ',     'organ',  [0.0, 0.45, 0.0]),
]


# Places on the front view of design.jpg, as (x, y) in metres
def P(px: float, py: float) -> tuple[float, float]:
    return (px - 317) / 198.6, (757 - py) / 198.6


def around(rx, rz, y, a, zc=0.):
    return np.array([np.sin(a) * rx, y, zc + np.cos(a) * rz])


def sculpt() -> dict[str, list[tuple]]:
    g = Carved(('body', 'ice'))
    skirt_w = hem_weights(0.14, 1.62, 'hips', 'robe_f', 'robe_b')
    torso_w = spine_weights([('hips', 1.54), ('spine', 1.88), ('chest', 2.24)])
    ROBE, STOLE, SLEEVE, MANTLE = TILES['cloth_robe'], TILES['cloth_stole'], TILES['cloth_dark'], TILES['ice_mantle']
    PLATE, TRIM, BRONZE, VIS = TILES['basalt_plate'], TILES['basalt_trim'], TILES['bronze_ornate'], TILES['stone_visage']
    ICE, GLOW, SEAM, DARK = TILES['ice_crystal'], TILES['glow_crystal'], TILES['glow_seam'], TILES['leather_dark']
    F, B, UP, pi = (0, 0, 1), (0, 0, -1), np.array([0., 1, 0]), np.pi
    cos, sin = np.cos, np.sin

    def both(px):
        return [(*P(*p), 0) for p in px + [(634 - x, y) for x, y in reversed(px) if abs(x - 317) > .5]]

    # 1. Legs in plate, seen where the vestments part
    for s in (-1, 1):
        q = '.L' if s > 0 else '.R'
        thigh, shin, foot = 'thigh' + q, 'shin' + q, 'foot' + q
        g.fresh()
        g.tube(limb_weights(thigh, shin, .78, .12), [(s * .15, 1.50, 0, .12), (s * .18, 1.14, .02, .105), (s * .19, .78, .03, .085), (s * .19, .42, .025, .080), (s * .19, .12, .03, .062)], tile=DARK, sides=12, smooth_steps=2)
        g.loft(shin, [(s * .19, .15, .03, .068, .070, .070), (s * .19, .30, .025, .078, .080, .088), (s * .19, .52, .02, .100, .098, .112), (s * .19, .70, .025, .092, .096, .09)], tile=VIS, n=14, steps=2, power=1.8, crease=40)
        g.slab(shin, [(s * .12, .67, 0), (s * .19, .62, 0), (s * .26, .67, 0), (s * .272, .52, 0), (s * .235, .28, 0), (s * .24, .16, 0), (s * .19, .13, 0), (s * .14, .16, 0), (s * .145, .28, 0), (s * .108, .52, 0)], (s * .1, 0, 1), .018, PLATE, crown=.030, ridge=(.04, .86))
        g.slab(shin, [(s * .19, .95, 0), (s * .262, .87, 0), (s * .262, .77, 0), (s * .19, .64, 0), (s * .118, .77, 0), (s * .118, .87, 0)], (s * .1, .05, 1), .032, TRIM, crown=.045, bevel=.25, ridge=(.08, .5), stiff=.4)
        g.loft(foot, [(s * .19, .075, -.105, .045, .05, .07), (s * .19, .085, -.06, .070, .095, .08), (s * .192, .08, .03, .078, .085, .075), (s * .195, .06, .13, .076, .056, .056), (s * .20, .044, .22, .055, .034, .040), (s * .205, .034, .32, .010, .012, .028)], tile=VIS, axis='z', n=14, steps=2, power=1.8, crease=40)
        for z0, z1, w in ((.02, .11, .070), (.10, .19, .064)):
            g.slab(foot, [(s * .194 - w, .3, z0), (s * .194 + w, .3, z0), (s * .194 + w * .9, .3, z1), (s * .194, .3, z1 + .03), (s * .194 - w * .9, .3, z1)], (0, 1, .25), .012, TRIM, crown=.010, bevel=.24, up=F)
    g.fresh(False)

    # 2. Vestments: a torn under-skirt, a pointed over-skirt, plate tassets at the hip; all open in front
    def flare(y0, y1, r0, r1, folds, amp, point, tears=0.):
        def f(u, v, a0, a1, up=0.):
            a, w = a0 + (a1 - a0) * u, 1 - v
            k = 1 + amp * w ** 1.2 * cos(folds * a) + up
            hem = point * (1 - abs(((a * folds / 2 / pi) % 1) * 2 - 1)) + tears * sin(17.3 * a) * sin(5.1 * a + 1)
            return around((r1[0] + (r0[0] - r1[0]) * w ** 1.2) * k, (r1[1] + (r0[1] - r1[1]) * w ** 1.2) * k, y0 + (y1 - y0) * v - hem * w ** 3, a, -.05 * w)
        return f
    cloth = lambda lo, hi: (lambda u, v: (1 - abs(2 * u - 1), lo + (hi - lo) * v))
    under = flare(.36, 1.56, (.60, .47), (.225, .19), 10, .060, .10, .05)
    g.sheet(skirt_w, lambda u, v: under(u, v, .34 - .14 * v, 2 * pi - .34 + .14 * v), 60, 12, .022, ROBE, uv=cloth(0, .9), crease=70)
    over = flare(.98, 1.60, (.445, .365), (.235, .20), 6, .045, .20)
    g.sheet(skirt_w, lambda u, v: over(u, v, .52 - .12 * v, 2 * pi - .52 + .12 * v), 54, 8, .022, ROBE, uv=cloth(0, .9), crease=70)
    for s in (-1, 1):  # paler facing down both front edges
        for f, w0, w1, y1 in ((under, .34, .14, 1), (over, .52, .12, 1)):
            lo = lambda u, v, w0=w0, w1=w1: (w0 - w1 * v - .02) + .085 * u
            g.sheet(skirt_w, (lambda u, v, f=f, lo=lo: f(0, v, lo(u, v), 0, .025)) if s > 0 else (lambda u, v, f=f, lo=lo: f(0, v, 2 * pi - lo(1 - u, v), 0, .025)), 2, 10, .014, TRIM, uv=lambda u, v: (.06 + .5 * min(u, 1 - u), .4 + .3 * v), crease=60)
        for a0, a1, y0, y1, r0, r1 in ((40, 92, 1.10, 1.60, .355, .262), (86, 138, 1.06, 1.60, .360, .266)):
            lo, hi = sorted((s * np.radians(a0), s * np.radians(a1)))
            def tasset(u, v, lo=lo, hi=hi, y0=y0, y1=y1, r0=r0, r1=r1):
                a, w = lo + (hi - lo) * u, 1 - v
                tip = 1 - abs(2 * u - 1)
                r = r1 + (r0 - r1) * w + .020 * tip * (1 - abs(2 * v - 1))
                return around(r, r * .84, y0 + (y1 - y0) * v - .13 * tip * w, a)
            g.sheet('hips', tasset, 8, 5, .024, PLATE, uv=lambda u, v: (min(1, 4 * min(u, 1 - u, .5 * v + .02, .6 - .5 * v)), v), crease=30)
    # tabard in front and behind, down to a point
    for s, w1, end in ((1, .125, .36), (-1, .17, .62)):
        def tabard(u, v, s=s, w1=w1, end=end):
            w, x = 1 - v, (2 * u - 1)
            half = (.095 + (w1 - .095) * w) * (1 if w < .80 else 1 - (w - .80) / .20 * .97)
            z = (.232 + .20 * w ** 1.1 + .018 * (1 - x * x)) if s > 0 else -(.232 + .22 * w ** 1.1 + .018 * (1 - x * x))
            return np.array([x * half * s, 1.58 + (end - 1.58) * w, z])
        g.sheet(skirt_w, tabard, 6, 12, .018, PLATE, uv=lambda u, v: (min(1, 2.6 * min(u, 1 - u) + .01), v), crease=60)
    for s in (-1, 1):
        g.crack(skirt_w, [(s * .035, 1.48, 0), (s * .060, 1.30, 0), (s * .030, 1.12, 0), (s * .058, .95, 0), (s * .035, .74, 0)], F, .020, SEAM)

    # 3. Trunk: fluted cuirass with light running under it, bronze clasps, stoles, frost cape, stone shoulders
    g.loft(torso_w, [(0, 1.50, 0, .215, .18, .18), (0, 1.68, 0, .200, .165, .165), (0, 1.86, 0, .215, .185, .17), (0, 2.08, 0, .270, .225, .19), (0, 2.27, -.01, .285, .205, .19), (0, 2.42, -.02, .21, .13, .15), (0, 2.50, -.02, .11, .09, .10)],
           tile=VIS, n=22, steps=2, power=1.9, crease=45)
    g.slab('chest', both([(317, 300), (345, 290), (358, 318), (346, 345), (330, 356), (317, 372)]), F, .022, PLATE, crown=.034, bevel=.14, ridge=(.05, .85))
    g.slab('spine', both([(317, 366), (336, 352), (347, 358), (342, 386), (317, 402)]), F, .016, TRIM, crown=.022, bevel=.2, ridge=(.05, .6))
    for s in (-1, 1):
        g.crack('chest', [(s * x, y, 0) for x, y in ((.045, 2.26), (.09, 2.18), (.06, 2.10), (.115, 2.02), (.07, 1.95))], F, .020, SEAM)
        g.crack('chest', [(s * x, y, 0) for x, y in ((.09, 2.18), (.14, 2.20), (.17, 2.27))], F, .015, SEAM)
        g.crack('spine', [(s * x, y, 0) for x, y in ((.05, 1.93), (.095, 1.87), (.06, 1.79))], F, .015, SEAM)
    g.sheet('hips', lambda u, v: around(.226 + .012 * sin(pi * v), .196 + .012 * sin(pi * v), 1.60 + .10 * v, u * 2 * pi), 26, 2, .026, BRONZE, uv=lambda u, v: (.2 + .5 * v, .3 + .5 * v), crease=60)
    g.slab('hips', both([(317, 380), (328, 394), (350, 392), (344, 408), (328, 412), (317, 440)]), F, .030, BRONZE, crown=.020, bevel=.25, ridge=(.2, .4), stiff=.6)
    g.gem('hips', (0, 1.755, .262), UP, .070, .070, .034, GLOW, sides=4, flat=.7)

    def cape(u, v):
        a, w = .42 + (2 * pi - .84) * u, (1 - v) ** .60
        dip = .10 * np.exp(-((a - pi) / .45) ** 2) + .05 * np.exp(-((a - .42) / .3) ** 2) + .05 * np.exp(-((a - 2 * pi + .42) / .3) ** 2)
        k = 1 + .025 * (1 - v) * cos(9 * a)
        return around((.20 + .36 * w) * k, (.17 + .185 * w) * k, 2.03 + .45 * v - dip * (1 - v) ** 2, a, -.02)
    g.sheet('chest', cape, 48, 8, .024, MANTLE, 'ice', uv=lambda u, v: (1 - abs(2 * u - 1), v), crease=60)
    for s in (-1, 1):  # pointed stone shoulder yoke with a lit seam
        g.slab('chest', [(s * .06, 2.44, .10), (s * .20, 2.47, .13), (s * .47, 2.53, -.02), (s * .39, 2.36, -.16), (s * .16, 2.40, -.20), (s * .06, 2.42, -.17)], (s * .28, 1, .12), .026, PLATE, crown=.030, bevel=.2, ridge=(.55, .2), sink=.05, stiff=.45, up=F)
        g.crack('chest', [(s * x, 3, z) for x, z in ((.12, .10), (.20, .05), (.27, .09), (.36, .02))], (s * .28, 1, .12), .018, SEAM)
        g.slab('chest', [(s * .015, 2.44, 0), (s * .11, 2.47, 0), (s * .15, 2.40, 0), (s * .12, 2.24, 0), (s * .06, 2.20, 0)], (s * .1, .1, 1), .020, PLATE, crown=.018, sink=.03, stiff=.3)
    g.sheet('neck', lambda u, v: around(.150 - .022 * v, .140 - .018 * v, 2.42 + .13 * v + .05 * v * -cos(.30 + (2 * pi - .6) * u), .30 + (2 * pi - .6) * u, -.01), 24, 3, .020, PLATE, uv=lambda u, v: (1 - v * .95, v), crease=50)
    for s in (-1, 1):
        def stole(u, v, s=s):
            w, x = 1 - v, 2 * u - 1
            y = 2.40 - 1.42 * w
            half = .070 * (1 if w < .90 else 1 - (w - .90) / .10 * .95)
            z = np.interp(y, [.98, 1.40, 1.66, 1.90, 2.12, 2.30, 2.40], [.450, .325, .262, .250, .268, .245, .200])
            return np.array([s * (.150 + .055 * w) + x * half, y, z + .012 * (1 - x * x)])
        g.sheet(skirt_w, stole, 6, 16, .014, STOLE, 'ice', uv=lambda u, v: (u, v), crease=70)
        g.slab('chest', [(s * .15 + dx, 2.33 + dy, 0) for dx, dy in ((0, .075), (.062, 0), (0, -.075), (-.062, 0))], F, .020, BRONZE, crown=.022, bevel=.3, ridge=(.1, .1), stiff=1)
    g.slab('chest', both([(317, 262), (324, 284), (340, 290), (326, 302), (317, 330)]), F, .026, BRONZE, crown=.012, bevel=.25, ridge=(.3, .3), stiff=1)
    g.gem('chest', (0, g.hit((0, 2.33, 0), F)[1], g.hit((0, 2.33, 0), F)[2] + .002), UP, .075, .075, .032, GLOW, sides=4, flat=.7)

    # 4. Head: gaunt carved face under a split glacier mitre
    g.tube('neck', [(0, 2.44, -.01, .085), (0, 2.60, .0, .068)], tile=DARK, sides=12)
    g.loft('head', [(0, 2.560, .062, .030, .040, .06), (0, 2.585, .045, .058, .068, .07), (0, 2.640, .025, .088, .090, .085), (0, 2.700, .010, .108, .100, .110), (0, 2.760, .005, .114, .108, .122), (0, 2.830, .0, .112, .108, .125), (0, 2.90, .0, .085, .08, .10)],
           tile=VIS, n=18, steps=2, power=1.8, crease=34)
    g.fresh(False)
    look = F
    g.slab('head', [(0, 2.805, 0), (.020, 2.755, 0), (.018, 2.715, 0), (.026, 2.690, 0), (0, 2.680, 0), (-.026, 2.690, 0), (-.018, 2.715, 0), (-.020, 2.755, 0)], look, .010, VIS, crown=.034, bevel=.2, ridge=(.05, .8), sink=.02)
    g.slab('head', [(.024, 2.648, 0), (.020, 2.638, 0), (0, 2.634, 0), (-.020, 2.638, 0), (-.024, 2.648, 0), (0, 2.654, 0)], look, .006, DARK, crown=.003, bevel=.3)
    g.slab('head', [(.030, 2.612, 0), (0, 2.575, 0), (-.030, 2.612, 0), (0, 2.625, 0)], look, .008, VIS, crown=.012, bevel=.3)
    for s in (-1, 1):
        side = (s * .45, 0, .9)
        g.slab('head', [(s * .012, 2.768, .1), (s * .040, 2.778, .1), (s * .100, 2.806, .06), (s * .102, 2.780, .06), (s * .050, 2.752, .1)], side, .016, VIS, crown=.010, bevel=.3, ridge=(.6, .2))
        g.slab('head', [(s * .030, 2.712, .1), (s * .075, 2.735, .08), (s * .108, 2.740, .05), (s * .088, 2.680, .06), (s * .046, 2.640, .09), (s * .052, 2.690, .09)], side, .010, VIS, crown=.012, bevel=.3, ridge=(.3, .4))
        g.slab('head', [(s * .022, 2.742, .1), (s * .050, 2.758, .1), (s * .086, 2.768, .08), (s * .066, 2.738, .09), (s * .040, 2.732, .1)], side, .014, GLOW, 'ice', crown=.004, bevel=.3)
    # bronze circlet with lancets, then ice blades rising outward, parted at the middle
    def crown(u, v, r0=.128, r1=.142):
        a = u * 2 * pi
        return around(r0 + (r1 - r0) * v, r0 + .010 + (r1 - r0) * v, 2.815 + .085 * v + .030 * v * abs(cos(5 * a)), a)
    g.sheet('head', crown, 40, 2, .022, BRONZE, uv=lambda u, v: (.25 + .5 * v, .2 + .6 * v), crease=50)
    g.slab('head', [(0, 3.10, 0), (.026, 2.96, 0), (.050, 2.90, 0), (.026, 2.84, 0), (0, 2.775, 0), (-.026, 2.84, 0), (-.050, 2.90, 0), (-.026, 2.96, 0)], F, .018, BRONZE, crown=.024, bevel=.28, ridge=(.08, .7), stiff=1)
    g.gem('head', (0, 2.895, g.hit((0, 2.895, 0), F)[2]), UP, .050, .050, .020, GLOW, sides=4, flat=.7)
    for k in range(11):
        a = (k + .5) * 2 * pi / 11
        d = np.array([sin(a), 0, cos(a)])
        tall = .27 + .11 * abs(sin(a)) ** 2 + .06 * (k % 2)
        root = d * .120 + UP * 2.86
        g.tuft('head', root, d * (.165 + .02 * (k % 2)) + UP * (2.86 + tall), .125, .030, d, ICE, 'ice', lift=.06)
    for s in (-1, 1):  # the split crest: two tall inner leaves
        g.tuft('head', (s * .045, 2.88, .02), (s * .040, 3.37, .03), .125, .06, (s, 0, .4), ICE, 'ice', lift=.05)
        g.tuft('head', (s * .045, 2.88, -.04), (s * .050, 3.30, -.06), .125, .06, (s, 0, -.4), ICE, 'ice', lift=.05)

    # 5. The organ on the back: a scrolled bronze bracket carrying six broken pipes choked with ice
    O = 'organ'
    g.slab(O, both([(317, 262), (330, 278), (352, 268), (372, 250), (376, 272), (352, 296), (336, 304), (317, 328)]), B, .034, BRONZE, crown=.030, bevel=.2, ridge=(.1, .6), stiff=.9, sink=.09)
    for s in (-1, 1):
        rail = lambda t, dy=0.: np.array([s * (.10 + .68 * t), 2.36 + dy + .16 * sin(pi * min(1, t * 1.15)) - .14 * t * t, -.335 - .05 * t])
        for dy, r in ((.055, .024), (-.055, .024)):
            g.tube(O, [(*rail(t, dy), r) for t in np.linspace(0, 1, 9)], tile=BRONZE, sides=7)
        def web(u, v, s=s, rail=rail):
            return rail(u if s < 0 else 1 - u, (v - .5) * .11) + np.array([0, 0, -.012])
        g.sheet(O, web, 10, 1, .024, BRONZE, uv=lambda u, v: (.15, .3 + .4 * v), crease=60)
        for t in (.10, .38, .66, .97):
            c = rail(t, .07)
            g.gem(O, c, UP, .11, .02, .022, BRONZE, 'body', sides=5)
        for k in range(3):  # curled leaf-work under the bracket
            t = .10 + .22 * k
            a0 = rail(t, -.07)
            g.tuft(O, a0, a0 + np.array([s * .13, -.055 + .02 * k, -.02]), .055, .018, B, BRONZE, 'body', sway=.35 * s)
        for x, foot, top, r, lean, jag in ((.365, 2.33, 3.26, .062, 3.0, .09), (.520, 2.36, 3.14, .056, 7.0, .16), (.665, 2.26, 2.93, .052, 11.5, .07)):
            z = -.385 - .02 * (x > .6)
            d = unit((s * sin(np.radians(lean)), cos(np.radians(lean)), 0))
            base = np.array([s * x, foot, z])
            side, back = unit(np.cross(d, F)), np.array([0, 0, 1.])
            def pipe(u, v, base=base, d=d, r=r, side=side, back=back, h=(top - foot), jag=jag):
                a = -u * 2 * pi
                rim = jag * (abs(((u * 2.5) % 1) * 2 - 1) - .45 + .3 * sin(9 * u)) * v ** 8
                return base + d * (h * v + rim) + (side * sin(a) + back * cos(a)) * r
            g.sheet(O, pipe, 16, 5, .014, BRONZE, uv=lambda u, v: (1 - abs(2 * u - 1), v), crease=50)
            rows = [(-.215, .006), (-.17, .030), (-.12, .62 * r), (-.10, r * 1.16), (-.05, r * 1.22), (-.03, r * 1.05), (.02, r * 1.05)]
            ang = np.arange(12) * 2 * pi / 12
            faces, uvs = _closed_loft_uv([base + d * h + np.array([side * cos(t) + back * sin(t) for t in ang]) * k for h, k in rows])
            g.add_faces('body', O, BRONZE, faces, uvs, 30)
            for h, k in ((.13, 1.14), (.17, 1.14), (.62 * (top - foot), 1.12)):
                faces, uvs = _closed_loft_uv([base + d * (h + q) + np.array([side * cos(t) + back * sin(t) for t in ang]) * r * m for q, m in ((-.018, 1.0), (-.010, k), (.010, k), (.018, 1.0))])
                g.add_faces('body', O, BRONZE, faces, uvs, 30)
            # the lip that sounds it: a dark mouth under a raised arch
            m = base + d * .33
            g.slab(O, [m + side * dx + d * dy for dx, dy in ((-r * .72, -.060), (r * .72, -.060), (r * .72, .040), (0, .115), (-r * .72, .040))], F, .012, BRONZE, crown=-.004, bevel=.25, reach=.2)
            g.slab(O, [m + side * dx + d * dy for dx, dy in ((-r * .48, -.036), (r * .48, -.036), (r * .48, .020), (0, .055), (-r * .48, .020))], F, .006, DARK, crown=.002, bevel=.2, reach=.2)
            if jag < .15:
                tip = base + d * (top - foot)
                g.gem(O, tip - d * .02, d, .25 if x < .5 else .20, .16, r * 1.06, ICE, sides=7, belt=.16)
                for k in range(5):
                    t = k * 2 * pi / 5 + x * 7
                    o = side * cos(t) + back * sin(t)
                    g.gem(O, tip + o * r * .75 - d * .02, unit(d + o * .35), .13 + .03 * (k % 2), .06, r * .42, ICE, sides=5)
                    g.gem(O, tip + o * r * 1.0 - d * .06, d, .05, .10 + .035 * (k % 3), r * .24, ICE, sides=5)
            else:
                g.gem(O, base + d * (top - foot - .10), d, .13, .10, r * .7, ICE, sides=6)

    # 6. Arms: ringed sleeves, winged vambraces with a lit seam, long gauntlets, torn ribbons
    for s in (-1, 1):
        q = '.L' if s > 0 else '.R'
        arm, fore, hand, rib = 'arm' + q, 'fore' + q, 'hand' + q, 'ribbon' + q
        wrist = np.array([s * .765, 1.67, .14])
        g.fresh()
        g.tube(limb_weights(arm, fore, 2.02, .12), [(s * .22, 2.36, 0, .085), (s * .42, 2.24, .01, .090), (s * .58, 2.02, .05, .076), (s * .67, 1.85, .095, .066), (*wrist, .046)], tile=VIS, sides=14, smooth_steps=2)
        down = unit(wrist - np.array([s * .58, 2.02, .05]))
        elbow = np.array([s * .58, 2.02, .05])
        L = np.linalg.norm(wrist - elbow)
        across = unit(np.cross(down, F))
        fwd = unit(np.cross(across, down))
        ang = np.arange(12) * 2 * pi / 12
        faces, uvs = _closed_loft_uv([elbow + down * L * t + np.array([across * cos(a) + fwd * sin(a) for a in ang]) * r for t, r in ((.98, .062), (.90, .060), (.55, .076), (.18, .098), (.10, .094))])
        g.add_faces('body', fore, VIS, faces, uvs, 30)
        out = unit(np.array([s * .75, .15, .65]))
        at = lambda t, w: elbow + down * L * t + unit(np.cross(down, out)) * w
        g.slab(fore, [at(-.16, .045), at(.08, .085), at(.45, .070), at(.92, .035), at(1.0, 0), at(.92, -.035), at(.45, -.070), at(.08, -.085), at(-.02, 0)], out, .016, PLATE, crown=.026, bevel=.18, ridge=(.06, .75), up=-down, sink=.02, stiff=.2)
        g.crack(fore, [at(.10, .035), at(.26, .010), at(.40, .030), at(.58, -.005), at(.78, .012)], out, .020, SEAM)
        g.gem(fore, elbow + np.array([s * .03, .01, -.05]), (s * .5, .45, -.75), .15, .06, .055, PLATE, 'body', sides=5)
        g.fresh(False)
        way = np.array([0, -.75, .66]) if s < 0 else np.array([.38, -.78, .48])
        g.sculpted_hand(hand, wrist, way, side=s, scale=1.55, tile=VIS, grip=.95 if s < 0 else .18)
        def ribbon(u, v, s=s):
            w, x = 1 - v, 2 * u - 1
            half = .075 + .085 * w
            mid = np.array([s * (.40 + .30 * w + .05 * sin(3 * w)), 2.32 - 1.42 * w, -.13 - .10 * w - .05 * sin(4 * w)])
            torn = (.20 * abs(((u * 2 + .25) % 1) * 2 - 1) + .22 * (u if s < 0 else 1 - u)) * w ** 6
            return mid + np.array([x * half, torn, .035 * sin(x * 2 + 3 * w)])
        g.sheet(rib, ribbon, 8, 14, .012, SLEEVE, uv=lambda u, v: (u, v), crease=70)

    # 7. Conductor's staff
    sx, sz, H = -.78, .20, 'hand.R'
    rod = lambda rows, tile, n=10, crease=30: g.loft(H, [(sx, y, sz, r, r, r) for y, r in rows], tile=tile, n=n, crease=crease)
    rod([(.55, .021), (1.90, .023)], DARK)
    rod([(.03, .004), (.10, .022), (.20, .034), (.215, .046), (.235, .046), (.25, .032), (.50, .028), (.52, .038), (.55, .038), (.57, .026)], BRONZE)
    rod([(1.88, .026), (1.90, .038), (1.94, .038), (1.96, .030), (2.12, .028), (2.15, .042), (2.19, .042), (2.21, .032), (2.24, .032), (2.27, .050), (2.30, .050), (2.32, .030)], BRONZE)
    for k in range(6):  # an open lantern neck
        d = np.array([sin(k * pi / 3), 0, cos(k * pi / 3)])
        c = np.array([sx, 0, sz])
        g.tube(H, [(*(c + d * .030 + UP * 2.30), .010), (*(c + d * .058 + UP * 2.42), .010), (*(c + d * .064 + UP * 2.49), .011), (*(c + d * .026 + UP * 2.56), .009)], tile=BRONZE, sides=6, smooth_steps=2)
    g.gem(H, (sx, 2.42, sz), UP, .08, .08, .024, GLOW, sides=5)
    rod([(2.54, .030), (2.56, .044), (2.59, .044), (2.62, .026), (2.68, .018)], BRONZE)
    cy, R = 2.89, .205
    rings = []
    for t in np.linspace(0, 2 * pi, 41)[:-1]:
        d, c = np.array([cos(t), sin(t), 0]), np.array([sx, cy, sz])
        rings.append(np.array([c + d * (R + .026), c + d * R + (0, 0, .022), c + d * (R - .024), c + d * R - (0, 0, .022)]))
    faces, uvs = _closed_loft_uv(rings + [rings[0]], cap_start=False, cap_end=False)
    g.add_faces('body', H, BRONZE, faces, np.stack([.3 + .5 * uvs[..., 0], .5 + 0 * uvs[..., 1]], -1), 40)
    for k in range(8):
        d = np.array([cos(k * pi / 4), sin(k * pi / 4), 0])
        g.gem(H, np.array([sx, cy, sz]) + d * (R + .012), d, .13 if k % 2 == 0 else .085, .045, .026, BRONZE, 'body', sides=5, flat=.7)
    g.gem(H, (sx, cy, sz), UP, .125, .125, .062, GLOW, sides=6, flat=.8, belt=.3)
    return g.parts


def build(out_dir: Path = OUT) -> Path:
    return export_glb(
        NAME,
        sculpt(),
        Path(out_dir) / 'game',
        motion.REST,
        motion,
        tex_size=2048,
        sockets=SOCKETS,
        ice_parts={'ice'},
        has_metal=True,
    )


if __name__ == '__main__':
    build()

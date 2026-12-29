"""Cultivation Together — Sect Spirit Core Altar (1x1 tile = 1.5m x 1.5m).

Circular carved stone altar with central glowing jade spirit basin, 3 antique-gold Peak
medallions connected by inlaid gold channels, and low stone perimeter posts.
"""
import math
from recipes.ct_banner import emblem

NAME = 'ct_core'
TEXTURE = 1024
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .035
AO_DISTANCE = .50
AO_STRENGTH = .42
FOOTPRINT = (1, 1)
TILE_SPAN = 1.5


def build(k):
    k.begin('body')
    # Stepped circular stone dais resting cleanly at Z=0 (radius 0.72m -> 1.44m diameter).
    k.lathe([
        (0.73, 0.0), (0.72, 0.10), (0.66, 0.14), (0.64, 0.24),
        (0.32, 0.24), (0.30, 0.12), (0.0, 0.12), (0.0, 0.0),
    ], 'ql_stone', segs_hi=36, segs_lo=16, wobble=.004, closed=True)

    # Outer bronze-gold inlay ring flush on the upper stone deck.
    k.lathe([
        (0.56, 0.238), (0.56, 0.258), (0.52, 0.258), (0.52, 0.238),
    ], 'ql_gold', segs_hi=36, segs_lo=16, closed=True)

    # Central raised jade-gold basin rim.
    k.lathe([
        (0.34, 0.23), (0.33, 0.34), (0.28, 0.36), (0.24, 0.32), (0.24, 0.22),
    ], 'ql_gold', segs_hi=28, segs_lo=12, closed=True)

    # 3 Peak medallions (Thanh Truc, Thien Kiem, Huyen Co) spaced 120 deg apart + inlaid spokes.
    for i in range(3):
        a = math.radians(-90 + i * 120)
        mx, my = 0.50 * math.cos(a), 0.50 * math.sin(a)
        k.lathe([(0.178, 0.235), (0.178, 0.285), (.16, 0.295), (0.0, 0.295)],
                'ql_gold', segs_hi=20, segs_lo=10, center=(mx, my, 0.0), closed=True)
        k.lathe([(.153, .294), (.153, .318)], 'ql_iron', center=(mx, my, 0), segs_lo=18)
        emblem(k, i, (mx, my, .336), .148)
        sx0, sy0 = 0.30 * math.cos(a), 0.30 * math.sin(a)
        sx1, sy1 = 0.40 * math.cos(a), 0.40 * math.sin(a)
        k.tube([(sx0, sy0, 0.255), (sx1, sy1, 0.255)], 0.022, 'ql_gold', segs_hi=10, segs_lo=5)

    # 6 low stone perimeter balustrade posts around the altar edge.
    for i in range(6):
        a = math.radians(i * 60)
        px, py = 0.65 * math.cos(a), 0.65 * math.sin(a)
        k.lathe([(0.068, 0.22), (0.062, 0.42), (0.072, 0.46), (0.045, 0.50), (0.0, 0.51)],
                'ql_stone_dark', segs_hi=16, segs_lo=8, center=(px, py, 0.0), closed=True)

    # Front stone step slab at -Y.
    k.slab((0.0, 0.65, 0.07), (0.42, 0.18, 0.14), 'ql_stone_dark', bevel=.008)

    k.collar((0,0,.135),.674,.017,'ql_stone_dark',24)
    k.lathe([(.244,.288),(.238,.333),(.168,.358),(.0,.369)], 'ql_jade', segs_lo=20)
    k.begin('crystal', mat_name='ct-jade-glow', cull=False,
            solid_mat={'color': (.08, .42, .32, 1.0), 'emission': (0.16, 0.76, 0.58, 1.0),
                       'strength': .14, 'roughness': 0.35})
    k.lathe([(0.0, 0.30), (0.25, 0.30), (0.25, 0.26), (0.0, 0.26)],
            'ql_water', segs_hi=24, segs_lo=12, cap_bot=False, cap_top=False)
    # Floating faceted spirit jade crystal above basin for clear distant silhouette.
    k.lathe([(0.0, 0.41), (0.11, 0.51), (0.135, 0.64), (0.09, 0.75), (0.0, .88)],
            'ql_jade', segs_hi=12, segs_lo=8, cap_bot=False, cap_top=False)

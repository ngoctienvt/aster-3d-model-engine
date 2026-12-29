"""Cultivation Together — Spirit Vein Station / Gate Pedestal (2x2 tiles = 3.0m x 3.0m).

Carved stepped slate-stone formation dais with inlaid antique-gold ring, 4 carved corner
boundary pillars, and a luminous jade spirit-vein seal in the center.
"""
import math
from mathutils import Matrix

NAME = 'ct_gate'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .040
AO_DISTANCE = .50
AO_STRENGTH = .42
FOOTPRINT = (2, 2)
TILE_SPAN = 1.5


def build(k):
    k.begin('body')
    # Stepped square dark-slate pedestal resting at Z=0 (2.90m x 2.90m).
    k.slab((0.0, 0.0, 0.10), (2.90, 2.90, 0.20), 'ql_stone_dark', bevel=.018, wobble=.005)
    k.slab((0.0, 0.0, 0.25), (2.48, 2.48, 0.12), 'ql_stone', bevel=.014, wobble=.004)

    # Inlaid antique-gold formation ring & cardinal spokes.
    k.lathe([(1.06, 0.30), (1.06, 0.35), (0.94, 0.35), (0.94, 0.30)],
            'ql_gold', segs_hi=36, segs_lo=16, closed=True)
    for i in range(4):
        a = i * math.pi / 2
        k.tube([(0.48 * math.cos(a), 0.48 * math.sin(a), 0.33),
                (0.98 * math.cos(a), 0.98 * math.sin(a), 0.33)], 0.036, 'ql_gold', segs_hi=10, segs_lo=5)

    # 4 corner carved boundary pillars with antique gold caps.
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = sx * 1.12, sy * 1.12
            k.slab((px, py, 0.56), (0.28, 0.28, 0.56), 'ql_stone_dark', bevel=.010)
            k.slab((px, py, 0.88), (0.32, 0.32, 0.08), 'ql_gold', bevel=.006)

    # Luminous central jade formation disc.
    k.begin('jade_glow', mat_name='ct-jade-glow', cull=False,
            solid_mat={'color': (0.22, 0.82, 0.76, 1.0), 'emission': (0.12, 0.68, 0.62, 1.0),
                       'strength': 1.15, 'roughness': 0.35})
    k.lathe([(0.0, 0.36), (0.54, 0.36), (0.58, 0.31), (0.0, 0.31)],
            'ql_jade', segs_hi=28, segs_lo=12, cap_bot=False, cap_top=False)

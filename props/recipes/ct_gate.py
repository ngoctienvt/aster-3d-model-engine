"""Cultivation Together — Spirit Vein Station / Gate Pedestal (2x2 tiles = 3.0m x 3.0m).

Carved stepped slate-stone formation dais with inlaid antique-gold ring, 4 carved corner
boundary pillars, and a luminous jade spirit-vein seal in the center.
"""
import math
from recipes import ct_gate_base

MARKERS = dict(ct_gate_base.MARKERS, seal_socket=(0, 0, .38))

NAME = 'ct_gate'
TEXTURE = 1024
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .040
AO_DISTANCE = .50
AO_STRENGTH = .42
FOOTPRINT = (2, 2)
TILE_SPAN = 1.5


def build(k):
    ct_gate_base.build(k)
    # Inlaid antique-gold formation ring & cardinal spokes.
    k.lathe([(1.06, 0.30), (1.06, 0.35), (1.01, 0.35), (1.01, 0.30)],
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
            k.slab((px, py, 0.88), (0.32, 0.32, 0.08), 'ql_tile', bevel=.006)

            k.lathe([(.135, .92), (.115, 1.23), (.015, 1.41)], 'ql_jade', center=(px, py, 0), segs_lo=5)
    k.collar((0,0,.42),.49,.028,'ql_jade',16)
    k.collar((0,0,.36),.92,.022,'ql_tile',24)
    k.begin('seal', pivot=(0, 0, .38), solid_mat={'color': (.13, .52, .44, 1), 'emission': (.1, .46, .35, 1), 'strength': .17})
    k.lathe([(.425, .38), (.44, .56), (.33, .63)], 'ql_jade', segs_lo=8)
    k.lathe([(.025, .68), (.39, 1.2), (.32, 1.49), (.018, 1.96)], 'ql_jade', segs_lo=8)

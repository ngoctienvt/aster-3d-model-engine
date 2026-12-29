"""Cultivation Together — Stylized Thanh Luc Pine Tree (1x1 tile, MultiMesh-ready).

Gnarled ink-wood trunk with 4 tiered sculpted mineral-teal canopy pads (ql_pine).
Budget: ~500-850 tris, solid geometry (no alpha overdraw at 64-tile zoom).
"""
import math

NAME = 'ct_tree_pine'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .050
AO_DISTANCE = .60
AO_STRENGTH = .44
FOOTPRINT = (1, 1)
TILE_SPAN = 1.5


def build(k):
    k.begin('body')
    # Exposed root flare & gently curved shanshui pine trunk (height ~1.72m).
    k.tube([
        (0.0, 0.0, 0.0),
        (0.06, -0.04, 0.45),
        (-0.05, 0.04, 1.05),
        (0.04, 0.02, 1.65),
    ], [0.16, 0.11, 0.085, 0.055], 'ql_wood_dark', segs_hi=16, segs_lo=7, wobble=.008)

    # Two asymmetric gnarled branches holding outer canopy pads.
    k.tube([(0.01, 0.0, 0.85), (0.36, -0.18, 1.08)], [0.065, 0.036], 'ql_wood_dark', segs_hi=10, segs_lo=5)
    k.tube([(-0.03, 0.03, 1.16), (-0.34, 0.22, 1.38)], [0.058, 0.032], 'ql_wood_dark', segs_hi=10, segs_lo=5)

    # 4 tiered shanshui pine canopy pads (Thanh Luc mineral-teal foliage clouds).
    k.pine_pad((0.34, -0.18, 1.04), 0.46, 0.42, 0.30, 'ql_pine', seed=11, sides=9, wobble=.012)
    k.pine_pad((-0.30, 0.20, 1.32), 0.44, 0.40, 0.28, 'ql_pine', seed=23, sides=9, wobble=.012)
    k.pine_pad((-0.14, -0.22, 1.56), 0.38, 0.36, 0.26, 'ql_pine', seed=37, sides=9, wobble=.012)
    k.pine_pad((0.05, 0.04, 1.76), 0.42, 0.40, 0.30, 'ql_pine', seed=51, sides=9, wobble=.012)

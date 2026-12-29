"""Cultivation Together — Sect Apothecary / Herb Lab (2x2 tiles = 3.0m x 3.0m).

Matches Art Style Bible assets.png bottom-left: whitewashed timber-framed herb house with
sliding lattice doors, recessed medicine shelf interior, outdoor bamboo herb drying rack
(two trays of dried red/gold herbs) on left, hanging herb bundles on right, and curved
ink-teal tiled roof (separate 'roof' part for cutaway).
"""
import math
from mathutils import Matrix

NAME = 'ct_lab'
TEXTURE = 768
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .045
AO_DISTANCE = .55
AO_STRENGTH = .42
FOOTPRINT = (2, 2)
TILE_SPAN = 1.5


def build(k):
    k.begin('body')
    # Warm stone apron resting at Z=0 (2.88m x 2.88m).
    k.slab((0.0, 0.0, 0.05), (2.88, 2.88, 0.10), 'ql_stone', bevel=.012, wobble=.004)
    # Stone entry steps at front (-Y).
    k.slab((0.0, -1.10, 0.10), (0.96, 0.34, 0.12), 'ql_stone_dark', bevel=.008)
    k.slab((0.0, -1.26, 0.06), (0.96, 0.22, 0.08), 'ql_stone', bevel=.008)

    # Raised floor inside main apothecary hall (2.06m x 1.78m).
    k.slab((0.0, 0.08, 0.14), (2.06, 1.78, 0.10), 'ql_wood_dark', bevel=.006)

    # Whitewashed plaster walls (back +Y, left -X, right +X) + front flanking walls around open doorway.
    k.slab((0.0, 0.92, 0.96), (2.04, 0.12, 1.56), 'ql_plaster', bevel=.006)
    k.slab((-0.98, 0.08, 0.96), (0.12, 1.74, 1.56), 'ql_plaster', bevel=.006)
    k.slab((0.98, 0.08, 0.96), (0.12, 1.74, 1.56), 'ql_plaster', bevel=.006)
    for sx in (-1, 1):
        k.slab((sx * 0.70, -0.76, 0.96), (0.62, 0.10, 1.56), 'ql_wood', bevel=.006)
        # Shoji lattice paper window panel on each front wing.
        k.slab((sx * 0.70, -0.81, 1.00), (0.44, 0.03, 1.12), 'ql_plaster', bevel=.004)

    # 4 corner dark timber posts + top lintel beam.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.tube([(sx * 1.00, 0.08 + sy * 0.86, 0.10), (sx * 1.00, 0.08 + sy * 0.86, 1.80)],
                   [0.075, 0.070], 'ql_wood_dark', segs_hi=12, segs_lo=6)
    k.slab((0.0, -0.76, 1.66), (2.10, 0.14, 0.12), 'ql_wood_dark', bevel=.005)

    # Interior apothecary medicine cabinet & ceramic jars (visible through open door & when roof cut away!).
    k.slab((0.0, 0.66, 0.78), (1.36, 0.34, 1.18), 'ql_wood', bevel=.008)
    for jx in (-0.36, 0.0, 0.36):
        k.lathe([(0.0, 0.76), (0.07, 0.76), (0.09, 0.90), (0.05, 0.98), (0.0, 0.98)],
                'ql_plaster', segs_hi=14, segs_lo=6, center=(jx, 0.56, 0.0), closed=True)

    # Outdoor bamboo herb drying rack on front-left (-X) with two round trays of dried herbs!
    rx, ry = -1.24, -0.58
    for dx in (-0.16, 0.16):
        for dy in (-0.26, 0.26):
            k.tube([(rx + dx, ry + dy, 0.10), (rx + dx, ry + dy, 0.92)], 0.024, 'ql_wood_light', segs_hi=8, segs_lo=4)
    # Top tray (cinnabar/goji dried berries) & bottom tray (golden chrysanthemum).
    for tz, mat in ((0.76, 'ql_cinnabar'), (0.44, 'ql_wheat')):
        k.lathe([(0.0, tz), (0.24, tz), (0.26, tz + 0.05), (0.0, tz + 0.06)],
                'ql_wood_light', segs_hi=18, segs_lo=8, center=(rx, ry, 0.0), closed=True)
        k.lathe([(0.0, tz + 0.05), (0.21, tz + 0.05), (0.18, tz + 0.09), (0.0, tz + 0.10)],
                mat, segs_hi=16, segs_lo=8, center=(rx, ry, 0.0), closed=True)

    # Outdoor hanging herb frame on right (+X) + woven herb basket!
    hx, hy = 1.24, -0.18
    for dy in (-0.42, 0.42):
        k.tube([(hx, hy + dy, 0.10), (hx, hy + dy, 1.24)], 0.028, 'ql_wood', segs_hi=10, segs_lo=5)
    k.tube([(hx, hy - 0.48, 1.18), (hx, hy + 0.48, 1.18)], 0.026, 'ql_wood', segs_hi=10, segs_lo=5)
    for dy, mat in ((-0.20, 'ql_bamboo'), (0.0, 'ql_pine'), (0.20, 'ql_jade')):
        k.lathe([(0.0, 0.72), (0.09, 0.84), (0.04, 1.08), (0.0, 1.16)],
                mat, segs_hi=12, segs_lo=6, center=(hx, hy + dy, 0.0), closed=True)
    # Herb basket on ground beside rack.
    k.lathe([(0.0, 0.10), (0.16, 0.10), (0.21, 0.34), (0.0, 0.36)],
            'ql_sack', segs_hi=16, segs_lo=8, center=(hx, hy - 0.62, 0.0), closed=True)
    k.lathe([(0.0, 0.34), (0.18, 0.34), (0.14, 0.46), (0.0, 0.48)],
            'ql_bamboo', segs_hi=14, segs_lo=8, center=(hx, hy - 0.62, 0.0), closed=True)

    # Separate curved ink-teal tiled roof for cutaway/fading.
    k.begin('roof')
    k.roof((0.0, 0.08, 1.76), (2.78, 2.50, 0.84), 'ql_tile',
           sag=0.16, eave_lift=0.15, thick=0.08, tile_cols=18,
           ridge_mat='ql_tile_trim', nu_lo=10, nv_lo=8)
    for side in (-1, 1):
        fx = 1.38 * side
        k.tube([(fx - side * 0.06, 0.08, 2.61), (fx + side * 0.06, 0.08, 2.75)],
               [0.060, 0.034], 'ql_tile_trim', segs_hi=10, segs_lo=5)
        k.rod((fx + side * 0.07, 0.08, 2.77), (side * 0.3, 0.0, 1.0), 0.032, 0.038, 'ql_gold', bevel=.005)
    for side in (-1, 1):
        k.slab((0.98 * side, 0.08, 2.04), (0.10, 1.38, 0.48), 'ql_plaster', bevel=.006)

"""Cultivation Together — Sect Storehouse / Granary (2x2 tiles = 3.0m x 3.0m).

Matches Art Style Bible assets.png top-right: elevated timber granary on stone footings,
vertical plank walls, double wooden doors + entry steps, grain sacks & supply crates outside,
hanging golden wheat sheaf, and curved ink-teal tiled roof (separate 'roof' part).
"""
import math
from mathutils import Matrix

NAME = 'ct_store'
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
    # Flat stone perimeter apron at Z=0 (2.86m x 2.86m).
    k.slab((0.0, 0.0, 0.05), (2.86, 2.86, 0.10), 'ql_stone', bevel=.012, wobble=.004)

    # 4 corner stone piers + timber stilts lifting granary floor off damp ground.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.slab((sx * 0.98, sy * 0.84, 0.24), (0.26, 0.26, 0.30), 'ql_stone_dark', bevel=.008)
            k.tube([(sx * 0.98, sy * 0.84, 0.36), (sx * 0.98, sy * 0.84, 1.98)],
                   [0.085, 0.078], 'ql_wood_dark', segs_hi=14, segs_lo=6)

    # Elevated timber floor deck + main plank granary walls (2.10m x 1.82m x 1.56m).
    k.slab((0.0, 0.0, 0.42), (2.22, 1.94, 0.12), 'ql_wood_dark', bevel=.008)
    k.slab((0.0, 0.0, 1.22), (2.06, 1.76, 1.50), 'ql_wood', bevel=.010, wobble=.003)

    # Horizontal timber belt rail & vertical decorative ribs (hi-res detail baked cleanly).
    k.slab((0.0, 0.0, 1.48), (2.14, 1.84, 0.09), 'ql_wood_dark', bevel=.005)
    if k.hi:
        for i in range(-4, 5):
            k.slab((i * 0.22, -0.89, 1.22), (0.04, 0.03, 1.46), 'ql_wood_dark', bevel=.004)
            k.slab((i * 0.22, 0.89, 1.22), (0.04, 0.03, 1.46), 'ql_wood_dark', bevel=.004)

    # Double wooden granary doors facing -Y (front) + wooden crossbar lock.
    k.slab((0.0, -0.90, 1.06), (0.86, 0.06, 1.12), 'ql_wood_light', bevel=.006)
    k.slab((0.0, -0.94, 1.06), (0.04, 0.03, 1.12), 'ql_wood_dark', bevel=.003)
    k.slab((0.0, -0.94, 1.08), (0.52, 0.04, 0.07), 'ql_wood_dark', bevel=.004)
    # Bronze door pull rings.
    for sx in (-0.12, 0.12):
        k.slab((sx, -0.95, 1.00), (0.05, 0.03, 0.05), 'ql_gold', bevel=.004)

    # Wooden entry stairs in front of door (-Y).
    for step in range(3):
        sz = 0.15 + step * 0.11
        sy = -1.24 + step * 0.14
        k.slab((0.0, sy, sz), (0.74, 0.16, 0.07), 'ql_wood_light', bevel=.005)
    for sx in (-0.34, 0.34):
        k.tube([(sx, -1.32, 0.10), (sx, -0.90, 0.44)], 0.042, 'ql_wood_dark', segs_hi=10, segs_lo=5)

    # Plump tied rice/wheat sacks stacked at front-left (-X, -Y).
    k.sack((-0.92, -1.14, 0.10), (0.44, 0.38, 0.56), 'ql_sack', turn=Matrix.Rotation(0.25, 4, 'Z'))
    k.sack((-0.62, -1.18, 0.10), (0.40, 0.36, 0.48), 'ql_sack', turn=Matrix.Rotation(-0.35, 4, 'Z'))

    # Wooden supply crates stacked at front-right (+X, -Y).
    k.slab((0.96, -1.14, 0.28), (0.46, 0.42, 0.36), 'ql_wood_light', bevel=.007)
    k.slab((1.16, -0.78, 0.24), (0.36, 0.38, 0.28), 'ql_wood_light', bevel=.007)
    k.slab((0.96, -1.14, 0.58), (0.36, 0.34, 0.26), 'ql_wood', bevel=.006, turn=Matrix.Rotation(0.18, 4, 'Z'))

    # Hanging golden dried wheat sheaf on right side wall (+X).
    k.lathe([(0.0, 0.0), (0.11, 0.12), (0.04, 0.32), (0.09, 0.46), (0.0, 0.48)],
            'ql_wheat', segs_hi=16, segs_lo=8, center=(1.10, -0.10, 1.18), closed=True)

    # Separate curved ink-teal tiled roof for cutaway/fading.
    k.begin('roof')
    k.roof((0.0, 0.0, 1.94), (3.12, 2.74, 0.92), 'ql_tile',
           sag=0.16, eave_lift=0.16, thick=0.085, tile_cols=20,
           ridge_mat='ql_tile_trim', nu_lo=10, nv_lo=8)
    for side in (-1, 1):
        fx = 1.55 * side
        k.tube([(fx - side * 0.07, 0.0, 2.88), (fx + side * 0.07, 0.0, 3.04)],
               [0.064, 0.036], 'ql_tile_trim', segs_hi=10, segs_lo=5)
        k.rod((fx + side * 0.08, 0.0, 3.06), (side * 0.3, 0.0, 1.0), 0.036, 0.042, 'ql_gold', bevel=.005)
    for side in (-1, 1):
        k.slab((1.00 * side, 0.0, 2.26), (0.10, 1.48, 0.56), 'ql_wood_dark', bevel=.006)

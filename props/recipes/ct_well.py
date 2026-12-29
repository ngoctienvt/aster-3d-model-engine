"""Cultivation Together — Sect Stone Well (1x1 tile = 1.5m x 1.5m).

Matches Art Style Bible assets.png top-left: circular stone well, timber pavilion frame,
windlass with hanging wooden bucket, and curved ink-teal tiled canopy roof (separate 'roof' part).
"""
import math
from mathutils import Matrix, Vector

NAME = 'ct_well'
TEXTURE = 1024
INK_MODE = True
SMOOTH_NORMALS = False
CAGE = .035
AO_DISTANCE = .50
AO_STRENGTH = .42
FOOTPRINT = (1, 1)
TILE_SPAN = 1.5


def build(k):
    k.begin('body')
    # Compact circular stone paving plinth resting at Z=0 (1.38m diameter -> fits 1.5m tile).
    k.lathe([(0.70, 0.0), (0.68, 0.07), (0.62, 0.09), (0.0, 0.09), (0.0, 0.0)],
            'ql_stone', segs_hi=36, segs_lo=16, wobble=.005, closed=True)

    courses = ((.09, .27, .458), (.27, .45, .458), (.45, .61, .485))
    k.lathe([(.448, .08), (.448, .45), (.475, .45), (.475, .60), (.32, .60), (.32, .08)],
            'ql_stone_dark', segs_hi=36, segs_lo=24, closed=True)
    if k.hi:
        pitch = math.tau / 12
        for row, (bottom, top, radius) in enumerate(courses):
            for index in range(12):
                angle = (index + .5 * (row % 2)) * pitch
                block = k.arch(bottom + .009, top - .009, (radius, radius), radius - .312,
                               0., 'ql_stone', angle + .022, angle + pitch - .022, bevel=.010)
                block.data.transform(Matrix.Rotation(-math.pi / 2, 4, 'Y'))

    # Tranquil jade-teal water inside well.
    k.lathe([(0.0, 0.44), (0.34, 0.44), (0.34, 0.40), (0.0, 0.40)],
            'ql_water', segs_hi=24, segs_lo=10, cap_bot=False, cap_top=False)

    # Accent mossy rock beside front-left base.
    k.stone((-0.56, -0.36, 0.10), (0.26, 0.22, 0.18), 'ql_stone_dark', cuts=6, seed=7, wobble=.005)

    # Two weathered timber pillars on stone pillar feet.
    for side in (-1, 1):
        px = 0.59 * side
        k.slab((px, 0., .13), (.235, .235, .22), 'ql_stone', bevel=.014)
        k.slab((px, 0., .89), (.154, .154, 1.34), 'ql_wood_dark', bevel=.009)
        k.slab((px, 0., 1.405), (.15, .93, .115), 'ql_wood_dark', bevel=.006)
        for side_y in (-1, 1):
            k.slab((px, side_y * .18, 1.285), (.095, .10, .345), 'ql_wood',
                   turn=Matrix.Rotation(-side_y * .84, 4, 'X'))
        k.slab((px - side * .14, 0., 1.34), (.09, .104, .32), 'ql_wood_dark',
               turn=Matrix.Rotation(-side * .80, 4, 'Y'))

    for side_y in (-1, 1):
        k.slab((0., side_y * .43, 1.385), (1.48, .09, .09), 'ql_wood_dark')

    # Windlass axle, rope coil, crank handle & hanging wooden bucket.
    wz = 1.12
    k.tube([(-0.72, 0.0, wz), (0.72, 0.0, wz)], 0.054, 'ql_wood_dark', segs_hi=14, segs_lo=6)
    k.lathe([(0.042, -0.18), (0.078, -0.14), (0.082, 0.0), (0.078, 0.14), (0.042, 0.18)],
            'ql_wood_x', segs_hi=20, segs_lo=8, center=(0.0, 0.0, wz),
            turn=Matrix.Rotation(math.pi / 2, 4, 'Y'))
    k.tube([(0.70, 0.0, wz), (0.72, -0.14, wz - 0.10), (0.61, -0.14, wz - 0.10)],
           0.022, 'ql_wood_dark', segs_hi=10, segs_lo=5)
    k.tube([(0.0, -0.05, wz - 0.04), (0.0, -0.09, 0.99)], 0.014, 'ql_sack', segs_hi=8, segs_lo=4)

    k.tube([(-.145, -.14, .86), (0., -.09, .99), (.145, -.14, .86)],
           .016, 'ql_sack', segs_hi=8, segs_lo=5, subdiv_hi=1)
    k.lathe([(0.0, 0.62), (.13, .62), (.164, .875), (.141, .875), (.11, .65), (0.0, 0.65)],
            'ql_wood_x', center=(0., -.14, 0.), segs_hi=16, segs_lo=8, cap_bot=False, cap_top=False)
    for hz, hr in ((.67, .138), (.82, .158)):
        k.lathe([(hr, hz - 0.012), (hr + 0.008, hz - 0.012), (hr + 0.008, hz + 0.012), (hr, hz + 0.012)],
                'ql_iron', center=(0., -.14, 0.), segs_hi=16, segs_lo=8, closed=True)

    # Separate roof part for cutaway/fading consistency.
    k.begin('roof')
    k.slab((0., 0., 1.48), (1.40, .13, .12), 'ql_wood_dark', bevel=.008)
    k.roof((0.0, 0.0, 1.40), (1.76, 1.24, 0.50), 'ql_tile',
           sag=0.16, eave_lift=0.11, thick=0.06, tile_cols=12,
           ridge_mat='ql_stone_dark', nu_lo=10, nv_lo=14)
    for side in (-1, 1):
        fx = 0.87 * side
        k.tube([(fx - side * 0.05, 0.0, 1.91), (fx + side * 0.05, 0.0, 2.02)],
               [0.046, 0.026], 'ql_tile_trim', segs_hi=10, segs_lo=5)
        k.rod((fx + side * 0.06, 0.0, 2.04), (side * 0.3, 0.0, 1.0), 0.026, 0.032, 'ql_gold', bevel=.004)
    for side in (-1, 1):
        k.slab((0.59 * side, 0.0, 1.56), (0.07, 0.50, 0.18), 'ql_wood', bevel=.005)

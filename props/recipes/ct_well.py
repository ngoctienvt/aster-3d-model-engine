"""Cultivation Together — Sect Stone Well (1x1 tile = 1.5m x 1.5m).

Matches Art Style Bible assets.png top-left: circular stone well, timber pavilion frame,
windlass with hanging wooden bucket, and curved ink-teal tiled canopy roof (separate 'roof' part).
"""
import math
from mathutils import Matrix, Vector

NAME = 'ct_well'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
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

    # Carved stone well curb (outer radius 0.46m, height 0.58m).
    k.lathe([
        (0.49, 0.08), (0.47, 0.14), (0.46, 0.50), (0.51, 0.53),
        (0.51, 0.59), (0.47, 0.61), (0.34, 0.61), (0.32, 0.55), (0.32, 0.08),
    ], 'ql_stone_dark', segs_hi=36, segs_lo=18, wobble=.004, closed=True)
    if k.hi:
        for row, (z, h, r, off) in enumerate(((0.22, 0.18, 0.425, 0.0), (0.41, 0.17, 0.422, math.pi / 10))):
            for i in range(10):
                a = 2 * math.pi * i / 10 + off
                mat = 'ql_stone' if (i + row) % 2 == 0 else 'ql_stone_dark'
                k.slab((r * math.cos(a), r * math.sin(a), z), (0.048, 0.24, h - 0.012),
                       mat, bevel=.004, wobble=.001, turn=Matrix.Rotation(a, 4, 'Z'))

    # Tranquil jade-teal water inside well.
    k.lathe([(0.0, 0.44), (0.34, 0.44), (0.34, 0.40), (0.0, 0.40)],
            'ql_water', segs_hi=24, segs_lo=10, cap_bot=False, cap_top=False)

    # Accent mossy rock beside front-left base.
    k.stone((-0.56, -0.36, 0.10), (0.26, 0.22, 0.18), 'ql_stone_dark', cuts=6, seed=7, wobble=.005)

    # Two weathered timber pillars on stone pillar feet.
    for side in (-1, 1):
        px = 0.56 * side
        k.lathe([(0.12, 0.06), (0.11, 0.14), (0.085, 0.20)],
                'ql_stone_dark', segs_hi=16, segs_lo=8, center=(px, 0.0, 0.0))
        k.tube([(px, 0.0, 0.18), (px, 0.0, 1.54)], [0.068, 0.060], 'ql_wood', segs_hi=16, segs_lo=6)
        # Top cross-arm gable bracket + knee braces.
        k.tube([(px, -0.44, 1.44), (px, 0.0, 1.46), (px, 0.44, 1.44)],
               [0.044, 0.056, 0.044], 'ql_wood', segs_hi=12, segs_lo=6)
        for sy in (-1, 1):
            k.tube([(px, sy * 0.05, 1.22), (px, sy * 0.28, 1.44)], [0.032, 0.030], 'ql_wood_dark', segs_hi=10, segs_lo=5)
        k.tube([(px - side * 0.04, 0.0, 1.24), (px - side * 0.26, 0.0, 1.46)],
               [0.034, 0.030], 'ql_wood_dark', segs_hi=10, segs_lo=5)

    # Upper tie beam & eave purlins.
    k.tube([(-0.68, 0.0, 1.47), (0.68, 0.0, 1.47)], 0.052, 'ql_wood', segs_hi=12, segs_lo=6)
    for sy in (-1, 1):
        k.tube([(-0.76, sy * 0.44, 1.42), (0.76, sy * 0.44, 1.42)], 0.036, 'ql_wood_light', segs_hi=10, segs_lo=5)

    # Windlass axle, rope coil, crank handle & hanging wooden bucket.
    wz = 1.12
    k.tube([(-0.58, 0.0, wz), (0.72, 0.0, wz)], 0.040, 'ql_wood_light', segs_hi=14, segs_lo=6)
    k.lathe([(0.042, -0.18), (0.078, -0.14), (0.082, 0.0), (0.078, 0.14), (0.042, 0.18)],
            'ql_sack', segs_hi=20, segs_lo=8, center=(0.0, 0.0, wz),
            turn=Matrix.Rotation(math.pi / 2, 4, 'Y'))
    k.tube([(0.70, 0.0, wz), (0.72, -0.14, wz - 0.10), (0.82, -0.14, wz - 0.10)],
           0.022, 'ql_wood_dark', segs_hi=10, segs_lo=5)
    k.tube([(0.0, -0.05, wz - 0.04), (0.0, -0.03, 0.86)], 0.014, 'ql_sack', segs_hi=8, segs_lo=4)

    # Hanging bucket right above well mouth.
    k.lathe([(0.0, 0.62), (0.105, 0.62), (0.135, 0.84), (0.12, 0.84), (0.095, 0.65), (0.0, 0.65)],
            'ql_wood_light', segs_hi=20, segs_lo=8, cap_bot=False, cap_top=False)
    for hz, hr in ((0.68, 0.116), (0.79, 0.131)):
        k.lathe([(hr, hz - 0.012), (hr + 0.008, hz - 0.012), (hr + 0.008, hz + 0.012), (hr, hz + 0.012)],
                'ql_iron', segs_hi=16, segs_lo=8)

    # Separate roof part for cutaway/fading consistency.
    k.begin('roof')
    k.roof((0.0, 0.0, 1.40), (1.76, 1.38, 0.50), 'ql_tile',
           sag=0.16, eave_lift=0.11, thick=0.06, tile_cols=14,
           ridge_mat='ql_tile_trim', nu_lo=8, nv_lo=6)
    for side in (-1, 1):
        fx = 0.87 * side
        k.tube([(fx - side * 0.05, 0.0, 1.91), (fx + side * 0.05, 0.0, 2.02)],
               [0.046, 0.026], 'ql_tile_trim', segs_hi=10, segs_lo=5)
        k.rod((fx + side * 0.06, 0.0, 2.04), (side * 0.3, 0.0, 1.0), 0.026, 0.032, 'ql_gold', bevel=.004)
    for side in (-1, 1):
        k.slab((0.56 * side, 0.0, 1.56), (0.07, 0.50, 0.18), 'ql_wood', bevel=.005)

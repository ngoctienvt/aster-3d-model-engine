"""Cultivation Together — Sect Smithy / Forge (2x2 tiles = 3.0m x 3.0m).

Matches Art Style Bible assets.png bottom-center: open-front smithy workshop with stone floor,
whitewashed furnace & chimney with glowing ember mouth, tree-stump iron anvil, wooden quench tub,
grindstone on left, ore crate on right, and curved ink-teal tiled roof (separate 'roof' part).
"""
import math
from mathutils import Matrix

NAME = 'ct_forge'
TEXTURE = 2048
INK_MODE = True
SMOOTH_NORMALS = False
CAGE = .045
AO_DISTANCE = .55
AO_STRENGTH = .44
FOOTPRINT = (2, 2)
TILE_SPAN = 1.5


MARKERS = {'door': (0, 1.47, 0), 'work_1': (-.75, 2.25, 0), 'work_2': (.75, 2.25, 0)}


def build(k):
    k.begin('body')
    k.stone_plinth(FOOTPRINT, TILE_SPAN, .10, ((-1.32, 1.23), (1.29, -.98), (.81, 1.31)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = sx * 1.18, sy * .78 + .26
            k.slab((px, py, 0.13), (0.20, 0.20, 0.06), 'ql_stone_dark', bevel=.006)
            k.tube([(px, py, 0.15), (px, py, 1.84)], [0.082, 0.074], 'ql_wood_dark', segs_hi=14, segs_lo=14)
    for sy in (-1, 1):
        k.tube([(-1.28, sy * .78 + .26, 1.78), (1.28, sy * .78 + .26, 1.78)], 0.060, 'ql_wood_dark', segs_hi=12, segs_lo=12)
    for sx in (-1, 1):
        k.tube([(sx * 1.18, -.62, 1.80), (sx * 1.18, 1.14, 1.80)], 0.062, 'ql_wood_dark', segs_hi=12, segs_lo=12)

    k.slab((0.0, 1.04, 0.96), (2.30, 0.12, 1.62), 'ql_plaster', bevel=.006)
    k.slab((1.18, 0.26, 0.93), (0.12, 1.56, 1.66), 'ql_plaster', bevel=.006)

    k.slab((0.56, 0.44, 0.62), (0.98, 0.92, 1.04), 'ql_plaster', bevel=.020, wobble=.005)
    k.lathe([(0.34, 1.08), (0.26, 2.02), (0.20, 2.66), (0.24, 2.70), (0.24, 2.80), (0.16, 2.80), (0.16, 2.66)],
            'ql_plaster', segs_hi=4, segs_lo=4, center=(0.68, 0.52, 0.0),
            turn=Matrix.Rotation(math.pi / 4, 4, 'Z'), closed=True)
    k.slab((0.68, 0.52, 2.82), (0.40, 0.40, 0.09), 'ql_stone_dark', bevel=.006)
    k.slab((0.56, -0.02, 0.68), (0.56, 0.12, 0.44), 'ql_stone_dark', bevel=.012)

    for side in (-1, 1):
        k.slab((.56 + side * .33, -.095, .68), (.12, .18, .53), 'ql_stone')
    k.slab((.56, -.12, .415), (.89, .3, .085), 'ql_stone_dark')
    for offset in (-.75, -.48, -.21):
        k.slab((offset, .93, 1.05), (.045, .055, .66), 'ql_wood_dark')
        k.slab((offset, .92, 1.32), (.22, .12, .13), 'ql_iron')
    k.slab((.56, 1.12, .72), (.76, .14, .58), 'ql_stone_dark')
    k.slab((.56, 1.23, .42), (.9, .43, .1), 'ql_stone')
    for side in (-1, 1):
        k.slab((.56 + side * .34, 1.18, .72), (.11, .17, .59), 'ql_stone')
    k.slab((0, 1.11, 1.51), (2.33, .09, .11), 'ql_wood_dark')
    ax, ay = -.08, -1.06
    k.lathe([(0.0, 0.10), (0.30, 0.10), (0.26, 0.24), (0.25, 0.56), (0.0, 0.56)],
            'ql_wood', segs_hi=18, segs_lo=18, center=(ax, ay, 0.0), wobble=.006, closed=True)
    k.slab((ax, ay, 0.62), (0.34, 0.22, 0.12), 'ql_iron', bevel=.006)
    k.slab((ax, ay, 0.72), (0.24, 0.16, 0.12), 'ql_iron', bevel=.006)
    k.slab((ax, ay, 0.84), (0.46, 0.24, 0.14), 'ql_iron', bevel=.008)
    k.lathe([(0.10, 0.0), (0.05, 0.18), (0.015, 0.26)],
            'ql_iron', segs_hi=14, segs_lo=14, center=(ax - 0.23, ay, 0.84),
            turn=Matrix.Rotation(-math.pi / 2, 4, 'Y'))

    qx, qy = 0.79, -1.13
    k.lathe([(0.0, 0.10), (0.24, 0.10), (0.29, 0.52), (0.26, 0.52), (0.22, 0.16), (0.0, 0.16)],
            'ql_wood', segs_hi=20, segs_lo=20, center=(qx, qy, 0.0), cap_bot=False, cap_top=False)
    for hz, hr in ((0.22, 0.262), (0.42, 0.284)):
        k.lathe([(hr, hz - 0.014), (hr + 0.010, hz - 0.014), (hr + 0.010, hz + 0.014), (hr, hz + 0.014)],
                'ql_iron', segs_hi=18, segs_lo=18, center=(qx, qy, 0.0))
    k.lathe([(0.0, 0.45), (0.25, 0.45), (0.25, 0.42), (0.0, 0.42)],
            'ql_water', segs_hi=16, segs_lo=16, center=(qx, qy, 0.0), cap_bot=False, cap_top=False)

    gx, gy = -0.96, -1.10
    k.slab((gx, gy, 0.34), (0.42, 0.36, 0.46), 'ql_wood_dark', bevel=.006)
    k.lathe([(0.24, -0.06), (0.24, 0.06), (0.0, 0.06), (0.0, -0.06)],
            'ql_stone', segs_hi=20, segs_lo=20, center=(gx, gy, 0.72),
            turn=Matrix.Rotation(math.pi / 2, 4, 'X'), closed=True)

    for offset in (-.72,-.44,-.16):
        k.tube([(offset,.84,.63),(offset,.84,1.29)],.031,'ql_iron',segs_lo=6)
    k.slab((ax+.09,ay,.95),(.13,.21,.095),'ql_stone_dark')
    k.tube([(ax+.09,ay,.95),(ax+.49,ay+.18,.86)],.035,'ql_wood_light',segs_lo=6)
    k.begin('fire', mat_name='ct-forge-glow', cull=False,
            solid_mat={'color': (0.98, 0.46, 0.14, 1.0), 'emission': (0.98, 0.38, 0.10, 1.0),
                       'strength': 0.64, 'roughness': 0.5})
    k.slab((0.56, -0.115, 0.64), (0.47, 0.08, 0.30), 'ql_cinnabar', bevel=.012)

    k.slab((.56, 1.20, .71), (.52, .06, .37), 'ql_cinnabar')
    k.begin('roof')
    k.slab((.68, .52, 2.99), (.39, .39, .37), 'ql_plaster')
    k.slab((.68, .52, 3.19), (.49, .49, .095), 'ql_stone_dark')
    k.slab((.68, .52, 3.24), (.32, .32, .018), 'ql_iron')
    k.roof((0.0, 0.47, 1.78), (3.14, 1.99, 0.88), 'ql_tile',
           sag=0.16, eave_lift=0.16, thick=0.085, tile_cols=20,
           nu_lo=10, nv_lo=8)
    for side in (-1, 1):
        for strip in range(-7, 8):
            height = .78 * (1 - abs(strip) / 8) ** 1.48
            k.slab((side * .99, .38 + strip * .124, 1.70 + height / 2),
                   (.095, .125, height), 'ql_plaster')
        k.slab((side * 1.04, .38, 1.71), (.115, 1.95, .095), 'ql_wood_dark')

    for part in k.parts.values():
        for obj in part['objects']:
            obj.data.transform(Matrix.Rotation(math.pi, 4, 'Z'))

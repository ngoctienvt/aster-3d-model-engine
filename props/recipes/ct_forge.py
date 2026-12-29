"""Cultivation Together — Sect Smithy / Forge (2x2 tiles = 3.0m x 3.0m).

Matches Art Style Bible assets.png bottom-center: open-front smithy workshop with stone floor,
whitewashed furnace & chimney with glowing ember mouth, tree-stump iron anvil, wooden quench tub,
grindstone on left, ore crate on right, and curved ink-teal tiled roof (separate 'roof' part).
"""
import math
from mathutils import Matrix

NAME = 'ct_forge'
TEXTURE = 768
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .045
AO_DISTANCE = .55
AO_STRENGTH = .44
FOOTPRINT = (2, 2)
TILE_SPAN = 1.5


def build(k):
    k.begin('body')
    # Flagstone workshop floor resting at Z=0 (2.88m x 2.88m).
    k.slab((0.0, 0.0, 0.05), (2.88, 2.88, 0.10), 'ql_stone', bevel=.012, wobble=.004)

    # 4 heavy timber corner posts + top beams.
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = sx * 1.18, sy * 1.04
            k.slab((px, py, 0.13), (0.20, 0.20, 0.06), 'ql_stone_dark', bevel=.006)
            k.tube([(px, py, 0.15), (px, py, 1.84)], [0.082, 0.074], 'ql_wood_dark', segs_hi=14, segs_lo=6)
    for sy in (-1, 1):
        k.tube([(-1.28, sy * 1.04, 1.78), (1.28, sy * 1.04, 1.78)], 0.060, 'ql_wood_dark', segs_hi=12, segs_lo=6)
    for sx in (-1, 1):
        k.tube([(sx * 1.18, -1.14, 1.80), (sx * 1.18, 1.14, 1.80)], 0.062, 'ql_wood_dark', segs_hi=12, segs_lo=6)

    # Back whitewashed plaster wall (+Y) + right plaster wall (+X).
    k.slab((0.0, 1.04, 0.96), (2.30, 0.12, 1.62), 'ql_plaster', bevel=.006)
    k.slab((1.18, 0.14, 0.96), (0.12, 1.76, 1.62), 'ql_plaster', bevel=.006)

    # Domed whitewashed brick forge furnace on back-right (+X, +Y) + tall chimney!
    k.slab((0.56, 0.44, 0.62), (0.98, 0.92, 1.04), 'ql_plaster', bevel=.020, wobble=.005)
    k.lathe([(0.34, 1.08), (0.26, 2.02), (0.20, 2.66), (0.24, 2.70), (0.24, 2.80), (0.16, 2.80), (0.16, 2.66)],
            'ql_plaster', segs_hi=4, segs_lo=4, center=(0.68, 0.52, 0.0),
            turn=Matrix.Rotation(math.pi / 4, 4, 'Z'), closed=True)
    k.slab((0.68, 0.52, 2.82), (0.40, 0.40, 0.09), 'ql_stone_dark', bevel=.006)
    # Recessed stone furnace mouth facing -Y.
    k.slab((0.56, -0.02, 0.68), (0.56, 0.12, 0.44), 'ql_stone_dark', bevel=.012)

    # Heavy tree-stump + dark-iron blacksmith anvil at center-front (unmistakable silhouette!).
    ax, ay = -0.08, -0.32
    k.lathe([(0.0, 0.10), (0.30, 0.10), (0.26, 0.24), (0.25, 0.56), (0.0, 0.56)],
            'ql_wood', segs_hi=18, segs_lo=8, center=(ax, ay, 0.0), wobble=.006, closed=True)
    # Anvil base, waist, flat face, and tapered horn.
    k.slab((ax, ay, 0.62), (0.34, 0.22, 0.12), 'ql_iron', bevel=.006)
    k.slab((ax, ay, 0.72), (0.24, 0.16, 0.12), 'ql_iron', bevel=.006)
    k.slab((ax, ay, 0.84), (0.46, 0.24, 0.14), 'ql_iron', bevel=.008)
    k.lathe([(0.10, 0.0), (0.05, 0.18), (0.015, 0.26)],
            'ql_iron', segs_hi=14, segs_lo=6, center=(ax - 0.23, ay, 0.84),
            turn=Matrix.Rotation(-math.pi / 2, 4, 'Y'))

    # Wooden quench tub filled with jade-blue water at front-right (+X, -Y).
    qx, qy = 0.72, -0.78
    k.lathe([(0.0, 0.10), (0.24, 0.10), (0.29, 0.52), (0.26, 0.52), (0.22, 0.16), (0.0, 0.16)],
            'ql_wood', segs_hi=20, segs_lo=8, center=(qx, qy, 0.0), cap_bot=False, cap_top=False)
    for hz, hr in ((0.22, 0.262), (0.42, 0.284)):
        k.lathe([(hr, hz - 0.014), (hr + 0.010, hz - 0.014), (hr + 0.010, hz + 0.014), (hr, hz + 0.014)],
                'ql_iron', segs_hi=18, segs_lo=8, center=(qx, qy, 0.0))
    k.lathe([(0.0, 0.45), (0.25, 0.45), (0.25, 0.42), (0.0, 0.42)],
            'ql_water', segs_hi=16, segs_lo=8, center=(qx, qy, 0.0), cap_bot=False, cap_top=False)

    # Stone grindstone on timber frame at front-left (-X, -Y).
    gx, gy = -0.96, -0.44
    k.slab((gx, gy, 0.34), (0.42, 0.36, 0.46), 'ql_wood_dark', bevel=.006)
    k.lathe([(0.24, -0.06), (0.24, 0.06), (0.0, 0.06), (0.0, -0.06)],
            'ql_stone', segs_hi=20, segs_lo=10, center=(gx, gy, 0.72),
            turn=Matrix.Rotation(math.pi / 2, 4, 'X'), closed=True)

    # Glowing furnace ember hearth (separate emissive part).
    k.begin('ember_glow', mat_name='ct-forge-glow', cull=False,
            solid_mat={'color': (0.98, 0.46, 0.14, 1.0), 'emission': (0.98, 0.38, 0.10, 1.0),
                       'strength': 1.80, 'roughness': 0.5})
    k.slab((0.56, -0.05, 0.64), (0.38, 0.08, 0.26), 'ql_cinnabar', bevel=.012)

    # Separate curved ink-teal tiled roof for cutaway/fading.
    k.begin('roof')
    k.roof((0.0, 0.0, 1.78), (3.14, 2.74, 0.88), 'ql_tile',
           sag=0.16, eave_lift=0.16, thick=0.085, tile_cols=20,
           ridge_mat='ql_tile_trim', nu_lo=10, nv_lo=8)
    for side in (-1, 1):
        fx = 1.56 * side
        k.tube([(fx - side * 0.07, 0.0, 2.68), (fx + side * 0.07, 0.0, 2.84)],
               [0.064, 0.036], 'ql_tile_trim', segs_hi=10, segs_lo=5)
        k.rod((fx + side * 0.08, 0.0, 2.86), (side * 0.3, 0.0, 1.0), 0.034, 0.040, 'ql_gold', bevel=.005)
    for side in (-1, 1):
        k.slab((1.18 * side, 0.0, 2.08), (0.10, 1.64, 0.52), 'ql_plaster', bevel=.006)

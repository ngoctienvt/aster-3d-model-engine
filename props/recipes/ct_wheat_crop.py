"""Cultivation Together — Wheat Crop Patch (1x1 tile, MultiMesh-ready).

Low tilled fertile soil bed with low bamboo border pegs and 3 lush rows of golden-jade
ripening wheat sheaves readable from 45 deg isometric gameplay camera.
"""
import math
from mathutils import Matrix

NAME = 'ct_wheat_crop'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .035
AO_DISTANCE = .40
AO_STRENGTH = .38
FOOTPRINT = (1, 1)
TILE_SPAN = 1.5


def build(k):
    k.begin('body')
    # Low tilled fertile soil mound resting at Z=0 (1.36m x 1.36m).
    k.slab((0.0, 0.0, 0.045), (1.36, 1.36, 0.09), 'ql_soil', bevel=.018, wobble=.006)

    # 3 raised soil furrows along X.
    for ry in (-0.38, 0.0, 0.38):
        k.slab((0.0, ry, 0.10), (1.22, 0.24, 0.06), 'ql_soil', bevel=.015, wobble=.004)

    # 3x3 clusters of swaying golden wheat sheaves with green bamboo-tint stalk bases.
    for iy, ry in enumerate((-0.38, 0.0, 0.38)):
        for ix, rx in enumerate((-0.38, 0.0, 0.38)):
            lean_x = 0.06 * math.sin(ix * 1.9 + iy * 2.3)
            lean_y = 0.05 * math.cos(ix * 2.1 + iy * 1.5)
            # Green lower stalk tuft.
            k.lathe([(0.0, 0.09), (0.09, 0.09), (0.14, 0.32), (0.0, 0.34)],
                    'ql_bamboo', segs_hi=12, segs_lo=6, center=(rx, ry, 0.0), closed=True)
            # Golden ripening wheat head fan.
            k.lathe([(0.0, 0.28), (0.12, 0.30), (0.17, 0.50), (0.10, 0.62), (0.0, 0.65)],
                    'ql_wheat', segs_hi=12, segs_lo=6,
                    center=(rx + lean_x, ry + lean_y, 0.0),
                    turn=Matrix.Rotation(lean_x * 1.5, 4, 'Y') @ Matrix.Rotation(-lean_y * 1.5, 4, 'X'),
                    closed=True)

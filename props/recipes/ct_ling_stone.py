"""Cultivation Together — Ling Stone / Spirit Crystal Cluster (1x1 tile, MultiMesh-ready).

Mossy Thanh Luc stone base with sparse gold mineral veins and a luminous hexagonal
jade-turquoise crystal cluster rising to ~1.25m for instant readability at any zoom.
"""
import math

NAME = 'ct_ling_stone'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .040
AO_DISTANCE = .48
AO_STRENGTH = .42
FOOTPRINT = (1, 1)
TILE_SPAN = 1.5


def build(k):
    k.begin('body')
    # Grounded Thanh Luc stone base with sparse Kim Sa gold veins.
    k.crag((0.0, 0.0, 0.0), (0.96, 0.88, 0.42), 'ql_jade_gold',
           sides=7, tiers=2, seed=53, lean=(0.0, 0.0), tilt_top=0.10, wobble=.010)

    # Luminous hexagonal jade-turquoise crystal spire cluster.
    k.begin('jade_glow', mat_name='ct-ling-glow', cull=False,
            solid_mat={'color': (0.30, 0.90, 0.84, 1.0), 'emission': (0.14, 0.72, 0.68, 1.0),
                       'strength': 1.25, 'roughness': 0.28})
    k.crystal_cluster((0.0, 0.0, 0.18), [
        (0.0, 0.0, 0.0, 0.18, 1.08, 0.06, -0.05, 0.2),
        (0.20, -0.14, -0.04, 0.13, 0.76, -0.24, 0.18, 1.2),
        (-0.20, -0.10, -0.04, 0.12, 0.68, -0.18, -0.26, 2.3),
        (0.06, 0.20, -0.04, 0.11, 0.62, 0.26, 0.12, 3.8),
        (-0.14, 0.16, -0.06, 0.09, 0.48, 0.22, -0.22, 5.0),
    ], 'ql_jade', sides=6, wobble=.004)

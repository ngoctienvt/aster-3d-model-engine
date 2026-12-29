"""Cultivation Together — Iron Ore Vein Node (1x1 tile, MultiMesh-ready).

Dark faceted slate boulder interlaced with warm bronze-ochre metallic ore veins and nuggets.
"""
import math
from mathutils import Matrix

NAME = 'ct_iron_ore'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .045
AO_DISTANCE = .50
AO_STRENGTH = .46
FOOTPRINT = (1, 1)
TILE_SPAN = 1.5


def build(k):
    k.begin('body')
    # Heavy dark-slate host rock with warm bronze-ochre veins.
    k.crag((0.0, 0.0, 0.0), (1.08, 0.96, 0.78), 'ql_ore',
           sides=7, tiers=3, seed=17, lean=(-0.06, 0.04), tilt_top=0.18, wobble=.012)
    k.crag((-0.34, -0.20, 0.0), (0.56, 0.50, 0.44), 'ql_iron',
           sides=6, tiers=2, seed=31, lean=(0.04, -0.04), tilt_top=0.14, wobble=.008)
    # Protruding faceted warm-bronze ore seams readable at 32-64 tile zoom!
    k.crystal_cluster((0.06, -0.04, 0.46), [
        (0.0, 0.0, 0.0, 0.16, 0.36, 0.18, -0.14, 0.4),
        (0.18, -0.10, -0.12, 0.13, 0.30, -0.24, 0.22, 1.7),
        (-0.16, 0.12, -0.08, 0.12, 0.28, 0.20, 0.26, 2.8),
    ], 'ql_gold', sides=5, wobble=.006)

"""Cultivation Together — Shanshui Gray Rock / Limestone Node (1x1 tile, MultiMesh-ready).

Layered angular shanshui rock cluster with mineral-teal moss accents and ink crevices.
"""
import math
from mathutils import Matrix

NAME = 'ct_rock_gray'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .045
AO_DISTANCE = .50
AO_STRENGTH = .45
FOOTPRINT = (1, 1)
TILE_SPAN = 1.5


def build(k):
    k.begin('body')
    # Primary angular shanshui crag boulder resting flat at Z=0.
    k.crag((-0.08, 0.04, 0.0), (1.02, 0.88, 0.86), 'ql_stone_dark',
           sides=7, tiers=3, seed=13, lean=(0.08, -0.05), tilt_top=0.20, wobble=.012)
    # Secondary flanking mineral-jade tinted boulder for strong asymmetric silhouette.
    k.crag((0.36, -0.22, 0.0), (0.62, 0.56, 0.52), 'ql_jade',
           sides=6, tiers=2, seed=29, lean=(-0.05, 0.04), tilt_top=0.16, wobble=.010)
    # Small grounding accent pebble at front-left.
    k.stone((-0.44, -0.34, 0.12), (0.34, 0.28, 0.24), 'ql_stone', cuts=6, seed=41, wobble=.006)

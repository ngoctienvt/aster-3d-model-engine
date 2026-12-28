"""Mossy shanshui mountain outcrop boulder (variant 2 — angular leaning twin peak).

Height: ~1.8 m, flat mossy base at Z=0, max 400 tris, 1 material.
"""
import math
from mathutils import Matrix

NAME = 'rock_2'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .09
AO_DISTANCE = .85
AO_STRENGTH = .46


def build(k):
    k.begin('rock_2')
    # Slanted tall angular mountain peak crag leaning gracefully against a lower stepped slab.
    k.crag((-0.24, 0.08, 0.0), (2.25, 1.95, 1.76), 'ink_cliff', sides=7, tiers=3, seed=53,
           lean=(-0.38, 0.22), tilt_top=0.34, wobble=.022, turn=Matrix.Rotation(0.3, 4, 'Z'))
    k.crag((0.92, -0.26, 0.0), (1.78, 1.52, 1.18), 'ink_cliff', sides=6, tiers=2, seed=71,
           lean=(0.24, -0.16), tilt_top=0.24, wobble=.018, turn=Matrix.Rotation(-0.55, 4, 'Z'))
    k.crag((-0.88, -0.68, 0.0), (1.08, 0.96, 0.62), 'ink_cliff', sides=5, tiers=2, seed=89,
           lean=(-0.10, -0.08), tilt_top=0.18, wobble=.012)

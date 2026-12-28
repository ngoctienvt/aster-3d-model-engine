"""Mossy shanshui boulder cluster (variant 1 — broad crouching angular rock).

Height: ~1.8 m, flat mossy base at Z=0, max 400 tris, 1 material.
"""
import math
from mathutils import Matrix

NAME = 'rock'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .09
AO_DISTANCE = .85
AO_STRENGTH = .46


def build(k):
    k.begin('rock')
    # Broad angular terraced shanshui main boulder + two flanking shoulder crags.
    k.crag((0.0, 0.0, 0.0), (2.95, 2.35, 1.72), 'ink_cliff', sides=7, tiers=3, seed=11,
           lean=(0.25, -0.15), tilt_top=0.26, wobble=.022)
    k.crag((1.12, -0.62, 0.0), (1.55, 1.32, 1.05), 'ink_cliff', sides=6, tiers=2, seed=23,
           lean=(0.18, -0.10), tilt_top=0.22, wobble=.016, turn=Matrix.Rotation(0.5, 4, 'Z'))
    k.crag((-1.05, 0.58, 0.0), (1.28, 1.12, 0.78), 'ink_cliff', sides=6, tiers=2, seed=37,
           lean=(-0.12, 0.14), tilt_top=0.20, wobble=.014, turn=Matrix.Rotation(-0.6, 4, 'Z'))

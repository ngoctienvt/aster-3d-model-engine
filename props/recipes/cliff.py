"""Towering stratified shanshui cliff crag (Vách đá sơn thủy Thanh Mộc Lâm).

Height: ~7.5 m, broad mossy base at Z=0 (collision radius ~5 m), max 900 tris, 1 material.
"""
import math
from mathutils import Matrix

NAME = 'cliff'
TEXTURE = 768
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .22
AO_DISTANCE = 1.80
AO_STRENGTH = .48


def build(k):
    k.begin('cliff')
    # Towering central stratified limestone crag spire (Z = 0 .. 7.5 m) with dramatic angular lean!
    k.crag((0.0, 0.25, 0.0), (6.80, 5.40, 7.15), 'ink_cliff', sides=8, tiers=4, seed=19,
           lean=(0.65, 0.35), tilt_top=0.32, wobble=.065)
    # Flanking secondary tiered mountain buttresses stepping down organically.
    k.crag((2.85, -0.55, 0.0), (4.85, 4.25, 5.15), 'ink_cliff', sides=7, tiers=3, seed=31,
           lean=(0.55, -0.35), tilt_top=0.28, wobble=.055, turn=Matrix.Rotation(0.45, 4, 'Z'))
    k.crag((-2.95, 0.30, 0.0), (4.60, 3.95, 4.55), 'ink_cliff', sides=7, tiers=3, seed=47,
           lean=(-0.50, 0.25), tilt_top=0.26, wobble=.050, turn=Matrix.Rotation(-0.38, 4, 'Z'))
    # Front mossy terraced outcrop shelves anchoring the cliff solidly into the meadow.
    k.crag((-0.75, -2.25, 0.0), (4.40, 3.05, 2.75), 'ink_cliff', sides=6, tiers=3, seed=61,
           lean=(-0.25, -0.30), tilt_top=0.22, wobble=.040, turn=Matrix.Rotation(0.18, 4, 'Z'))
    k.crag((1.95, -2.40, 0.0), (3.10, 2.55, 1.85), 'ink_cliff', sides=6, tiers=2, seed=79,
           lean=(0.20, -0.22), tilt_top=0.20, wobble=.030)

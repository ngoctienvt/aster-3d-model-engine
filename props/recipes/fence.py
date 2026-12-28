"""Tileable 1-meter village timber & lashed-bamboo fence segment.

Exact width: 1.00 m along X (-0.50 .. +0.50), exact height: 1.15 m (matches models.json height=1.15 at scale 1.0),
max 200 tris. Clean posts near both edges ensure every fence run terminates neatly with zero protruding rail ends.
"""
import math

NAME = 'fence'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .028
AO_DISTANCE = .38
AO_STRENGTH = .42


def build(k):
    k.begin('fence')
    # Primary weathered timber post near left edge (X=-0.43) + subtle mossy base collar.
    k.tube([(-0.43, 0.0, 0.0), (-0.425, 0.008, 0.58), (-0.42, -0.006, 1.15)],
           [0.064, 0.056, 0.048], 'ink_wood', segs_hi=16, segs_lo=5, wobble=.004)
    k.lathe([(0.0, 0.0), (0.095, 0.0), (0.082, 0.08), (0.058, 0.11), (0.0, 0.11)],
            'ink_cliff', segs_hi=14, segs_lo=5, center=(-0.43, 0.0, 0.0), cap_bot=False, cap_top=False)

    # Matching shorter timber picket near right edge (X=+0.43) so end of every fence run finishes cleanly!
    k.tube([(0.43, 0.006, 0.0), (0.435, 0.0, 0.54), (0.425, 0.006, 1.06)],
           [0.054, 0.048, 0.042], 'ink_wood', segs_hi=14, segs_lo=5, wobble=.004)

    # Center rustic bamboo/wood stave (X=0.0).
    k.tube([(0.0, 0.012, 0.0), (0.005, 0.0, 0.48), (-0.005, 0.008, 0.96)],
           [0.038, 0.035, 0.030], 'ink_wood_light', segs_hi=12, segs_lo=4, wobble=.003)

    # Two continuous horizontal split-timber rails spanning EXACTLY X = -0.50 .. +0.50 to tile seamlessly!
    for z, rad in ((0.34, 0.044), (0.86, 0.046)):
        k.tube([(-0.50, -0.038, z), (0.0, -0.040, z + 0.008), (0.50, -0.038, z)],
               [rad, rad * 0.96, rad], 'ink_wood_light', segs_hi=12, segs_lo=4, wobble=.003)

    if k.hi:
        for px in (-0.43, 0.0, 0.43):
            for z in (0.34, 0.86):
                k.rod((px, -0.02, z), (0.3, 1.0, 0.4), 0.068, 0.052, 'ink_rope', bevel=.005)

"""Dungeon Cover Ancient Root Stump (Gốc rễ chắn trong ải Đền Rễ Cổ).

Authored at base radius 1.00 m (diameter ~2.00 m), height ~2.15 m so ArenaScenery
scales XZ by Core's obstacle radius! Max 1,200 tris, 1 baked ink-wash material (512 px).
"""
import math

NAME = 'root_stump'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .060
AO_DISTANCE = .65
AO_STRENGTH = .48


def build(k):
    k.begin('root_stump')

    def stump_flute(theta, u):
        flare = max(0.0, 1.0 - u * 1.4)
        return 1.0 + 0.18 * flare * math.sin(theta * 5.0 + 0.5) + 0.08 * math.cos(theta * 3.0 - u * 3.0)

    # Gnarled ancient broken spirit-tree trunk base (r = 0.88 -> 0.58 m, Z = 0 .. 1.90 m).
    k.tube([(0.0, 0.0, 0.0), (0.04, -0.03, 0.72), (-0.05, 0.04, 1.42), (-0.02, 0.01, 1.92)],
           [0.88, 0.72, 0.62, 0.54], 'ink_bark', segs_hi=24, segs_lo=9, wobble=.020, flute=stump_flute, subdiv_hi=2)

    # Luminous jade spirit-heartwood disc nestled at the broken top of the stump (readable from overhead!).
    k.lathe([(0.0, 1.94), (0.38, 1.93), (0.42, 1.88), (0.0, 1.88)],
            'jade', segs_hi=16, segs_lo=7, cap_bot=False, cap_top=False)

    # 5 curling ancient roots arching out from the stump & clawing into the stone courtyard (staying within r ~ 1.05 m).
    for i in range(5):
        a = i * (2 * math.pi / 5) + 0.25 * math.sin(i * 1.7)
        ca, sa = math.cos(a), math.sin(a)
        ca2, sa2 = math.cos(a + 0.30), math.sin(a + 0.30)
        # Clawing arched root + jagged splintered upper wood spur reaching Z ~ 2.15 m!
        k.tube([(ca * 0.45, sa * 0.45, 1.15), (ca * 0.86, sa * 0.86, 0.55), (ca2 * 1.02, sa2 * 1.02, 0.10)],
               [0.24, 0.17, 0.09], 'ink_bark', segs_hi=12, segs_lo=5, wobble=.015)
        spur_h = 2.02 + 0.16 * ((i * 3) % 2)
        k.tube([(ca * 0.44, sa * 0.44, 1.55), (ca * 0.56, sa * 0.56, spur_h)],
               [0.14, 0.06], 'ink_bark', segs_hi=10, segs_lo=4, wobble=.010)

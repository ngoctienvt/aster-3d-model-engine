"""Dungeon Cover Stone Pillar (Trụ chắn trong ải Đền Rễ Cổ).

Authored at exact base radius 1.00 m (diameter 2.00 m), height 3.60 m so ArenaScenery
scales XZ by Core's obstacle radius while keeping exact height 3.60 m!
Max 900 tris, 1 baked ink-wash material (512 px).
"""
import math
from mathutils import Matrix

NAME = 'stone_pillar'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .055
AO_DISTANCE = .70
AO_STRENGTH = .46


def build(k):
    k.begin('stone_pillar')
    # Carved octagonal mossy stone pillar (base r = 1.00 m -> shaft r = 0.84 m -> stepped cap at 3.60 m).
    prof = [
        (0.0, 0.0), (1.00, 0.0), (0.98, 0.28), (0.90, 0.46),
        (0.84, 0.54), (0.78, 3.04), (0.96, 3.16), (0.98, 3.34),
        (0.84, 3.44), (0.82, 3.54), (0.0, 3.54),
    ]
    k.lathe(prof, 'ink_temple_stone', segs_hi=28, segs_lo=8, wobble=.012, cap_bot=False, cap_top=False)
    # Antique-gold diamond lotus plaque crowning the top cap (Z = 3.54 .. 3.62 m, readable from 50 deg overhead!).
    k.slab((0.0, 0.0, 3.57), (0.86, 0.86, 0.09), 'old_gold', bevel=.012, turn=Matrix.Rotation(math.pi / 4, 4, 'Z'))

    # Two twisted ancient roots coiling tightly around the lower half of the stone pillar (within r <= 1.05 m).
    for a0, z_top, dir_s in ((0.4, 2.15, 1.0), (3.5, 1.65, -1.0)):
        pts, rads = [], []
        for s in range(8):
            t = s / 7.0
            a = a0 + dir_s * t * 3.0
            r = 0.96 - 0.10 * t
            pts.append((r * math.cos(a), r * math.sin(a), 0.08 + t * (z_top - 0.08)))
            rads.append(0.15 * (1.0 - 0.52 * t))
        k.tube(pts, rads, 'ink_bark', segs_hi=12, segs_lo=5, wobble=.012, subdiv_hi=2)

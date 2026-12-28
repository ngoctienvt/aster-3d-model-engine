"""Tileable Ancient Temple Dungeon Wall Segment (Tường ải Đền Rễ Cổ).

Exact dimensions: length X = 7.50 m (-3.75 .. +3.75 m), thickness Y = 1.30 m, height Z = 2.80 m.
Connects seamlessly end-to-end; south wall is scaled to 0.7 m height in ArenaScenery so it never blocks the player.
Max 900 tris, 1 baked ink-wash material (768 px).
"""
import math

NAME = 'dungeon_wall'
TEXTURE = 768
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .055
AO_DISTANCE = .85
AO_STRENGTH = .46


def build(k):
    k.begin('dungeon_wall')
    # Stepped mossy stone plinth base (7.50 x 1.34 x 0.42 m, flat at Z=0).
    k.slab((0.0, 0.0, 0.21), (7.50, 1.34, 0.42), 'ink_cliff', bevel=.025, wobble=.012)
    # Main weathered temple stone wall core (7.50 x 1.20 x 2.08 m, Z = 0.40 .. 2.48 m).
    k.slab((0.0, 0.0, 1.44), (7.50, 1.20, 2.08), 'ink_temple_stone', bevel=.020, wobble=.010)

    if k.hi:
        # Staggered courses of large weathered stone ashlar masonry blocks baked cleanly onto both faces!
        for row in range(5):
            z = 0.62 + row * 0.40
            off = 0.45 if row % 2 == 1 else 0.0
            for col in range(8):
                x = -3.28 + col * 0.94 + off * (1 if col < 7 else -1)
                if abs(x) > 3.45:
                    continue
                mat = 'ink_temple_stone' if (row + col) % 2 == 0 else 'ink_cliff'
                for sy in (-1, 1):
                    k.slab((x, sy * 0.59, z), (0.88, 0.07, 0.36), mat, bevel=.016, wobble=.008)

    # Gently pitched overhanging ink-teal ceramic tiled coping cap (Z = 2.46 .. 2.80 m, width 1.54 m)!
    k.roof((0.0, 0.0, 2.44), (7.50, 1.52, 0.28), 'ink_tile',
           sag=0.06, eave_lift=0.0, thick=0.08, tile_cols=20,
           ridge_mat='ink_tile_trim', nu_lo=8, nv_lo=4)

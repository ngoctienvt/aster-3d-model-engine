"""Ancient Root Temple Gate (Cổng Đền Rễ Cổ — three-roof ink-wash stone & cedar Paifang).

Exact matching dimensions: two main pillars at X = +/-3.3 m, total span ~10.0 m, height ~6.2 m.
Max 6,000 tris, 2 materials:
  1) 'temple_gate' baked opaque stone, cedar, curved ink-teal tiles & ancient roots (1024 px)
  2) 'jade-glow' luminous emerald-jade rune strips, hanging spirit lamps & 3 plaque seals
"""
import math
from mathutils import Matrix

NAME = 'temple_gate'
TEXTURE = 1024
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .055
AO_DISTANCE = .90
AO_STRENGTH = .44


def _structure(k):
    k.begin('gate')
    for side in (-1, 1):
        px = 3.30 * side
        # Heavy mossy stepped stone plinth base at X = +/-3.3 m (Z = 0 .. 1.05 m).
        k.slab((px, 0.0, 0.34), (1.62, 1.62, 0.68), 'ink_temple_stone', bevel=.030, wobble=.012)
        k.slab((px, 0.0, 0.84), (1.32, 1.32, 0.36), 'ink_stone_dark', bevel=.022, wobble=.008)
        # Flanking mossy ancient crag stones & gnarled roots hugging the temple gate pillars!
        k.crag((px + side * 0.82, -0.45, 0.0), (0.95, 0.82, 0.62), 'ink_cliff', sides=6, tiers=2, seed=10 + side * 3, wobble=.014)
        k.tube([(px + side * 0.72, -0.42, 0.12), (px + side * 0.45, -0.45, 1.15),
                (px - side * 0.15, -0.46, 2.35), (px - side * 0.42, 0.10, 3.45)],
               [0.14, 0.11, 0.085, 0.055], 'ink_bark', segs_hi=12, segs_lo=5, wobble=.012)

        # Sturdy ancient cedar main pillar (Z = 0.95 .. 5.00 m) with antique-gold bronze collar rings.
        k.slab((px, 0.0, 2.95), (0.86, 0.86, 4.10), 'ink_wood', bevel=.025, wobble=.006)
        for rz in (1.06, 4.08, 4.66):
            k.slab((px, 0.0, rz), (1.02, 1.02, 0.18), 'old_gold', bevel=.012)
        # Dougong corbel brackets & angled lintel knee brace.
        k.slab((px, 0.0, 4.92), (1.16, 1.24, 0.24), 'ink_wood_dark', bevel=.014)
        k.tube([(px - side * 0.35, 0.0, 3.65), (px - side * 1.25, 0.0, 4.48)],
               [0.11, 0.09], 'ink_wood', segs_hi=12, segs_lo=5)

        # Side overhanging beam supporting the twin hanging jade spirit lamps (X = +/-4.70 m).
        k.tube([(px, 0.0, 4.30), (px + side * 1.55, 0.0, 4.24)], [0.11, 0.08], 'ink_wood', segs_hi=12, segs_lo=5)
        lx = px + side * 1.40
        k.slab((lx, 0.0, 4.10), (0.84, 0.84, 0.16), 'old_gold', bevel=.012)
        k.slab((lx, 0.0, 2.92), (0.72, 0.72, 0.14), 'ink_wood_dark', bevel=.010)
        # Small curved wing roof sheltering each hanging spirit lamp!
        k.roof((px + side * 1.15, 0.0, 4.28), (3.15, 2.05, 0.56), 'ink_tile',
               sag=0.15, eave_lift=0.16, thick=0.08, tile_cols=8,
               ridge_mat='ink_tile_trim', nu_lo=6, nv_lo=5)

    # Main upper cedar cross-beam & central carved stone-and-gold temple plaque (Z = 4.65 m).
    k.slab((0.0, 0.0, 4.78), (8.80, 0.92, 0.58), 'ink_wood', bevel=.020)
    k.slab((0.0, -0.54, 4.65), (2.72, 0.20, 1.20), 'old_gold', bevel=.016)
    k.slab((0.0, -0.62, 4.65), (2.46, 0.14, 0.98), 'ink_tile', bevel=.012)

    # Grand central curved ink-teal ceramic tiled roof (Z = 5.08 .. 6.22 m, span ~9.4 m).
    k.roof((0.0, 0.0, 5.08), (9.20, 3.25, 1.02), 'ink_tile',
           sag=0.17, eave_lift=0.26, thick=0.12, tile_cols=24,
           ridge_mat='ink_tile_trim', nu_lo=12, nv_lo=8)
    for side in (-1, 1):
        fx = 4.56 * side
        k.tube([(fx - side * 0.18, 0.0, 6.10), (fx + side * 0.10, 0.0, 6.26), (fx + side * 0.18, 0.0, 6.44)],
               [0.12, 0.095, 0.050], 'ink_tile_trim', segs_hi=14, segs_lo=6)
        k.rod((fx + side * 0.18, 0.0, 6.46), (side * 0.4, 0.0, 1.0), 0.06, 0.06, 'old_gold', bevel=.006)
    k.lathe([(0.0, 6.08), (0.26, 6.12), (0.20, 6.22), (0.0, 6.25)],
            'old_gold', segs_hi=18, segs_lo=8, cap_bot=False, cap_top=False)


def _jade_accents(k):
    k.begin('jade_glow', mat_name='jade-glow', cull=False,
            solid_mat={'color': (0.37, 0.85, 0.68, 1.0), 'emission': (0.20, 0.65, 0.48, 1.0), 'strength': 1.2, 'roughness': 0.7})
    for side in (-1, 1):
        px = 3.30 * side
        # Glowing vertical jade rune strip on front face (-Y -> Godot +Z) of each main pillar.
        k.slab((px, -0.45, 2.52), (0.14, 0.08, 2.36), 'jade', bevel=.008)
        # Hanging jade spirit lantern body under each wing roof (X = +/-4.70 m, Z = 3.50 m).
        lx = px + side * 1.40
        k.lathe([(0.0, 3.00), (0.26, 3.04), (0.33, 3.50), (0.26, 3.98), (0.0, 4.02)],
                'jade', segs_hi=16, segs_lo=8, center=(lx, 0.0, 0.0), cap_bot=False, cap_top=False)
    # 3 glowing jade diamond seals embossed on the central temple plaque!
    for i in (-1, 0, 1):
        k.slab((i * 0.68, -0.71, 4.65), (0.38, 0.09, 0.38), 'jade', bevel=.008,
               turn=Matrix.Rotation(math.pi / 4, 4, 'Y'))
    # Central jade lotus pearl crowning the roof ridge!
    k.lathe([(0.0, 6.22), (0.16, 6.32), (0.17, 6.44), (0.09, 6.54), (0.0, 6.60)],
            'jade', segs_hi=16, segs_lo=8, cap_bot=False, cap_top=False)


def build(k):
    _structure(k)
    _jade_accents(k)

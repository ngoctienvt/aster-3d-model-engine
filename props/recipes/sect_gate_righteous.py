"""Righteous Sect Paifang Archway & Banners (Thanh Mộc Tông / Chính Đạo).

Exact matching dimensions: two banner poles at X = +/-5.0 m, height 6.40 m;
archway roof around Z = 5.0..6.1 m; blank plaque board at Z = 4.68 m (Label3D draws title).
Max 6,000 tris, 1 baked ink-wash material, < 1.5 MB.
"""
import math
from mathutils import Matrix

NAME = 'sect_gate_righteous'
TEXTURE = 1024
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .055
AO_DISTANCE = .85
AO_STRENGTH = .42


def _pillars_and_beams(k):
    # Main archway pillars at X = +/-3.55 m resting on carved mossy stone drum plinths.
    for side in (-1, 1):
        px = 3.55 * side
        # Carved stepped stone drum base (đá tảng).
        base = [(0.0, 0.0), (0.64, 0.0), (0.60, 0.22), (0.50, 0.42), (0.42, 0.62), (0.34, 0.72), (0.0, 0.72)]
        k.lathe(base, 'ink_stone', segs_hi=28, segs_lo=10, center=(px, 0.0, 0.0), cap_bot=False, cap_top=False, wobble=.008)
        # Sturdy slightly tapered cedar main pillar.
        k.tube([(px, 0.0, 0.60), (px, 0.0, 2.80), (px, 0.0, 5.05)],
               [0.31, 0.28, 0.25], 'ink_wood', segs_hi=20, segs_lo=8, wobble=.005)
        # Carved wooden buttress drum brackets flanking pillar base (front & back).
        for sy in (-1, 1):
            k.slab((px, sy * 0.56, 0.68), (0.28, 0.62, 1.18), 'ink_stone_dark', bevel=.025, wobble=.008)
        # Dougong bracket corbel cluster at pillar capital.
        k.slab((px, 0.0, 4.78), (0.76, 0.92, 0.22), 'ink_wood_light', bevel=.012)
        k.slab((px, 0.0, 4.98), (0.94, 1.16, 0.20), 'ink_wood', bevel=.012)
        # Diagonal knee braces under main lintel.
        k.tube([(px - side * 0.16, 0.0, 3.65), (px - side * 1.05, 0.0, 4.30)],
               [0.10, 0.085], 'ink_wood', segs_hi=12, segs_lo=5)

    # Lower & upper carved cross-lintels spanning the archway.
    k.slab((0.0, 0.0, 4.26), (7.60, 0.42, 0.28), 'ink_wood', bevel=.015)
    k.slab((0.0, 0.0, 5.02), (8.20, 0.48, 0.30), 'ink_wood', bevel=.015)
    # Decorative vertical lattice struts between lower & upper lintels (framing the plaque).
    for x in (-2.75, 2.75):
        k.slab((x, 0.0, 4.64), (0.18, 0.26, 0.62), 'ink_wood_light', bevel=.008)

    # Blank carved wooden plaque board at Z = 4.66 m (NO painted text; Label3D draws sect title in front!).
    k.slab((0.0, -0.06, 4.66), (4.70, 0.24, 0.86), 'ink_cloth_jade', bevel=.015)
    for sz in (-1, 1):
        k.slab((0.0, -0.10, 4.66 + sz * 0.42), (4.82, 0.30, 0.10), 'ink_wood_light', bevel=.008)
    for sx in (-1, 1):
        k.slab((sx * 2.38, -0.10, 4.66), (0.14, 0.30, 0.94), 'ink_wood_light', bevel=.008)
        for sz in (-1, 1):
            k.slab((sx * 2.26, -0.16, 4.66 + sz * 0.36), (0.18, 0.08, 0.18), 'old_gold', bevel=.005)


def _curved_paifang_roof(k):
    # Grand central curved ink-teal tiled Paifang roof (Z = 5.08 .. 6.18 m).
    k.roof((0.0, 0.0, 5.08), (8.90, 3.05, 0.98), 'ink_tile',
           sag=0.17, eave_lift=0.28, thick=0.12, tile_cols=24,
           ridge_mat='ink_tile_trim', nu_lo=12, nv_lo=8)
    # Upturned dragon-scroll ridge finials + central jade & antique-gold lotus orb at the crest!
    for side in (-1, 1):
        fx = 4.42 * side
        k.tube([(fx - side * 0.18, 0.0, 6.08), (fx + side * 0.08, 0.0, 6.24), (fx + side * 0.18, 0.0, 6.42)],
               [0.12, 0.095, 0.050], 'ink_tile_trim', segs_hi=14, segs_lo=6)
        k.rod((fx + side * 0.18, 0.0, 6.44), (side * 0.4, 0.0, 1.0), 0.06, 0.06, 'old_gold', bevel=.006)
    # Central jade spirit pearl finial on antique gold lotus base.
    k.lathe([(0.0, 6.06), (0.24, 6.10), (0.18, 6.20), (0.0, 6.22)],
            'old_gold', segs_hi=18, segs_lo=8, cap_bot=False, cap_top=False)
    k.lathe([(0.0, 6.20), (0.15, 6.28), (0.16, 6.38), (0.09, 6.48), (0.0, 6.54)],
            'jade', segs_hi=18, segs_lo=8, cap_bot=False, cap_top=False)

    # Twin lower side wing eaves capping the outer shoulders (X = +/-4.25 m, Z = 4.46 m).
    for side in (-1, 1):
        k.roof((side * 4.25, 0.0, 4.42), (1.75, 1.90, 0.48), 'ink_tile',
               sag=0.14, eave_lift=0.14, thick=0.08, tile_cols=6,
               ridge_mat='ink_tile_trim', nu_lo=5, nv_lo=5)


def _banner_poles(k):
    # Twin tall 6.40 m sect banner poles at X = +/-5.00 m flying fluttering celadon-jade banners!
    for side in (-1, 1):
        bx = 5.00 * side
        # Mossy stone pole base at Z = 0.
        k.lathe([(0.0, 0.0), (0.42, 0.0), (0.36, 0.24), (0.24, 0.42), (0.0, 0.44)],
                'ink_stone', segs_hi=20, segs_lo=8, center=(bx, 0.0, 0.0), cap_bot=False, cap_top=False)
        # Tall slightly tapered wooden flagpole (Z = 0.35 .. 6.25 m) + antique gold spear finial to 6.42 m.
        k.tube([(bx, 0.0, 0.35), (bx, 0.0, 3.30), (bx, 0.0, 6.22)],
               [0.155, 0.132, 0.105], 'ink_wood', segs_hi=16, segs_lo=6)
        k.lathe([(0.0, 6.20), (0.13, 6.25), (0.09, 6.34), (0.0, 6.46)],
                'old_gold', segs_hi=14, segs_lo=6, center=(bx, 0.0, 0.0), cap_bot=False, cap_top=False)
        # Horizontal banner crossbar at Z = 5.84 m with gold end caps.
        k.tube([(bx - 1.08, 0.0, 5.84), (bx, 0.0, 5.86), (bx + 1.08, 0.0, 5.84)],
               [0.068, 0.078, 0.068], 'ink_wood_light', segs_hi=12, segs_lo=5)
        for dx in (-1.10, 1.10):
            k.rod((bx + dx, 0.0, 5.84), (dx, 0, 0), 0.082, 0.08, 'old_gold', bevel=.006)

        # Fluttering celadon-jade banner cloth (Z = 2.25 .. 5.82 m) with swallow-tail hem!
        def banner_fn(u, v, cx=bx, s=side):
            sx = (u - 0.5) * 2.0
            # Gently narrows slightly at bottom and notches into a graceful swallow-tail V
            x = cx + sx * (0.90 - 0.08 * v) + 0.08 * s * math.sin(v * math.pi)
            y = -0.14 - 0.22 * math.sin(v * math.pi * 1.15) - 0.06 * math.cos(sx * math.pi) * v
            notch = 0.38 * (1.0 - abs(sx)) * max(0.0, (v - 0.78) / 0.22)
            z = 5.80 - v * 3.55 + notch
            return (x, y, z)

        k.cloth(banner_fn, 'ink_cloth_jade', nu_hi=14, nv_hi=24, nu_lo=4, nv_lo=6,
                thick=0.045, detail_ripple=.012)
        # Antique-gold diamond sect emblem embossed on front of banner (no text!).
        k.slab((bx + 0.06 * side, -0.35, 4.35), (0.76, 0.08, 0.76), 'old_gold', bevel=.012,
               turn=Matrix.Rotation(math.pi / 4, 4, 'Y'))
        k.slab((bx + 0.06 * side, -0.38, 4.35), (0.40, 0.08, 0.40), 'jade', bevel=.010,
               turn=Matrix.Rotation(math.pi / 4, 4, 'Y'))


def build(k):
    k.begin('sect_gate_righteous')
    _pillars_and_beams(k)
    _curved_paifang_roof(k)
    _banner_poles(k)

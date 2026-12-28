"""Demonic Sect Obsidian-Plum Archway & Banners (Huyết Đằng Giáo / Ma Đạo).

Same footprint as righteous gate (banner poles at X = +/-5.0 m, height 6.40 m;
archway roof around Z = 5.0..6.2 m; blank plaque board at Z = 4.68 m) with a sharply
swept horned obsidian-plum tile roof, jagged dark-slate bases, ironwood pillars,
antique bronze spikes, and deep muted wine-crimson forked banners (NO glowing neon red!).
"""
import math
from mathutils import Matrix

NAME = 'sect_gate_demonic'
TEXTURE = 1024
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .055
AO_DISTANCE = .85
AO_STRENGTH = .45


def _pillars_and_beams(k):
    for side in (-1, 1):
        px = 3.55 * side
        # Jagged dark-slate shanshui stone outcrop plinths (angular crags, 0 ray misses!).
        k.crag((px, 0.0, 0.0), (1.42, 1.32, 0.78), 'ink_slate_dark', sides=7, tiers=3, seed=20 + side * 5, wobble=.015)
        k.crag((px + side * 0.52, -0.42, 0.0), (0.76, 0.66, 0.52), 'ink_slate_dark', sides=6, tiers=2, seed=31 + side * 3, wobble=.012)
        # Slightly canted gnarled dark ironwood main pillar.
        k.tube([(px, 0.0, 0.55), (px - side * 0.08, 0.02, 2.75), (px - side * 0.04, 0.0, 5.05)],
               [0.33, 0.28, 0.25], 'ink_wood_dark', segs_hi=20, segs_lo=8, wobble=.012)
        # Heavy dark-bronze banded iron rings around the pillars.
        for rz in (1.35, 3.15, 4.45):
            k.lathe([(0.27, rz - 0.08), (0.33, rz - 0.06), (0.33, rz + 0.06), (0.27, rz + 0.08)],
                    'ink_bronze', segs_hi=18, segs_lo=8, center=(px - side * 0.06, 0.0, 0.0), closed=True)
        # Sharp angled dark-wood bracket capitals & knee spurs.
        k.slab((px - side * 0.04, 0.0, 4.86), (0.98, 1.18, 0.24), 'ink_wood_dark', bevel=.012)
        k.tube([(px - side * 0.16, 0.0, 3.55), (px - side * 1.18, 0.0, 4.34)],
               [0.11, 0.08], 'ink_wood_dark', segs_hi=12, segs_lo=5)

    # Heavy dark-timber cross-lintels with sharp overhanging horn ends.
    k.slab((0.0, 0.0, 4.24), (7.80, 0.44, 0.30), 'ink_wood_dark', bevel=.015)
    k.slab((0.0, 0.0, 5.02), (8.40, 0.50, 0.32), 'ink_wood_dark', bevel=.015)

    # Blank dark wine-crimson lacquered name plaque at Z = 4.66 m (NO painted text; Label3D draws title!).
    k.slab((0.0, -0.06, 4.66), (4.70, 0.24, 0.86), 'ink_cloth_wine', bevel=.015)
    for sz in (-1, 1):
        k.slab((0.0, -0.10, 4.66 + sz * 0.42), (4.86, 0.30, 0.11), 'ink_wood_dark', bevel=.008)
    for sx in (-1, 1):
        k.slab((sx * 2.40, -0.10, 4.66), (0.16, 0.30, 0.96), 'ink_bronze', bevel=.008)
        for sz in (-1, 1):
            k.slab((sx * 2.26, -0.17, 4.66 + sz * 0.36), (0.20, 0.08, 0.20), 'old_gold', bevel=.005,
                   turn=Matrix.Rotation(math.pi / 4, 4, 'Y'))


def _horned_demonic_roof(k):
    # Dramatically swept obsidian-plum tiled roof with sharply upturned horned corner eaves!
    k.roof((0.0, 0.0, 5.06), (9.10, 3.15, 1.06), 'ink_tile_demonic',
           sag=0.22, eave_lift=0.40, thick=0.12, tile_cols=24,
           ridge_mat='ink_bronze', nu_lo=12, nv_lo=8)
    # Curved twin dark-bronze horn finials sweeping upward at ridge ends.
    for side in (-1, 1):
        fx = 4.50 * side
        k.tube([(fx - side * 0.22, 0.0, 6.14), (fx + side * 0.14, 0.0, 6.38),
                (fx + side * 0.34, 0.0, 6.68), (fx + side * 0.24, 0.0, 6.84)],
               [0.14, 0.11, 0.065, 0.025], 'ink_bronze', segs_hi=14, segs_lo=6)
    # Central dark-bronze spiked crescent ornament at peak (Z = 6.20 .. 6.65 m).
    k.tube([(-0.42, 0.0, 6.56), (-0.22, 0.0, 6.24), (0.0, 0.0, 6.16), (0.22, 0.0, 6.24), (0.42, 0.0, 6.56)],
           [0.032, 0.068, 0.085, 0.068, 0.032], 'ink_bronze', segs_hi=14, segs_lo=6)
    k.rod((0.0, 0.0, 6.38), (0, 0, 1), 0.055, 0.28, 'old_gold', bevel=.005)

    # Sharp side wing eaves (X = +/-4.28 m).
    for side in (-1, 1):
        k.roof((side * 4.28, 0.0, 4.40), (1.85, 1.95, 0.54), 'ink_tile_demonic',
               sag=0.20, eave_lift=0.24, thick=0.08, tile_cols=6,
               ridge_mat='ink_bronze', nu_lo=5, nv_lo=5)


def _banner_poles(k):
    # Twin tall 6.40 m spiked ironwood banner poles at X = +/-5.00 m with deep wine-crimson tattered banners!
    for side in (-1, 1):
        bx = 5.00 * side
        k.crag((bx, 0.0, 0.0), (1.02, 0.94, 0.56), 'ink_slate_dark', sides=6, tiers=2, seed=50 + side * 7, wobble=.012)
        k.tube([(bx, 0.0, 0.40), (bx + side * 0.04, 0.0, 3.30), (bx, 0.0, 6.18)],
               [0.16, 0.135, 0.105], 'ink_wood_dark', segs_hi=16, segs_lo=6, wobble=.008)
        # Sharp dark-bronze halberd-blade pole tip rising to 6.48 m.
        k.lathe([(0.0, 6.16), (0.14, 6.24), (0.07, 6.36), (0.0, 6.52)],
                'ink_bronze', segs_hi=14, segs_lo=6, center=(bx, 0.0, 0.0), cap_bot=False, cap_top=False)
        # Angled horned crossbar at Z = 5.84 m.
        k.tube([(bx - 1.16, 0.0, 5.94), (bx, 0.0, 5.84), (bx + 1.16, 0.0, 5.94)],
               [0.055, 0.082, 0.055], 'ink_bronze', segs_hi=12, segs_lo=5)

        # Deep muted wine-crimson banner cloth tapering sharply into twin jagged tails (Z = 2.15 .. 5.82 m).
        def banner_fn(u, v, cx=bx, s=side):
            sx = (u - 0.5) * 2.0
            taper = 0.92 - 0.22 * v
            x = cx + sx * taper + 0.12 * s * math.sin(v * math.pi * 1.1)
            y = -0.14 - 0.25 * math.sin(v * math.pi * 1.2) - 0.07 * math.cos(sx * math.pi) * v
            jag = 0.58 * (1.0 - abs(sx)) * max(0.0, (v - 0.72) / 0.28)
            z = 5.82 - v * 3.68 + jag
            return (x, y, z)

        k.cloth(banner_fn, 'ink_cloth_wine', nu_hi=14, nv_hi=24, nu_lo=4, nv_lo=6,
                thick=0.045, detail_ripple=.014)
        # Angular antique-bronze & gold diamond crest on banner front (no text!).
        k.slab((bx + 0.08 * side, -0.36, 4.35), (0.82, 0.08, 0.82), 'ink_bronze', bevel=.012,
               turn=Matrix.Rotation(math.pi / 4, 4, 'Y'))
        k.slab((bx + 0.08 * side, -0.40, 4.35), (0.44, 0.08, 0.44), 'old_gold', bevel=.010,
               turn=Matrix.Rotation(math.pi / 4, 4, 'Y'))


def build(k):
    k.begin('sect_gate_demonic')
    _pillars_and_beams(k)
    _horned_demonic_roof(k)
    _banner_poles(k)

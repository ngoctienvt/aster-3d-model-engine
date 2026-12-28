"""Thanh Moc Ink-Wash Courtyard Residence (variant 1 — two-tier curved tiled roof hall).

Footprint: ~9.4 x 7.6 m (matches collision radius 4.5 m), height ~8.2 m.
Max 5,000 tris, 1 baked ink-wash material (1024 px, < 1.5 MB).
Front faces -Y (becomes +Z toward camera in Godot).
"""
import math
from mathutils import Matrix

NAME = 'house'
TEXTURE = 1024
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .065
AO_DISTANCE = 1.05
AO_STRENGTH = .44


def _foundation(k):
    # Raised mossy stepped stone courtyard terrace (Z = 0 .. 0.68 m).
    k.slab((0.0, 0.0, 0.22), (9.00, 7.10, 0.44), 'ink_cliff', bevel=.030, wobble=.012)
    k.slab((0.0, 0.0, 0.54), (8.60, 6.70, 0.26), 'ink_bridge_stone', bevel=.025, wobble=.010)
    # Front stone entry stairs descending smoothly to Z=0 at Y = -3.65 m.
    for i, (y, z, d, h) in enumerate(((-3.45, 0.46, 0.55, 0.22), (-3.80, 0.28, 0.60, 0.22), (-4.12, 0.10, 0.56, 0.20))):
        k.slab((0.0, y, z), (2.45, d, h), 'ink_bridge_stone', bevel=.016, wobble=.008)
    for sx in (-1, 1):
        k.slab((sx * 1.36, -3.78, 0.34), (0.28, 1.35, 0.68), 'ink_cliff', bevel=.018)
        k.crag((sx * 4.55, -3.35, 0.0), (1.15, 0.95, 0.56), 'ink_cliff', sides=6, tiers=2, seed=10 + sx * 5, wobble=.015)


def _walls_and_porch(k):
    # Main ground-floor hall body (W = 7.40, D = 5.40, Z = 0.66 .. 3.52 m): warm Xuan-plaster + dark cedar frame!
    k.slab((0.0, 0.15, 2.09), (7.40, 5.40, 2.86), 'ink_cloth_cream', bevel=.020, wobble=.008)
    # Lower stone wainscot dado skirting around base of plaster walls.
    k.slab((0.0, 0.15, 0.98), (7.52, 5.52, 0.66), 'ink_bridge_stone', bevel=.018)

    # Corner & verandah cedar pillars supporting the lower eave roof.
    for sx in (-1, 1):
        for px in (sx * 3.65, sx * 1.55):
            k.tube([(px, -2.95, 0.62), (px, -2.95, 3.50)], [0.16, 0.14], 'ink_wood', segs_hi=14, segs_lo=6)
        for py in (-2.55, 0.15, 2.85):
            k.tube([(sx * 3.72, py, 0.62), (sx * 3.72, py, 3.52)], [0.17, 0.15], 'ink_wood', segs_hi=14, segs_lo=6)
        # Carved wooden verandah side railings on front porch.
        k.slab((sx * 2.60, -2.95, 1.24), (1.95, 0.12, 0.12), 'ink_wood', bevel=.008)
        k.slab((sx * 2.60, -2.95, 0.94), (1.95, 0.09, 0.48), 'ink_wood_light', bevel=.006)
        # Two warm paper porch lanterns flanking the doorway (Z = 2.85 m)!
        lx = sx * 1.55
        k.lathe([(0.0, 2.62), (0.16, 2.68), (0.20, 2.88), (0.15, 3.08), (0.0, 3.12)],
                'ink_paper_warm', segs_hi=16, segs_lo=7, center=(lx, -3.12, 0.0), cap_bot=False, cap_top=False)
        k.lathe([(0.0, 3.12), (0.24, 3.10), (0.12, 3.22), (0.0, 3.25)],
                'ink_tile', segs_hi=14, segs_lo=6, center=(lx, -3.12, 0.0), cap_bot=False, cap_top=False)

    # Front wooden double doors + warm backlit paper lattice windows!
    k.slab((0.0, -2.56, 1.88), (1.85, 0.14, 2.35), 'ink_wood', bevel=.012)
    k.slab((0.0, -2.62, 1.88), (1.60, 0.08, 2.12), 'ink_wood_dark', bevel=.010)
    for sx in (-1, 1):
        k.rod((sx * 0.24, -2.68, 1.82), (0, -1, 0), 0.08, 0.04, 'old_gold', bevel=.005)
        # Front warm paper lattice windows flanking the door.
        k.slab((sx * 2.55, -2.56, 2.15), (1.32, 0.12, 1.24), 'ink_wood', bevel=.010)
        k.slab((sx * 2.55, -2.60, 2.15), (1.12, 0.08, 1.04), 'ink_paper_warm', bevel=.006)
        if k.hi:
            for d in (-0.28, 0.28):
                k.slab((sx * 2.55 + d, -2.64, 2.15), (0.05, 0.04, 1.04), 'ink_wood_dark', bevel=.003)
                k.slab((sx * 2.55, -2.64, 2.15 + d), (1.12, 0.04, 0.05), 'ink_wood_dark', bevel=.003)
        # Side wall windows.
        k.slab((sx * 3.72, 0.15, 2.25), (0.12, 1.75, 1.24), 'ink_wood', bevel=.010)
        k.slab((sx * 3.76, 0.15, 2.25), (0.08, 1.52, 1.04), 'ink_paper_warm', bevel=.006)

    # Upper clerestory / second-floor loft wall (W = 5.40, D = 3.60, Z = 3.85 .. 5.45 m).
    k.slab((0.0, 0.15, 4.65), (5.40, 3.60, 1.62), 'ink_cloth_cream', bevel=.018)
    for sx in (-1, 1):
        k.slab((sx * 2.72, 0.15, 4.65), (0.18, 3.72, 1.66), 'ink_wood', bevel=.010)
    k.slab((0.0, -1.67, 4.72), (3.45, 0.12, 0.96), 'ink_wood', bevel=.010)
    k.slab((0.0, -1.71, 4.72), (3.18, 0.08, 0.76), 'ink_paper_warm', bevel=.006)
    if k.hi:
        for i in range(-2, 3):
            k.slab((i * 0.62, -1.75, 4.72), (0.06, 0.04, 0.78), 'ink_wood_dark', bevel=.003)


def _two_tier_roofs(k):
    # Lower overhanging curved ceramic-tile verandah skirt roof (Z = 3.42 .. 4.55 m).
    k.roof((0.0, -0.05, 3.42), (9.65, 7.65, 1.12), 'ink_tile',
           sag=0.14, eave_lift=0.26, thick=0.11, tile_cols=22,
           ridge_mat='ink_tile_trim', nu_lo=10, nv_lo=8)

    # Grand upper curved main Chinese gable roof (Z = 5.36 .. 7.52 m, upturned corner eaves!).
    k.roof((0.0, 0.15, 5.36), (8.20, 6.15, 2.15), 'ink_tile',
           sag=0.18, eave_lift=0.38, thick=0.13, tile_cols=22,
           ridge_mat='ink_tile_trim', nu_lo=12, nv_lo=8)

    # Gable end timber fascia fill computed strictly below the concave roof soffit z_roof(t) - 0.16 m.
    # For z0=5.36, h=2.15, sag=0.18, hy=3.075:
    #   t=0.50 (d=3.08): z_roof=6.05 -> cap at 5.88
    #   t=0.32 (d=1.96): z_roof=6.49 -> cap at 6.32
    #   t=0.16 (d=0.98): z_roof=6.96 -> cap at 6.78
    for sx in (-1, 1):
        gx = sx * 2.70
        for d, z_bot, z_top in ((3.10, 5.32, 5.86), (1.95, 5.80, 6.30), (0.96, 6.24, 6.76)):
            k.slab((gx, 0.15, (z_bot + z_top) * 0.5), (0.16, d, z_top - z_bot), 'ink_wood', bevel=.010)
        # Upturned roof ridge finials (đầu đao / kìm nóc) + antique gold tips!
        fx = sx * 4.08
        k.tube([(fx - sx * 0.24, 0.15, 7.55), (fx + sx * 0.10, 0.15, 7.78), (fx + sx * 0.22, 0.15, 8.05)],
               [0.14, 0.11, 0.055], 'ink_tile_trim', segs_hi=14, segs_lo=6)
        k.rod((fx + sx * 0.22, 0.15, 8.08), (sx * 0.35, 0.0, 1.0), 0.068, 0.07, 'old_gold', bevel=.006)
    # Central antique-gold & stone roof ridge lotus finial (Z = 7.65 .. 8.18 m).
    k.lathe([(0.0, 7.58), (0.28, 7.64), (0.18, 7.82), (0.20, 7.98), (0.0, 8.16)],
            'old_gold', segs_hi=16, segs_lo=6, center=(0.0, 0.15, 0.0), cap_bot=False, cap_top=False)


def build(k):
    k.begin('house')
    _foundation(k)
    _walls_and_porch(k)
    _two_tier_roofs(k)

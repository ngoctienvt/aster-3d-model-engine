"""Thanh Moc Ink-Wash Timber Cottage with Side Pavilion Wing (variant 2).

Distinct L-shaped cross-gable silhouette from house.py: main hall + protruding front-left
curved entrance porch, circular moon-window, courtyard garden bench & stone steps.
Footprint: ~9.2 x 7.8 m (matches collision radius 4.5 m), height ~7.6 m.
Max 5,000 tris, 1 baked ink-wash material (1024 px, < 1.5 MB).
"""
import math
from mathutils import Matrix

NAME = 'house_2'
TEXTURE = 1024
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .065
AO_DISTANCE = 1.05
AO_STRENGTH = .44


def _foundation(k):
    # Main stone foundation + protruding L-wing porch terrace (Z = 0 .. 0.62 m).
    k.slab((0.35, 0.35, 0.28), (8.20, 6.20, 0.56), 'ink_cliff', bevel=.030, wobble=.012)
    k.slab((-2.15, -2.55, 0.28), (3.45, 2.75, 0.56), 'ink_bridge_stone', bevel=.025, wobble=.010)
    # Front steps descending from the side porch wing.
    for y, z, d in ((-4.02, 0.36, 0.45), (-4.38, 0.14, 0.48)):
        k.slab((-2.15, y, z), (2.10, d, 0.26), 'ink_bridge_stone', bevel=.014)
    # Mossy courtyard garden stones tucked into the inner L-corner.
    k.crag((3.95, -2.85, 0.0), (1.35, 1.15, 0.72), 'ink_cliff', sides=6, tiers=2, seed=33, wobble=.018)
    k.crag((2.65, -3.15, 0.0), (0.85, 0.75, 0.42), 'ink_cliff', sides=5, tiers=2, seed=44, wobble=.012)


def _walls(k):
    # Main timber-framed plaster hall (W = 7.40, D = 5.30, Z = 0.56 .. 4.35 m).
    k.slab((0.35, 0.35, 2.45), (7.40, 5.30, 3.80), 'ink_cloth_cream', bevel=.020, wobble=.008)
    k.slab((0.35, 0.35, 0.92), (7.52, 5.42, 0.72), 'ink_bridge_stone', bevel=.018)
    # Dark cedar corner posts & mid-wall horizontal timber tie beam.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.tube([(0.35 + sx * 3.72, 0.35 + sy * 2.66, 0.54), (0.35 + sx * 3.72, 0.35 + sy * 2.66, 4.38)],
                   [0.18, 0.16], 'ink_wood', segs_hi=14, segs_lo=6)
    k.slab((0.35, -2.32, 3.85), (7.65, 0.18, 0.24), 'ink_wood', bevel=.010)

    # Protruding front-left entrance pavilion porch posts & railings (X = -2.15, Y = -2.60).
    for sx in (-1, 1):
        px = -2.15 + sx * 1.45
        k.tube([(px, -3.72, 0.54), (px, -3.72, 3.25)], [0.15, 0.13], 'ink_wood', segs_hi=12, segs_lo=6)
        k.tube([(px, -3.72, 3.10), (px, -2.32, 3.15)], [0.10, 0.10], 'ink_wood', segs_hi=10, segs_lo=5)
    # Warm doorway + glowing paper lantern hanging inside the porch arch!
    k.slab((-2.15, -2.34, 1.78), (1.58, 0.14, 2.25), 'ink_wood_dark', bevel=.012)
    k.lathe([(0.0, 2.42), (0.16, 2.48), (0.21, 2.70), (0.15, 2.90), (0.0, 2.94)],
            'ink_paper_warm', segs_hi=14, segs_lo=7, center=(-2.15, -3.35, 0.0), cap_bot=False, cap_top=False)

    # Iconic circular wooden moon-window (nguyệt môn) on the front-right plaster wall!
    wx, wy, wz = 1.85, -2.34, 2.30
    k.lathe([(0.0, 0.0), (0.98, 0.0), (0.98, 0.14), (0.0, 0.14)],
            'ink_wood', segs_hi=24, segs_lo=10, center=(wx, wy, wz),
            turn=Matrix.Rotation(math.pi / 2, 4, 'X'), cap_bot=False, cap_top=False)
    k.lathe([(0.0, 0.04), (0.82, 0.04), (0.82, 0.18), (0.0, 0.18)],
            'ink_paper_warm', segs_hi=20, segs_lo=10, center=(wx, wy - 0.02, wz),
            turn=Matrix.Rotation(math.pi / 2, 4, 'X'), cap_bot=False, cap_top=False)
    if k.hi:
        # Crossed wooden moon-window lattice bars baked onto the warm paper pane.
        k.slab((wx, wy - 0.12, wz), (1.60, 0.05, 0.06), 'ink_wood_dark', bevel=.003)
        k.slab((wx, wy - 0.12, wz), (0.06, 0.05, 1.60), 'ink_wood_dark', bevel=.003)
    # Warm side wall windows.
    for sx in (-1, 1):
        k.slab((0.35 + sx * 3.74, 0.35, 2.35), (0.12, 1.95, 1.25), 'ink_wood', bevel=.010)
        k.slab((0.35 + sx * 3.78, 0.35, 2.35), (0.08, 1.70, 1.04), 'ink_paper_warm', bevel=.006)


def _cross_gable_roofs(k):
    # Main sweeping curved ink-teal ceramic tiled roof (Z = 4.25 .. 7.15 m).
    k.roof((0.35, 0.35, 4.22), (9.45, 7.15, 2.65), 'ink_tile',
           sag=0.18, eave_lift=0.40, thick=0.13, tile_cols=24,
           ridge_mat='ink_tile_trim', nu_lo=12, nv_lo=8)
    # Gable timber fill computed strictly below the concave roof soffit z_roof(t) - 0.18 m.
    # For z0=4.22, h=2.65, sag=0.18, hy=3.575:
    #   t=0.56 (d=4.00): z_roof=4.91 -> cap at 4.72
    #   t=0.36 (d=2.56): z_roof=5.48 -> cap at 5.28
    #   t=0.18 (d=1.28): z_roof=6.11 -> cap at 5.90
    for sx in (-1, 1):
        gx = 0.35 + sx * 3.66
        for d, z_bot, z_top in ((4.00, 4.20, 4.72), (2.56, 4.66, 5.28), (1.28, 5.22, 5.90)):
            k.slab((gx, 0.35, (z_bot + z_top) * 0.5), (0.16, d, z_top - z_bot), 'ink_wood', bevel=.010)
        # Upturned ridge finials + gold caps.
        fx = 0.35 + sx * 4.70
        k.tube([(fx - sx * 0.24, 0.35, 6.95), (fx + sx * 0.12, 0.35, 7.22), (fx + sx * 0.24, 0.35, 7.52)],
               [0.14, 0.11, 0.055], 'ink_tile_trim', segs_hi=14, segs_lo=6)
        k.rod((fx + sx * 0.24, 0.35, 7.56), (sx * 0.35, 0.0, 1.0), 0.068, 0.07, 'old_gold', bevel=.006)

    # Intersecting front-left entrance porch curved roof (rotated 90 deg so its gable faces -Y camera!).
    # Build via cloth + ridge beam aligned along Y so the porch gable overhangs cleanly toward the street!
    cx, cy, cz = -2.15, -3.05, 3.18
    wx, dy, hz = 4.15, 2.95, 1.18
    hx, hy = wx * 0.5, dy * 0.5

    def porch_roof(u, v):
        # u along Y (front-to-back), v across X (left eave -> ridge -> right eave)
        sy = (u - 0.5) * 2.0
        sx = (v - 0.5) * 2.0
        t = abs(sx)
        curve = (1.0 - t) ** 1.48
        corner = (sy * sy) * (t * t) * 0.22
        return (cx + sx * hx, cy + sy * hy, cz + hz * curve + corner)

    k.cloth(porch_roof, 'ink_tile', nu_hi=18, nv_hi=22, nu_lo=6, nv_lo=8, thick=0.10)
    # Porch ridge beam running front-to-back + front upturned finial!
    rpts = [(cx, cy - hy + i * dy / 6, cz + hz + 0.08 + 0.05 * ((i / 3 - 1) ** 2)) for i in range(7)]
    k.tube(rpts, [0.095 if i in (0, 6) else 0.072 for i in range(7)], 'ink_tile_trim', segs_hi=12, segs_lo=5)
    k.rod((cx, cy - hy - 0.04, cz + hz + 0.18), (0.0, -0.5, 1.0), 0.055, 0.06, 'old_gold', bevel=.005)
    # Porch front gable wood fill strictly below curved porch roof soffit.
    # At sx=0.45 (w=1.86): z_porch = 3.18 + 1.18 * 0.55^1.48 = 3.67 -> cap at 3.54
    # At sx=0.22 (w=0.92): z_porch = 3.18 + 1.18 * 0.78^1.48 = 4.00 -> cap at 3.86
    k.slab((cx, cy - hy + 0.42, 3.36), (1.84, 0.14, 0.36), 'ink_wood', bevel=.008)
    k.slab((cx, cy - hy + 0.42, 3.68), (0.90, 0.14, 0.34), 'ink_wood', bevel=.008)


def build(k):
    k.begin('house_2')
    _foundation(k)
    _walls(k)
    _cross_gable_roofs(k)

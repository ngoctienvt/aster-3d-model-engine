"""Cultivation Together — Sect Kitchen / Stove Pavilion (2x1 tiles = 3.0m x 1.5m).

Matches Art Style Bible assets.png top-center: open-front cooking pavilion with stone plinth,
whitewashed chimney on +X, dual brick/plaster hearth (bamboo steamer + dark iron wok + firewood),
wooden prep table with bowls, clay water jar, and curved ink-teal tiled roof (separate 'roof' part).
"""
import math
from mathutils import Matrix

NAME = 'ct_stove'
TEXTURE = 768
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .040
AO_DISTANCE = .55
AO_STRENGTH = .42
FOOTPRINT = (2, 1)
TILE_SPAN = 1.5


def build(k):
    k.begin('body')
    # Warm flagstone plinth resting cleanly at Z=0 (2.86m x 1.38m).
    k.slab((0.0, 0.0, 0.05), (2.86, 1.38, 0.10), 'ql_stone', bevel=.012, wobble=.004)

    # 4 corner timber columns + rear crossbeams.
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = sx * 1.24, sy * 0.56
            k.slab((px, py, 0.13), (0.16, 0.16, 0.06), 'ql_stone_dark', bevel=.006)
            k.tube([(px, py, 0.15), (px, py, 1.66)], [0.066, 0.058], 'ql_wood', segs_hi=14, segs_lo=6)

    # Top timber tie beams & eaves beams.
    for sy in (-1, 1):
        k.tube([(-1.36, sy * 0.56, 1.60), (1.36, sy * 0.56, 1.60)], 0.052, 'ql_wood', segs_hi=12, segs_lo=6)
    for sx in (-1, 1):
        k.tube([(sx * 1.24, -0.64, 1.62), (sx * 1.24, 0.64, 1.62)], 0.054, 'ql_wood', segs_hi=12, segs_lo=6)

    # Back partial whitewashed wall (+Y) + right plaster wall (+X) behind hearth.
    k.slab((0.08, 0.56, 0.88), (2.36, 0.10, 1.48), 'ql_plaster', bevel=.006)
    k.slab((1.24, 0.08, 0.88), (0.12, 0.94, 1.48), 'ql_plaster', bevel=.006)

    # Dual clay/plaster stove hearth block (center-right) + glowing firebox niche.
    k.slab((0.18, 0.12, 0.42), (1.42, 0.68, 0.64), 'ql_plaster', bevel=.012, wobble=.004)
    # Recessed dark firebox openings facing -Y (front) + firewood logs & ember glow.
    for fx in (-0.18, 0.50):
        k.slab((fx, -0.20, 0.28), (0.34, 0.12, 0.28), 'ql_iron', bevel=.006)
    # Stacked firewood billets in right firebox niche.
    for ox, oz in ((0.44, 0.21), (0.52, 0.21), (0.48, 0.28)):
        k.tube([(ox, -0.28, oz), (ox, -0.10, oz)], 0.036, 'ql_wood_light', segs_hi=10, segs_lo=5)
    # Warm ember glow in left firebox.
    k.slab((-0.18, -0.22, 0.22), (0.24, 0.08, 0.12), 'ql_cinnabar', bevel=.008)

    # Bamboo steamer basket (xửng hấp) on left burner!
    k.lathe([(0.0, 0.74), (0.23, 0.74), (0.24, 1.02), (0.22, 1.06), (0.0, 1.08)],
            'ql_wood_light', segs_hi=24, segs_lo=10, center=(-0.18, 0.12, 0.0), closed=True)
    # Iron steamer bands.
    for bz in (0.82, 0.94):
        k.lathe([(0.242, bz - 0.012), (0.252, bz - 0.012), (0.252, bz + 0.012), (0.242, bz + 0.012)],
                'ql_wood_dark', segs_hi=20, segs_lo=8, center=(-0.18, 0.12, 0.0))

    # Wide dark-iron wok on right burner!
    k.lathe([(0.0, 0.73), (0.14, 0.74), (0.27, 0.86), (0.25, 0.87), (0.13, 0.77), (0.0, 0.76)],
            'ql_iron', segs_hi=24, segs_lo=10, center=(0.50, 0.12, 0.0), cap_bot=False, cap_top=False)

    # Tapered whitewashed chimney rising on right (+X) side past roof line!
    k.lathe([(0.26, 0.65), (0.22, 1.75), (0.18, 2.38), (0.21, 2.42), (0.21, 2.50), (0.14, 2.50), (0.14, 2.38)],
            'ql_plaster', segs_hi=4, segs_lo=4, center=(1.04, 0.22, 0.0),
            turn=Matrix.Rotation(math.pi / 4, 4, 'Z'), closed=True)
    k.slab((1.04, 0.22, 2.52), (0.34, 0.34, 0.08), 'ql_stone_dark', bevel=.006)

    # Wooden prep table on front-left (-X, -Y) with bowls & greens.
    tx, ty = -0.90, -0.18
    k.slab((tx, ty, 0.60), (0.76, 0.44, 0.06), 'ql_wood_light', bevel=.006)
    k.slab((tx, ty, 0.28), (0.68, 0.36, 0.04), 'ql_wood', bevel=.004)
    for lx in (-0.32, 0.32):
        for ly in (-0.17, 0.17):
            k.slab((tx + lx, ty + ly, 0.34), (0.055, 0.055, 0.50), 'ql_wood_dark', bevel=.004)
    # Ceramic bowl + jade greens platter on prep table.
    k.lathe([(0.0, 0.63), (0.07, 0.63), (0.11, 0.72), (0.095, 0.72), (0.06, 0.65), (0.0, 0.65)],
            'ql_plaster', segs_hi=16, segs_lo=8, center=(tx + 0.16, ty, 0.0), cap_bot=False, cap_top=False)
    k.lathe([(0.0, 0.63), (0.12, 0.63), (0.14, 0.71), (0.0, 0.73)],
            'ql_bamboo', segs_hi=16, segs_lo=8, center=(tx - 0.16, ty, 0.0), closed=True)

    # Large terracotta water/oil jar at front-right corner.
    k.lathe([(0.0, 0.10), (0.15, 0.10), (0.21, 0.32), (0.19, 0.50), (0.12, 0.58), (0.14, 0.63), (0.0, 0.62)],
            'ql_wood_dark', segs_hi=20, segs_lo=8, center=(1.08, -0.36, 0.0), closed=True)

    # Hanging dried chilies & woven basket on left beam (cinnabar accent!).
    k.slab((-0.88, -0.46, 1.32), (0.08, 0.08, 0.24), 'ql_cinnabar', bevel=.015)

    # Separate curved ink-teal tiled roof for cutaway/fading.
    k.begin('roof')
    k.roof((0.0, 0.0, 1.60), (3.32, 1.84, 0.68), 'ql_tile',
           sag=0.16, eave_lift=0.13, thick=0.075, tile_cols=22,
           ridge_mat='ql_tile_trim', nu_lo=10, nv_lo=6)
    for side in (-1, 1):
        fx = 1.65 * side
        k.tube([(fx - side * 0.06, 0.0, 2.29), (fx + side * 0.06, 0.0, 2.42)],
               [0.055, 0.032], 'ql_tile_trim', segs_hi=10, segs_lo=5)
        k.rod((fx + side * 0.07, 0.0, 2.44), (side * 0.3, 0.0, 1.0), 0.030, 0.036, 'ql_gold', bevel=.004)
    for side in (-1, 1):
        k.slab((1.24 * side, 0.0, 1.84), (0.09, 0.88, 0.34), 'ql_plaster', bevel=.006)

"""Ancient Thanh Moc village stone well with curved ceramic-tile pavilion roof.

Footprint: stone base ~3.05 m diameter (collision radius 1.35 m), height ~3.20 m.
Front faces -Y (becomes +Z toward the camera in Godot).
"""
import math
from mathutils import Matrix, Vector

NAME = 'well'
TEXTURE = 768
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .045
AO_DISTANCE = .65
AO_STRENGTH = .44


def _stone_base(k):
    # Flat mossy circular stone plinth resting cleanly at Z=0.
    k.lathe([(1.54, 0.0), (1.50, 0.06), (1.44, 0.14), (1.36, 0.16), (0.80, 0.16), (0.80, 0.0)],
            'ink_stone_dark', segs_hi=48, segs_lo=16, wobble=.008, closed=True)
    if k.hi:
        # Individual weathered paving slabs around the plinth perimeter (baked into base).
        n = 16
        for i in range(n):
            a = 2 * math.pi * i / n + 0.03 * math.sin(i * 2.1)
            r = 1.24
            mat = 'ink_stone' if i % 2 == 0 else 'ink_stone_dark'
            k.stone((r * math.cos(a), r * math.sin(a), 0.085), (0.54, 0.44, 0.17),
                    mat, cuts=6, seed=i + 11, wobble=.008, flat_bottom=True,
                    turn=Matrix.Rotation(a, 4, 'Z'))

    # Main carved circular stone well curb (outer radius ~1.04 m, inner ~0.78 m, height 0.94 m).
    curb_profile = [
        (1.10, 0.14), (1.07, 0.24), (1.03, 0.80), (1.13, 0.84),
        (1.14, 0.92), (1.08, 0.96), (0.80, 0.96), (0.76, 0.90),
        (0.76, 0.14),
    ]
    k.lathe(curb_profile, 'ink_stone', segs_hi=48, segs_lo=16, wobble=.006, closed=True)
    if k.hi:
        # Two tight staggered courses of hand-dressed limestone ashlar blocks with narrow crisp mortar seams.
        for row, (z, h, r, off) in enumerate(((0.34, 0.34, 1.03, 0.0), (0.66, 0.31, 1.02, math.pi / 12))):
            for i in range(12):
                a = 2 * math.pi * i / 12 + off
                mat = 'ink_stone' if (i + row) % 2 == 0 else 'ink_stone_dark'
                k.slab((r * math.cos(a), r * math.sin(a), z), (0.28, 0.53, h - 0.015),
                       mat, bevel=.012, wobble=.005, turn=Matrix.Rotation(a, 4, 'Z'))
        # Carved top rim coping stones.
        for i in range(12):
            a = 2 * math.pi * i / 12
            r = 0.96
            k.slab((r * math.cos(a), r * math.sin(a), 0.92), (0.38, 0.50, 0.12),
                   'ink_stone', bevel=.010, wobble=.004, turn=Matrix.Rotation(a, 4, 'Z'))

    # Deep tranquil jade-teal water surface inside the well.
    k.lathe([(0.0, 0.59), (0.80, 0.59), (0.80, 0.56), (0.0, 0.56)],
            'ink_water', segs_hi=36, segs_lo=12, cap_bot=False, cap_top=False)

    # A small cluster of mossy accent stones beside the front-left base for lived-in asymmetry.
    k.stone((-1.26, -0.78, 0.12), (0.46, 0.38, 0.24), 'ink_stone_dark', cuts=7, seed=42, wobble=.008)
    k.stone((-1.02, -0.96, 0.08), (0.28, 0.25, 0.16), 'ink_stone', cuts=6, seed=43, wobble=.006)


def _pavilion_frame(k):
    # Two weathered timber pillars with carved stone plinths, slightly canted for age.
    for side in (-1, 1):
        px = 1.24 * side
        # Carved stone pillar foot (đá kê chân cột).
        k.lathe([(0.23, 0.08), (0.21, 0.20), (0.16, 0.30), (0.14, 0.34)],
                'ink_stone_dark', segs_hi=24, segs_lo=8, center=(px, 0.0, 0.0), wobble=.004)
        # Slightly curved/weathered main timber post.
        lean = 0.025 * side
        pts = [
            (px, 0.0, 0.28),
            (px - lean * 0.4, 0.015 * side, 1.15),
            (px - lean, -0.01 * side, 2.00),
            (px - lean * 0.8, 0.0, 2.58),
        ]
        k.tube(pts, [0.115, 0.105, 0.098, 0.095], 'ink_wood', segs_hi=20, segs_lo=8, wobble=.004)

        # Cross-arm gable bracket at top of each post supporting front & back eaves.
        k.tube([(px, -0.82, 2.40), (px, 0.0, 2.44), (px, 0.82, 2.40)],
               [0.068, 0.088, 0.068], 'ink_wood', segs_hi=16, segs_lo=6, wobble=.003)
        # Angled knee braces under the cross-arm.
        for sy in (-1, 1):
            k.tube([(px, sy * 0.08, 2.02), (px, sy * 0.46, 2.40)],
                   [0.048, 0.044], 'ink_wood', segs_hi=12, segs_lo=5)
        # Decorative inner brace towards central beam.
        k.tube([(px - side * 0.06, 0.0, 2.08), (px - side * 0.48, 0.0, 2.44)],
               [0.052, 0.046], 'ink_wood', segs_hi=12, segs_lo=5)

    # Upper tie beam & longitudinal eave purlins.
    k.tube([(-1.46, 0.0, 2.46), (0.0, 0.0, 2.48), (1.46, 0.0, 2.46)],
           [0.082, 0.092, 0.082], 'ink_wood', segs_hi=16, segs_lo=6)
    for sy in (-1, 1):
        k.tube([(-1.60, sy * 0.82, 2.38), (0.0, sy * 0.82, 2.40), (1.60, sy * 0.82, 2.38)],
               [0.055, 0.062, 0.055], 'ink_wood_light', segs_hi=14, segs_lo=6)


def _windlass_and_bucket(k):
    # Wooden windlass axle spanning between the two posts.
    wz = 1.78
    k.tube([(-1.26, 0.0, wz), (0.0, 0.0, wz), (1.42, 0.0, wz)],
           [0.062, 0.072, 0.058], 'ink_wood_light', segs_hi=18, segs_lo=8)
    # Coiled hemp rope wrapped around the center of the windlass.
    k.lathe([(0.072, -0.34), (0.125, -0.28), (0.135, 0.0), (0.122, 0.28), (0.072, 0.34)],
            'ink_rope', segs_hi=28, segs_lo=10, center=(0.12, 0.0, wz),
            turn=Matrix.Rotation(math.pi / 2, 4, 'Y'), wobble=.005)
    # Crank handle on the right (+X) end of the axle.
    k.tube([(1.40, 0.0, wz), (1.44, -0.24, wz - 0.16), (1.62, -0.24, wz - 0.16)],
           [0.032, 0.030, 0.028], 'ink_wood', segs_hi=12, segs_lo=5)
    # Hanging vertical rope dropping toward the water.
    k.tube([(0.16, -0.09, wz - 0.06), (0.18, -0.07, 1.38), (0.15, -0.06, 0.98)],
           [0.022, 0.020, 0.020], 'ink_rope', segs_hi=10, segs_lo=5)

    # Wooden stave bucket perched slightly askew on the front-right stone lip (very readable from overhead!).
    bx, by, bz = 0.62, -0.72, 0.955
    bucket_tilt = Matrix.Rotation(math.radians(5), 4, 'X') @ Matrix.Rotation(math.radians(-18), 4, 'Z')
    bucket_prof = [
        (0.0, 0.0), (0.155, 0.0), (0.205, 0.36), (0.185, 0.36), (0.145, 0.05), (0.0, 0.05),
    ]
    k.lathe(bucket_prof, 'ink_wood_light', segs_hi=28, segs_lo=10, center=(bx, by, bz),
            turn=bucket_tilt, cap_bot=False, cap_top=False, wobble=.003)
    # Dark wood/iron bucket hoops.
    for hz, hr in ((0.09, 0.172), (0.27, 0.197)):
        k.lathe([(hr, hz - 0.018), (hr + 0.012, hz - 0.016), (hr + 0.012, hz + 0.016), (hr, hz + 0.018)],
                'ink_wood', segs_hi=24, segs_lo=10, center=(bx, by, bz), turn=bucket_tilt)
    # Water inside the bucket + wooden bail handle resting over the rim.
    k.lathe([(0.0, 0.28), (0.175, 0.28), (0.175, 0.26), (0.0, 0.26)],
            'ink_water', segs_hi=20, segs_lo=8, center=(bx, by, bz), turn=bucket_tilt)
    handle_pts = [
        Vector((bx, by, bz)) + (bucket_tilt @ Vector((0.19 * math.cos(a), 0.0, 0.35 + 0.17 * math.sin(a))))
        for a in (math.pi * i / 6 for i in range(7))
    ]
    k.tube(handle_pts, 0.015, 'ink_rope', segs_hi=10, segs_lo=5)


def _tiled_roof(k):
    # Classic curved gabled Chinese ink-teal ceramic roof with upturned corner eaves.
    k.roof((0.0, 0.0, 2.34), (3.46, 2.58, 0.80), 'ink_tile',
           sag=0.16, eave_lift=0.17, thick=0.09, tile_cols=18,
           ridge_mat='ink_tile_trim', nu_lo=10, nv_lo=8)
    # Upturned ridge finials (đầu đao / kìm nóc) and sparse antique gold end caps.
    for side in (-1, 1):
        fx = 1.72 * side
        k.tube([(fx - side * 0.08, 0.0, 3.16), (fx + side * 0.04, 0.0, 3.24), (fx + side * 0.10, 0.0, 3.34)],
               [0.075, 0.062, 0.036], 'ink_tile_trim', segs_hi=14, segs_lo=6)
        k.rod((fx + side * 0.10, 0.0, 3.35), (side * 0.4, 0.0, 1.0), 0.042, 0.045, 'old_gold', bevel=.005)
    # Gable triangle timber fill tucked cleanly beneath the concave roof curve on ±X sides.
    for side in (-1, 1):
        gx = 1.24 * side
        k.slab((gx, 0.0, 2.55), (0.10, 0.92, 0.24), 'ink_wood', bevel=.006)
        k.slab((gx, 0.0, 2.74), (0.10, 0.42, 0.18), 'ink_wood', bevel=.006)


def build(k):
    k.begin('well')
    _stone_base(k)
    _pavilion_frame(k)
    _windlass_and_bucket(k)
    _tiled_roof(k)

"""Village apothecary & medicinal herb stall (Sạp thuốc).

Footprint: counter 3.80 x 1.85 m (collision radius 1.70 m), height ~2.90 m.
Distinctive cues: muted bamboo-jade cloth canopy over wooden rafters, tall back
apothecary medicine drawer chest (tủ thuốc bắc) with brass pulls, 3 wide flat woven
winnowing trays of dried golden/green herbs & lingzhi roots, stone mortar & pestle,
celadon pill gourds, hanging herb bundles under front eave, clay herb jar on ground.
"""
import math
from mathutils import Matrix

NAME = 'herb_stall'
TEXTURE = 768
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .035
AO_DISTANCE = .55
AO_STRENGTH = .42

W, D, H = 3.68, 1.66, 0.96


def _counter_and_cabinet(k):
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.stone((sx * (W * 0.46), sy * (D * 0.44), 0.055), (0.24, 0.24, 0.11),
                    'ink_stone_dark', cuts=5, seed=int((sx + 5) * 13 + (sy + 3) * 9), wobble=.005)
    for sx in (-1, 0, 1):
        for sy in (-1, 1):
            if sx == 0 and sy == 1:
                continue
            k.slab((sx * (W * 0.46), sy * (D * 0.44), H * 0.5), (0.13, 0.13, H - 0.04), 'ink_wood', bevel=.008)

    # Rustic apothecary counter skirt + warm plank countertop (3.80 x 1.85 m).
    k.slab((0.0, -D * 0.41, 0.52), (W - 0.18, 0.08, 0.78), 'ink_wood', bevel=.006)
    k.slab((0.0, D * 0.41, 0.52), (W - 0.18, 0.08, 0.78), 'ink_wood', bevel=.006)
    for sx in (-1, 1):
        k.slab((sx * (W * 0.44), 0.0, 0.52), (0.08, D - 0.18, 0.78), 'ink_wood', bevel=.006)
    k.slab((0.0, 0.0, H + 0.045), (3.80, 1.84, 0.10), 'ink_wood_light', bevel=.010, wobble=.003)

    # Tall traditional wooden apothecary medicine drawer cabinet (tủ thuốc bắc) along back of counter!
    top = H + 0.10
    cab_w, cab_d, cab_h = 2.66, 0.54, 0.98
    k.slab((0.0, 0.46, top + cab_h * 0.5), (cab_w, cab_d, cab_h), 'ink_wood', bevel=.010)
    k.slab((0.0, 0.46, top + cab_h + 0.03), (cab_w + 0.12, cab_d + 0.08, 0.06), 'ink_wood_dark', bevel=.008)
    if k.hi:
        # 6x3 grid of tiny apothecary herb drawers with antique gold ring pulls baked onto cabinet front!
        cols, rows = 6, 3
        dw = (cab_w - 0.18) / cols
        dh = (cab_h - 0.14) / rows
        for c in range(cols):
            for r in range(rows):
                dx = -(cab_w - 0.18) * 0.5 + (c + 0.5) * dw
                dz = top + 0.07 + (r + 0.5) * dh
                k.slab((dx, 0.185, dz), (dw - 0.025, 0.025, dh - 0.025), 'ink_wood_light', bevel=.004)
                k.rod((dx, 0.17, dz), (0, -1, 0), 0.022, 0.018, 'old_gold', bevel=.003)


def _jade_canopy(k):
    # Weathered timber frame with sloped bamboo-jade canopy + hanging dried herb bundles!
    for sx in (-1, 1):
        px = sx * 1.68
        k.tube([(px, 0.60, 0.06), (px, 0.62, 1.50), (px, 0.62, 2.82)],
               [0.076, 0.070, 0.064], 'ink_wood', segs_hi=16, segs_lo=6)
        k.tube([(px, -0.58, H + 0.02), (px, -0.60, 1.68), (px, -0.60, 2.34)],
               [0.062, 0.056, 0.052], 'ink_wood', segs_hi=14, segs_lo=6)
        k.tube([(px, 0.74, 2.78), (px, -0.72, 2.24)], [0.044, 0.040], 'ink_wood_light', segs_hi=12, segs_lo=5)
        k.tube([(px, -0.60, 1.96), (px - sx * 0.34, -0.60, 2.26)], [0.036, 0.034], 'ink_wood', segs_hi=10, segs_lo=5)

    k.tube([(-1.94, 0.62, 2.76), (0.0, 0.62, 2.78), (1.94, 0.62, 2.76)],
           [0.050, 0.054, 0.050], 'ink_wood_light', segs_hi=14, segs_lo=6)
    k.tube([(-1.94, -0.62, 2.24), (0.0, -0.62, 2.25), (1.94, -0.62, 2.24)],
           [0.046, 0.050, 0.046], 'ink_wood_light', segs_hi=14, segs_lo=6)

    # Sloped muted bamboo-jade cloth canopy with bamboo cross-ribs baked into top surface.
    def canopy_fn(u, v):
        sx = (u - 0.5) * 2.0
        x = sx * 1.96
        y = 0.80 - v * 1.52
        sag = -0.045 * math.sin(v * math.pi)
        z = 2.90 - v * 0.58 + sag + 0.04 * (sx * sx) * v
        return (x, y, z)

    k.cloth(canopy_fn, 'ink_cloth_jade', nu_hi=28, nv_hi=22, nu_lo=10, nv_lo=6,
            thick=0.034, detail_ripple=.008)
    if k.hi:
        # External bamboo tie-down poles across the jade canopy for unmistakable apothecary texture!
        for t in (0.18, 0.50, 0.82):
            y = 0.80 - t * 1.52
            z = 2.92 - t * 0.58 - 0.035 * math.sin(t * math.pi)
            k.tube([(-1.95, y, z), (0.0, y, z + 0.02), (1.95, y, z)], 0.026, 'ink_wood_light', segs_hi=10, segs_lo=4)

    # 4 hanging bundles of dried medicinal herbs dangling from the front eave beam!
    for hx, mat, drop in ((-1.18, 'ink_herb_gold', 0.34), (-0.52, 'ink_leaf', 0.30),
                          (0.62, 'ink_herb_brown', 0.35), (1.22, 'ink_herb_gold', 0.31)):
        k.tube([(hx, -0.64, 2.24), (hx, -0.64, 2.24 - drop * 0.45)], 0.014, 'ink_rope', segs_hi=8, segs_lo=4)
        b_prof = [(0.0, 0.0), (0.085, 0.04), (0.062, 0.16), (0.025, 0.24), (0.0, 0.26)]
        k.lathe(b_prof, mat, segs_hi=12, segs_lo=5, center=(hx, -0.64, 2.24 - drop - 0.14),
                cap_bot=False, cap_top=False)


def _herb_wares(k):
    top = H + 0.10
    # 3 wide flat woven bamboo winnowing trays (mẹt phơi thuốc) overflowing with herbs!
    tray_specs = [
        (-1.24, -0.44, 0.36, 'ink_herb_gold', 1),
        (-0.38, -0.46, 0.38, 'ink_leaf', 2),
        (0.46, -0.44, 0.34, 'ink_herb_brown', 3),
    ]
    for tx, ty, r, hmat, seed in tray_specs:
        tilt = Matrix.Rotation(math.radians(-10), 4, 'X')
        tray_prof = [(0.0, 0.0), (r * 0.85, 0.0), (r, 0.075), (r - 0.025, 0.08),
                     (r * 0.82, 0.025), (0.0, 0.025)]
        k.lathe(tray_prof, 'ink_wicker', segs_hi=24, segs_lo=10, center=(tx, ty, top),
                turn=tilt, cap_bot=False, cap_top=False)
        # Organic mound of dried medicinal herbs / roots / leaves inside the flat tray.
        mound_prof = [(0.0, 0.02), (r * 0.72, 0.04), (r * 0.48, 0.11), (0.0, 0.15)]
        k.lathe(mound_prof, hmat, segs_hi=18, segs_lo=8, center=(tx, ty, top),
                turn=tilt, wobble=.018, cap_bot=False, cap_top=False)
        # 3 small herb sprigs / lingzhi caps scattered on top of each tray
        for j in range(3):
            a = seed * 1.7 + j * 2.1
            k.stone((tx + r * 0.35 * math.cos(a), ty + r * 0.35 * math.sin(a), top + 0.11),
                    (0.14, 0.10, 0.06), 'ink_leaf' if hmat != 'ink_leaf' else 'ink_herb_gold',
                    cuts=4, seed=seed * 10 + j, flat_bottom=False)

    # Right counter: heavy carved stone mortar & wooden pestle (cối giã thuốc) + 3 celadon/jade pill gourds!
    mx, my = 1.24, -0.48
    mortar_prof = [(0.0, 0.0), (0.14, 0.0), (0.19, 0.14), (0.20, 0.24),
                   (0.15, 0.24), (0.11, 0.08), (0.0, 0.08)]
    k.lathe(mortar_prof, 'ink_stone', segs_hi=20, segs_lo=8, center=(mx, my, top), cap_bot=False, cap_top=False)
    k.tube([(mx - 0.02, my + 0.02, top + 0.10), (mx + 0.12, my - 0.10, top + 0.36)],
           [0.036, 0.028], 'ink_wood_light', segs_hi=10, segs_lo=5)

    for gx, gy, sc, mat in ((1.58, -0.22, 1.0, 'jade'), (1.62, 0.08, 0.85, 'ink_celadon'), (1.42, 0.16, 0.92, 'jade')):
        g_prof = [(0.0, 0.0), (0.09 * sc, 0.04 * sc), (0.10 * sc, 0.12 * sc),
                  (0.05 * sc, 0.19 * sc), (0.075 * sc, 0.25 * sc), (0.04 * sc, 0.31 * sc), (0.0, 0.34 * sc)]
        k.lathe(g_prof, mat, segs_hi=16, segs_lo=6, center=(gx, gy, top), cap_bot=False, cap_top=False)

    # Ground-level rustic clay apothecary jar beside front-left corner (within 1.7 m collision!).
    jx, jy = -1.42, -1.06
    jar_prof = [(0.0, 0.0), (0.22, 0.0), (0.32, 0.22), (0.30, 0.42), (0.20, 0.50), (0.23, 0.55), (0.0, 0.56)]
    k.lathe(jar_prof, 'ink_ceramic', segs_hi=22, segs_lo=8, center=(jx, jy, 0.0), cap_bot=False, cap_top=False)
    # Tied cream cloth cap over the jar mouth.
    cap_prof = [(0.0, 0.57), (0.21, 0.56), (0.24, 0.48), (0.20, 0.48), (0.0, 0.50)]
    k.lathe(cap_prof, 'ink_cloth_cream', segs_hi=18, segs_lo=8, center=(jx, jy, 0.0), cap_bot=False, cap_top=False)


def build(k):
    k.begin('herb_stall')
    _counter_and_cabinet(k)
    _jade_canopy(k)
    _herb_wares(k)

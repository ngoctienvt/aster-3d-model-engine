"""Village tea stall (Sạp trà) — distinct silhouette & wares from fruit_stall and herb_stall.

Footprint: counter 3.80 x 1.85 m (collision radius 1.70 m), height ~2.90 m.
Distinctive cues: solid ink-indigo curved canopy with cream border hem (no stripes),
tall bamboo tea pennant on right post (blank, no text), sunlit front gongfu tea tray,
celadon teapot & cups, clay tea stove with bronze kettle, ceramic tea jars, front tea stool.
"""
import math
from mathutils import Matrix

NAME = 'tea_stall'
TEXTURE = 768
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .035
AO_DISTANCE = .55
AO_STRENGTH = .42

W, D, H = 3.68, 1.66, 0.96


def _counter(k):
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.stone((sx * (W * 0.46), sy * (D * 0.44), 0.055), (0.24, 0.24, 0.11),
                    'ink_stone_dark', cuts=5, seed=int((sx + 3) * 11 + (sy + 2) * 7), wobble=.005)
    for sx in (-1, 0, 1):
        for sy in (-1, 1):
            if sx == 0 and sy == 1:
                continue
            k.slab((sx * (W * 0.46), sy * (D * 0.44), H * 0.5), (0.13, 0.13, H - 0.04), 'ink_wood_dark', bevel=.008)

    # Dark stained tea-house counter skirt with light lattice woodwork baked in hi.
    k.slab((0.0, -D * 0.41, 0.52), (W - 0.18, 0.08, 0.78), 'ink_wood', bevel=.006)
    k.slab((0.0, D * 0.41, 0.52), (W - 0.18, 0.08, 0.78), 'ink_wood', bevel=.006)
    for sx in (-1, 1):
        k.slab((sx * (W * 0.44), 0.0, 0.52), (0.08, D - 0.18, 0.78), 'ink_wood', bevel=.006)
    if k.hi:
        for z in (0.20, 0.52, 0.84):
            k.slab((0.0, -D * 0.455, z), (W - 0.10, 0.035, 0.055), 'ink_wood_dark', bevel=.004)
        for i in range(9):
            bx = -W * 0.40 + i * (W * 0.80 / 8)
            k.slab((bx, -D * 0.45, 0.52), (0.04, 0.028, 0.72), 'ink_wood_dark', bevel=.003)

    # Polished dark-cedar tea bar top (3.80 x 1.85 m) with warm wood trim lip.
    k.slab((0.0, 0.0, H + 0.045), (3.80, 1.84, 0.10), 'ink_wood_light', bevel=.010, wobble=.003)
    k.slab((0.0, -0.89, H + 0.095), (3.82, 0.06, 0.04), 'ink_wood_dark', bevel=.004)


def _curved_indigo_canopy(k):
    # Four slender dark bamboo/timber corner posts supporting an arched indigo tea-house awning.
    for sx in (-1, 1):
        px = sx * 1.66
        k.tube([(px, 0.56, 0.06), (px, 0.58, 1.50), (px, 0.58, 2.74)],
               [0.072, 0.066, 0.060], 'ink_wood_dark', segs_hi=16, segs_lo=6)
        k.tube([(px, -0.52, H + 0.02), (px, -0.54, 1.68), (px, -0.54, 2.34)],
               [0.058, 0.054, 0.050], 'ink_wood_dark', segs_hi=14, segs_lo=6)
        # Gently arched bamboo side ribs tucked cleanly under canopy
        k.tube([(px, 0.72, 2.58), (px, 0.04, 2.67), (px, -0.66, 2.24)],
               [0.040, 0.042, 0.036], 'ink_wood_light', segs_hi=12, segs_lo=5)
        k.tube([(px, -0.54, 1.98), (px - sx * 0.34, -0.54, 2.24)], [0.034, 0.032], 'ink_wood_dark', segs_hi=10, segs_lo=5)

    # Central ridge pole & eave poles tucked cleanly beneath the arched indigo cloth.
    k.tube([(-1.90, 0.04, 2.66), (0.0, 0.04, 2.68), (1.90, 0.04, 2.66)],
           [0.044, 0.048, 0.044], 'ink_wood_light', segs_hi=14, segs_lo=6)
    k.tube([(-1.90, -0.62, 2.22), (0.0, -0.62, 2.24), (1.90, -0.62, 2.22)],
           [0.042, 0.046, 0.042], 'ink_wood_light', segs_hi=14, segs_lo=6)

    # Graceful arched ink-indigo cloth roof (curved barrel-arch crest + subtly upturned side eaves!).
    def indigo_fn(u, v):
        sx = (u - 0.5) * 2.0
        x = sx * 1.96
        y = 0.78 - v * 1.48
        arch = 0.24 * math.sin(v * math.pi)
        slope = 2.66 - v * 0.34
        corner = 0.09 * (sx * sx) * ((v - 0.45) ** 2)
        return (x, y, slope + arch + corner)

    k.cloth(indigo_fn, 'ink_cloth_indigo', nu_hi=28, nv_hi=22, nu_lo=10, nv_lo=6,
            thick=0.032, detail_ripple=.008)

    # Contrasting pale cream-linen border valance along the front eave (instant visual difference from striped fruit stall!).
    def trim_fn(u, v):
        sx = (u - 0.5) * 2.0
        x = sx * 1.96
        y = -0.70 - 0.02 * math.sin(v * math.pi)
        z = 2.33 - v * 0.17 + 0.025 * math.sin(u * math.pi * 6) * v
        return (x, y, z)

    k.cloth(trim_fn, 'ink_cloth_cream', nu_hi=28, nv_hi=8, nu_lo=10, nv_lo=3, thick=0.026)

    # Tall side-mounted bamboo tea pennant on the right (+X) post (blank indigo cloth, NO text!).
    k.tube([(1.66, -0.54, 2.22), (2.06, -0.58, 2.74), (2.28, -0.60, 2.86)],
           [0.032, 0.026, 0.020], 'ink_wood_light', segs_hi=10, segs_lo=5)
    def flag_fn(u, v):
        x = 1.88 + u * 0.38
        y = -0.58 + 0.04 * math.sin(v * math.pi) * u
        z = 2.70 - v * 0.92
        return (x, y, z)
    k.cloth(flag_fn, 'ink_cloth_indigo', nu_hi=10, nv_hi=16, nu_lo=3, nv_lo=4, thick=0.022)
    # Small antique gold finial bead at flag pole tip.
    k.rod((2.30, -0.60, 2.87), (1.0, 0.0, 0.4), 0.035, 0.04, 'old_gold', bevel=.004)


def _tea_wares(k):
    top = H + 0.10
    # 1. Left side: warm terracotta clay tea brazier stove + plump bronze water kettle!
    sx, sy = -1.24, -0.44
    stove_prof = [(0.0, 0.0), (0.24, 0.0), (0.28, 0.18), (0.26, 0.32), (0.20, 0.32), (0.18, 0.24), (0.0, 0.24)]
    k.lathe(stove_prof, 'ink_ceramic', segs_hi=24, segs_lo=10, center=(sx, sy, top), cap_bot=False, cap_top=False)
    kettle_prof = [(0.0, 0.0), (0.18, 0.02), (0.23, 0.15), (0.17, 0.28), (0.11, 0.32), (0.0, 0.34)]
    k.lathe(kettle_prof, 'ink_bronze', segs_hi=24, segs_lo=10, center=(sx, sy, top + 0.27), cap_bot=False, cap_top=False)
    # Burnished antique-gold kettle lid knob & brass rim ring so the kettle pops crisply from overhead!
    k.lathe([(0.0, 0.31), (0.11, 0.31), (0.09, 0.36), (0.035, 0.38), (0.0, 0.42)],
            'old_gold', segs_hi=16, segs_lo=6, center=(sx, sy, top + 0.27), cap_bot=False, cap_top=False)
    # Kettle curved spout & overhead bail handle
    k.tube([(sx + 0.17, sy - 0.06, top + 0.42), (sx + 0.30, sy - 0.12, top + 0.54)], [0.034, 0.020], 'old_gold', segs_hi=10, segs_lo=5)
    k.tube([(sx - 0.15, sy, top + 0.48), (sx, sy, top + 0.72), (sx + 0.15, sy, top + 0.48)], 0.018, 'ink_wood_dark', segs_hi=10, segs_lo=5)

    # 2. Center sunlit gongfu tea tray with celadon teapot + 4 tiny celadon teacups!
    tx, ty = -0.10, -0.48
    k.slab((tx, ty, top + 0.04), (1.16, 0.68, 0.075), 'ink_wood_dark', bevel=.008)
    # Celadon teapot
    pot_prof = [(0.0, 0.0), (0.12, 0.0), (0.16, 0.09), (0.14, 0.17), (0.08, 0.21), (0.0, 0.24)]
    k.lathe(pot_prof, 'ink_celadon', segs_hi=20, segs_lo=8, center=(tx - 0.24, ty + 0.04, top + 0.08), cap_bot=False, cap_top=False)
    k.tube([(tx - 0.10, ty + 0.02, top + 0.17), (tx - 0.01, ty, top + 0.23)], [0.024, 0.014], 'ink_celadon', segs_hi=8, segs_lo=4)
    # 4 celadon teacups arranged warmly on the tray
    for cx, cy in ((0.14, -0.12), (0.34, -0.10), (0.18, 0.12), (0.38, 0.10)):
        cup_prof = [(0.0, 0.0), (0.048, 0.0), (0.065, 0.075), (0.054, 0.075), (0.040, 0.02), (0.0, 0.02)]
        k.lathe(cup_prof, 'ink_celadon', segs_hi=14, segs_lo=6, center=(tx + cx, ty + cy, top + 0.08), cap_bot=False, cap_top=False)

    # 3. Right side: 3 varied ceramic & celadon tea leaf canisters + woven tray of tea cakes.
    for cx, cy, r, h, mat in (
        (1.00, -0.42, 0.15, 0.34, 'ink_celadon'),
        (1.36, -0.48, 0.14, 0.29, 'ink_ceramic'),
        (1.18, -0.10, 0.16, 0.38, 'ink_celadon'),
    ):
        jar_prof = [(0.0, 0.0), (r * 0.78, 0.0), (r, h * 0.48), (r * 0.88, h * 0.82),
                    (r * 0.62, h * 0.88), (r * 0.66, h), (0.0, h + 0.02)]
        k.lathe(jar_prof, mat, segs_hi=20, segs_lo=8, center=(cx, cy, top), cap_bot=False, cap_top=False)

    # Back-counter woven tray of round pressed pu-erh tea cakes.
    k.lathe([(0.0, 0.0), (0.26, 0.0), (0.31, 0.07), (0.28, 0.07), (0.24, 0.02), (0.0, 0.02)],
            'ink_wicker', segs_hi=20, segs_lo=8, center=(-0.45, 0.22, top), cap_bot=False, cap_top=False)
    for dx, dy, dz in ((-0.08, -0.04, 0.05), (0.09, 0.03, 0.05), (0.0, -0.01, 0.10)):
        k.rod((-0.45 + dx, 0.22 + dy, top + dz), (0, 0, 1), 0.095, 0.042, 'ink_herb_brown', bevel=.004)

    # Low round wooden tea stool sitting beside the front-right corner (instant tea-house read!).
    stx, sty = 1.24, -1.16
    k.lathe([(0.0, 0.40), (0.26, 0.40), (0.27, 0.46), (0.0, 0.46)],
            'ink_wood_light', segs_hi=20, segs_lo=8, center=(stx, sty, 0.0), cap_bot=False, cap_top=False)
    for i in range(4):
        a = math.pi * 0.25 + i * math.pi * 0.5
        k.tube([(stx + 0.16 * math.cos(a), sty + 0.16 * math.sin(a), 0.40),
                (stx + 0.21 * math.cos(a), sty + 0.21 * math.sin(a), 0.0)],
               [0.032, 0.026], 'ink_wood_dark', segs_hi=10, segs_lo=5)


def build(k):
    k.begin('tea_stall')
    _counter(k)
    _curved_indigo_canopy(k)
    _tea_wares(k)

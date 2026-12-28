"""Thanh Moc ink-wash bamboo grove clump (Cụm trúc Thanh Mộc).

Height: ~9.0 m, max 1,000 tris, 2 materials:
  1) 'bamboo' baked segmented jade-olive bamboo culms + mossy base stones (512 px)
  2) 'bamboo_leaf' direct painted watercolor bamboo leaf spray atlas (768 px RGBA)
"""
import math
from pathlib import Path
from mathutils import Vector

NAME = 'bamboo'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .045
AO_DISTANCE = .60
AO_STRENGTH = .44

BAMBOO_ATLAS = Path(__file__).resolve().parents[2] / 'art' / 'ink' / 'library' / 'scenery' / 'bamboo_leaves.png'
QUADS = [
    (0.01, 0.51, 0.49, 0.99),
    (0.51, 0.51, 0.99, 0.99),
    (0.01, 0.01, 0.49, 0.49),
    (0.51, 0.01, 0.99, 0.49),
]

# 6 slender gracefully arching culms (x0, y0, lean_ang, lean_dist, height, base_r).
CULMS = [
    (0.00, 0.00, 0.35, 1.05, 8.75, 0.095),
    (0.42, 0.24, 1.15, 1.35, 8.35, 0.088),
    (-0.46, 0.18, 2.45, 1.45, 7.95, 0.084),
    (-0.22, -0.44, 4.05, 1.25, 8.15, 0.086),
    (0.38, -0.36, 5.45, 1.30, 7.45, 0.080),
    (-0.08, 0.48, 1.75, 1.10, 6.85, 0.075),
]


def _culms(k):
    k.begin('culms')
    # Mossy angular base rocks anchoring the bamboo clump cleanly at Z=0.
    k.crag((0.0, 0.0, 0.0), (1.42, 1.24, 0.34), 'ink_cliff', sides=6, tiers=2, seed=14, wobble=.014)
    k.crag((0.62, -0.44, 0.0), (0.76, 0.62, 0.26), 'ink_cliff', sides=5, tiers=2, seed=28, wobble=.010)

    for idx, (x0, y0, ang, reach, h, r0) in enumerate(CULMS):
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [
            (x0, y0, 0.02),
            (x0 + ca * reach * 0.14, y0 + sa * reach * 0.14, h * 0.32),
            (x0 + ca * reach * 0.46, y0 + sa * reach * 0.46, h * 0.66),
            (x0 + ca * reach, y0 + sa * reach, h),
        ]
        k.tube(pts, [r0, r0 * 0.86, r0 * 0.66, r0 * 0.38], 'ink_bamboo',
               segs_hi=14, segs_lo=5, wobble=.004, subdiv_hi=2)
        if k.hi:
            # Raised bamboo node rings (đốt trúc) along each stalk baked cleanly into the culm!
            for s in range(1, 11):
                t = s / 11.0
                # Quadratic-ish arch interpolation matching pts
                lx = x0 + ca * reach * (t * t)
                ly = y0 + sa * reach * (t * t)
                lz = h * t
                nr = r0 * (1.0 - 0.55 * t) * 1.16
                k.lathe([(nr * 0.85, -0.02), (nr, 0.0), (nr * 0.85, 0.02)],
                        'ink_wood_light', segs_hi=12, segs_lo=4, center=(lx, ly, lz), closed=True)


def _leaves(k):
    k.begin('leaves', direct_tex=str(BAMBOO_ATLAS), alpha=True, mat_name='bamboo_leaf', cull=False)
    norm_center = Vector((0.0, 0.0, 5.8))

    # 7 feathery bamboo leaf sprays clustered along the upper arching halves of each culm (42 cards = 336 tris!).
    for idx, (x0, y0, ang, reach, h, _r0) in enumerate(CULMS):
        ca, sa = math.cos(ang), math.sin(ang)
        for j in range(7):
            t = 0.54 + 0.46 * (j / 6.0)
            cx = x0 + ca * reach * (t * t)
            cy = y0 + sa * reach * (t * t)
            cz = h * t + (0.20 if j == 6 else 0.0)
            spray_ang = ang + (j * 2.15 + idx * 1.1)
            off = 0.48 + 0.30 * (1.0 - t)
            x = cx + off * math.cos(spray_ang)
            y = cy + off * math.sin(spray_ang)
            w = 2.05 + 0.45 * ((idx + j) % 3) * 0.5
            hh = w * 0.92
            k.leaf_card((x, y, cz), w, hh, QUADS[(idx + j) % 4], 'bamboo_leaf',
                        yaw=spray_ang, pitch=math.radians(16 + 18 * (j % 3) / 2.0),
                        roll=math.radians(-12 + 24 * ((idx + j * 3) % 5) / 4.0),
                        arch=0.22, droop=0.24, normal_center=norm_center)


def build(k):
    _culms(k)
    _leaves(k)

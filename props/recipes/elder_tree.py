"""Ancient Spirit Tree (Cổ Thụ Thanh Mộc Lâm) — shared across normal, spring, and burnt states.

Height: ~14.0 m, collision radius 1.6 m, max 5,000 tris, 2 materials:
  1) 'elder_tree' baked ancient silvered spirit bark + sacred rope/jade talisman collar
  2) 'elder_leaf' bright luminous celadon-sage foliage atlas so PropField.Convert tinting
     works naturally for normal, spring (0.72, 1.7, 0.7), and burnt (0.24, 0.13, 0.08)!
"""
import math
from pathlib import Path
from mathutils import Matrix, Vector

NAME = 'elder_tree'
TEXTURE = 768
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .09
AO_DISTANCE = 1.25
AO_STRENGTH = .44

ELDER_ATLAS = Path(__file__).resolve().parents[2] / 'art' / 'ink' / 'library' / 'scenery' / 'elder_leaves.png'
QUADS = [
    (0.01, 0.51, 0.49, 0.99),
    (0.51, 0.51, 0.99, 0.99),
    (0.01, 0.01, 0.49, 0.49),
    (0.51, 0.01, 0.99, 0.49),
]


def _sacred_trunk(k):
    k.begin('trunk')

    def ancient_flute(theta, u):
        # Deep spiral ancient spirit-tree bark ridges & massive flared root buttress.
        flare = max(0.0, 1.0 - u * 2.5) ** 1.3
        twist = theta * 6.0 + u * 2.6
        return 1.0 + 0.25 * flare * math.sin(twist) + 0.09 * math.cos(theta * 4.0 - u * 3.5)

    # Monumental gently twisting trunk (base radius 1.75 m -> 0.85 m at crown fork Z=7.6 m).
    trunk_pts = [
        (0.00, 0.00, 0.00),
        (0.08, -0.08, 1.45),
        (-0.14, 0.06, 3.20),
        (0.12, 0.14, 5.10),
        (-0.06, -0.06, 6.95),
        (-0.15, -0.10, 8.65),
    ]
    trunk_r = [1.72, 1.16, 0.94, 0.82, 0.62, 0.36]
    k.tube(trunk_pts, trunk_r, 'ink_bark_elder', segs_hi=32, segs_lo=12,
           wobble=.035, flute=ancient_flute, subdiv_hi=3)

    # 6 massive sprawling ancient roots + weathered mossy shrine boulders anchoring the base.
    for i in range(6):
        ang = i * (2 * math.pi / 6) + 0.22 * math.sin(i * 1.9)
        reach = 2.15 + 0.35 * ((i * 3) % 3)
        ca, sa = math.cos(ang), math.sin(ang)
        ca2, sa2 = math.cos(ang + 0.20 * (1 if i % 2 == 0 else -1)), math.sin(ang + 0.20 * (1 if i % 2 == 0 else -1))
        pts = [
            (ca * 0.78, sa * 0.78, 1.55),
            (ca * (reach * 0.56), sa * (reach * 0.56), 0.72),
            (ca2 * (reach * 0.88), sa2 * (reach * 0.88), 0.26),
            (ca2 * reach, sa2 * reach, 0.12),
        ]
        k.tube(pts, [0.46, 0.34, 0.22, 0.13], 'ink_bark_elder', segs_hi=16, segs_lo=6, wobble=.028, subdiv_hi=2)
    for sx, sy, sh, seed in ((1.55, -1.25, 0.62, 11), (-1.65, -0.85, 0.52, 22), (0.35, 1.75, 0.56, 33)):
        k.crag((sx, sy, 0.0), (1.12, 0.92, sh), 'ink_cliff', sides=6, tiers=2, seed=seed, wobble=.018)

    # Sacred braided hemp spirit-rope & pale celadon jade prayer pendants tied around the trunk at Z=2.75 m.
    rope_pts = []
    for i in range(25):
        a = 2 * math.pi * i / 24
        rr = 1.04 + 0.04 * math.sin(a * 6)
        rope_pts.append((-0.08 + rr * math.cos(a), 0.02 + rr * math.sin(a), 2.72 + 0.08 * math.sin(a * 2)))
    k.tube(rope_pts, 0.075, 'ink_rope', segs_hi=12, segs_lo=5, subdiv_hi=1)
    for i in range(6):
        a = i * math.pi / 3 - 0.4
        px, py = -0.08 + 1.12 * math.cos(a), 0.02 + 1.12 * math.sin(a)
        k.slab((px, py, 2.38), (0.14, 0.05, 0.36), 'jade' if i % 2 == 0 else 'ink_cloth_cream',
               bevel=.008, turn=Matrix.Rotation(a + math.pi / 2, 4, 'Z'))

    # 7 monumental sweeping primary boughs + 5 secondary limbs supporting the 14 m canopy!
    boughs = [
        ([(0.06, 0.08, 4.90), (1.85, -1.05, 6.20), (3.85, -1.85, 7.35), (5.35, -2.25, 8.15)], [0.46, 0.34, 0.23, 0.12]),
        ([(-0.08, 0.08, 5.20), (-2.05, -0.95, 6.55), (-4.05, -1.75, 7.75), (-5.45, -2.15, 8.55)], [0.45, 0.33, 0.22, 0.12]),
        ([(0.04, 0.06, 5.85), (1.75, 1.85, 7.25), (3.55, 3.25, 8.45), (4.85, 4.05, 9.20)], [0.42, 0.30, 0.20, 0.11]),
        ([(-0.06, 0.04, 6.05), (-1.85, 1.80, 7.45), (-3.60, 3.15, 8.65), (-4.80, 3.95, 9.35)], [0.41, 0.29, 0.19, 0.11]),
        ([(0.00, -0.06, 6.45), (0.15, -2.35, 7.85), (0.25, -4.15, 8.95), (0.35, -5.25, 9.55)], [0.36, 0.25, 0.17, 0.10]),
        ([(-0.10, 0.00, 6.85), (-0.15, 2.25, 8.45), (-0.20, 4.05, 9.65), (-0.15, 5.10, 10.35)], [0.35, 0.24, 0.16, 0.10]),
        ([(-0.14, -0.08, 8.20), (0.35, -0.15, 9.95), (0.55, 0.25, 11.45), (0.15, 0.35, 12.45)], [0.34, 0.24, 0.16, 0.09]),
        # Secondary gnarled arms
        ([(1.85, -1.05, 6.20), (2.75, 0.55, 7.45), (3.55, 1.45, 8.25)], [0.24, 0.16, 0.09]),
        ([(-2.05, -0.95, 6.55), (-2.85, 0.65, 7.80), (-3.55, 1.55, 8.65)], [0.24, 0.16, 0.09]),
        ([(1.75, 1.85, 7.25), (0.85, 2.95, 8.65), (0.35, 3.65, 9.50)], [0.22, 0.15, 0.085]),
        ([(-1.85, 1.80, 7.45), (-2.65, 0.35, 8.85), (-3.15, -0.55, 9.75)], [0.22, 0.15, 0.085]),
        ([(0.35, -0.15, 9.95), (-1.15, -0.85, 11.05), (-2.15, -1.35, 11.75)], [0.20, 0.14, 0.08]),
    ]
    for pts, rads in boughs:
        k.tube(pts, rads, 'ink_bark_elder', segs_hi=16, segs_lo=6, wobble=.022, subdiv_hi=2)


def _sacred_canopy(k):
    k.begin('canopy', direct_tex=str(ELDER_ATLAS), alpha=True, mat_name='elder_leaf', cull=False)
    norm_center = Vector((0.0, 0.0, 8.2))

    # 11 lush tiered cloud-boughs forming a grand 14 m sacred spirit-tree crown!
    clouds = [
        ((0.15, 0.25, 12.55), 2.55, 1.45, 16, 3.75, 11),    # towering sacred peak (reaches 14.0 m)
        ((-1.85, -1.15, 11.65), 2.20, 1.20, 13, 3.55, 23),  # upper southwest crown tier
        ((2.15, 1.15, 11.35), 2.20, 1.20, 13, 3.55, 37),    # upper northeast crown tier
        ((4.65, -2.05, 8.55), 2.35, 1.20, 14, 3.85, 51),    # east-front sweeping bough
        ((-4.75, -1.95, 8.95), 2.35, 1.20, 14, 3.85, 67),   # west-front sweeping bough
        ((4.25, 3.55, 9.55), 2.30, 1.20, 13, 3.75, 83),     # northeast high bough
        ((-4.20, 3.45, 9.75), 2.30, 1.20, 13, 3.75, 97),    # northwest high bough
        ((0.30, -4.65, 9.75), 2.15, 1.10, 12, 3.60, 113),   # south-front overhanging bough
        ((-0.15, 4.55, 10.55), 2.15, 1.10, 12, 3.60, 127),  # north high overhanging bough
        ((2.95, 1.15, 8.75), 1.95, 1.00, 10, 3.40, 139),    # inner east filler cloud
        ((-2.95, 1.15, 9.15), 1.95, 1.00, 10, 3.40, 151),   # inner west filler cloud
    ]
    for (cx, cy, cz), rad, hspan, count, scale, seed in clouds:
        for i in range(count):
            t = (i + 0.5) / count
            a = seed * 0.73 + i * 2.399963
            rr = rad * (0.16 + 0.84 * math.sqrt(t))
            x = cx + rr * math.cos(a)
            y = cy + rr * math.sin(a)
            z = cz + hspan * (0.55 - 0.85 * t) + 0.22 * math.sin(seed + i * 1.9)
            w = scale * (0.86 + 0.28 * ((i * 7 + seed) % 5) / 4.0)
            h = w * (0.88 + 0.20 * ((i * 3 + seed) % 4) / 3.0)
            k.leaf_card((x, y, z), w, h, QUADS[(i + seed) % 4], 'elder_leaf',
                        yaw=a + 0.42 * math.sin(seed + i),
                        pitch=math.radians(12 + 22 * t),
                        roll=math.radians(-10 + 20 * (((i * 5 + seed) % 7) / 6.0)),
                        arch=0.35, droop=0.26, normal_center=norm_center)


def build(k):
    _sacred_trunk(k)
    _sacred_canopy(k)

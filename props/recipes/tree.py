"""Ancient Thanh Moc ink-wash forest tree (variant 1).

Height: ~11.0 m, flat mossy root base at Z=0, max 1,500 tris, 2 materials:
  1) 'tree' baked opaque gnarly ink-wash bark (512 px)
  2) 'tree_leaf' direct painted watercolor foliage atlas with alpha cutout (768 px)
"""
import math
from pathlib import Path
from mathutils import Vector

NAME = 'tree'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .065
AO_DISTANCE = .95
AO_STRENGTH = .48

LEAF_ATLAS = Path(__file__).resolve().parents[2] / 'art' / 'ink' / 'library' / 'scenery' / 'leaf_clusters.png'

# 4 quadrants of the 2x2 painted foliage atlas (u0, v0, u1, v1 in OpenGL UV space).
QUADS = [
    (0.01, 0.51, 0.49, 0.99),   # top-left: rounded full cluster
    (0.51, 0.51, 0.99, 0.99),   # top-right: wide arching spray
    (0.01, 0.01, 0.49, 0.49),   # bottom-left: dense tuft
    (0.51, 0.01, 0.99, 0.49),   # bottom-right: airy feathery sprig
]


def _trunk_and_boughs(k):
    k.begin('trunk')

    def bark_flute(theta, u):
        # Broad natural root buttress fluting built right into the lower trunk!
        flare = max(0.0, 1.0 - u * 3.0) ** 1.4
        return 1.0 + 0.24 * flare * math.sin(theta * 5.0 + 0.4) + 0.07 * math.cos(theta * 3.0 - u * 4.5)

    # Graceful slightly S-curved main trunk rising cleanly from Z=0 to Z=7.15 m.
    trunk_pts = [
        (0.00, 0.00, 0.00),
        (0.03, -0.04, 0.95),
        (-0.07, 0.04, 2.55),
        (0.10, 0.09, 4.25),
        (0.02, -0.04, 5.80),
        (-0.10, -0.08, 7.15),
    ]
    trunk_r = [0.92, 0.56, 0.44, 0.39, 0.31, 0.19]
    k.tube(trunk_pts, trunk_r, 'ink_bark', segs_hi=28, segs_lo=10,
           cap_start=True, cap_end=True, wobble=.024, flute=bark_flute, subdiv_hi=3)

    # 4 short gnarled roots hugging closely out of the buttress flare (no starfish spokes) + 2 mossy base rocks.
    root_specs = [
        (0.28, 1.02, 0.32, 0.11, 0.22),
        (1.92, 0.94, 0.28, 0.10, -0.20),
        (3.45, 1.08, 0.33, 0.11, 0.18),
        (5.02, 0.98, 0.29, 0.10, -0.18),
    ]
    for ang, reach, r0, r1, curl in root_specs:
        ca, sa = math.cos(ang), math.sin(ang)
        ca2, sa2 = math.cos(ang + curl), math.sin(ang + curl)
        pts = [
            (ca * 0.34, sa * 0.34, 0.82),
            (ca * (reach * 0.62), sa * (reach * 0.62), 0.34),
            (ca2 * reach, sa2 * reach, 0.10),
        ]
        k.tube(pts, [r0, r0 * 0.72, r1 * 0.85], 'ink_bark',
               segs_hi=14, segs_lo=5, wobble=.020, subdiv_hi=2)
    k.stone((0.68, -0.52, 0.16), (0.58, 0.46, 0.32), 'ink_stone_dark', cuts=6, seed=17, wobble=.015)
    k.stone((-0.76, 0.44, 0.13), (0.48, 0.40, 0.26), 'ink_stone_dark', cuts=6, seed=29, wobble=.012)

    # 5 sweeping primary limbs + 3 secondary forks for picturesque Chinese landscape tree silhouette.
    boughs = [
        ([(0.06, 0.06, 4.25), (1.15, -0.45, 5.20), (2.35, -0.95, 6.10), (3.30, -1.20, 6.75)],
         [0.26, 0.20, 0.14, 0.08]),
        ([(-0.04, 0.05, 4.75), (-1.20, 0.55, 5.75), (-2.45, 1.05, 6.65), (-3.35, 1.35, 7.25)],
         [0.25, 0.19, 0.13, 0.075]),
        ([(0.04, 0.00, 5.35), (0.35, 1.35, 6.45), (0.65, 2.55, 7.35), (0.85, 3.25, 7.90)],
         [0.22, 0.16, 0.11, 0.07]),
        ([(-0.02, -0.05, 5.60), (-0.85, -1.25, 6.60), (-1.75, -2.35, 7.40), (-2.30, -2.95, 7.85)],
         [0.21, 0.15, 0.10, 0.065]),
        ([(-0.08, -0.06, 6.65), (0.25, -0.18, 7.85), (0.52, 0.12, 8.90), (0.32, 0.28, 9.60)],
         [0.18, 0.13, 0.09, 0.055]),
        # Secondary branching arms reaching gracefully toward mid-canopy
        ([(1.15, -0.45, 5.20), (1.75, 0.65, 6.05), (2.15, 1.45, 6.65)], [0.15, 0.10, 0.06]),
        ([(-1.20, 0.55, 5.75), (-1.45, -0.45, 6.45), (-1.55, -1.15, 6.90)], [0.14, 0.095, 0.055]),
        ([(0.35, 1.35, 6.45), (-0.55, 1.95, 7.25), (-1.25, 2.35, 7.85)], [0.13, 0.09, 0.055]),
    ]
    for pts, rads in boughs:
        k.tube(pts, rads, 'ink_bark', segs_hi=14, segs_lo=5, wobble=.014, subdiv_hi=2)


def _canopy(k):
    k.begin('canopy', direct_tex=str(LEAF_ATLAS), alpha=True, mat_name='tree_leaf', cull=False)
    norm_center = Vector((0.0, 0.0, 6.4))

    # 8 layered foliage cloud clusters (center, radius_xy, height_span, card_count, card_scale, seed).
    clouds = [
        ((0.20, 0.10, 9.85), 1.80, 1.15, 12, 2.85, 11),    # sunlit upper crown (peaks at ~11.0 m)
        ((2.85, -1.05, 7.10), 1.75, 0.95, 10, 2.95, 23),   # east-front sweeping bough
        ((-2.85, 1.15, 7.65), 1.80, 1.00, 10, 3.00, 37),   # west-back sweeping bough
        ((0.75, 2.85, 8.20), 1.70, 0.95, 10, 2.85, 51),    # north high bough
        ((-1.95, -2.50, 7.90), 1.65, 0.95, 10, 2.80, 67),  # south-west front bough
        ((1.85, 1.35, 6.85), 1.45, 0.80, 8, 2.65, 83),     # northeast secondary cloud
        ((-1.40, -0.95, 6.80), 1.40, 0.75, 8, 2.60, 97),   # southwest lower filler cloud
        ((-0.85, 2.05, 8.05), 1.40, 0.80, 8, 2.60, 113),   # northwest mid cloud
    ]

    for (cx, cy, cz), rad, hspan, count, scale, seed in clouds:
        for i in range(count):
            # Golden-angle distribution inside each cloud bough for organic non-repeating overlap.
            t = (i + 0.5) / count
            a = seed * 0.73 + i * 2.399963
            rr = rad * (0.18 + 0.82 * math.sqrt(t))
            x = cx + rr * math.cos(a)
            y = cy + rr * math.sin(a)
            # Outer cards droop slightly lower, inner cards sit higher for dome silhouette.
            z = cz + hspan * (0.55 - 0.85 * t) + 0.18 * math.sin(seed + i * 1.9)
            w = scale * (0.86 + 0.28 * ((i * 7 + seed) % 5) / 4.0)
            h = w * (0.88 + 0.20 * ((i * 3 + seed) % 4) / 3.0)
            # Tilt cards gently outward from cloud center (12..34 deg) so they look rich from 50 deg overhead!
            yaw = a + 0.45 * math.sin(seed + i)
            pitch = math.radians(14 + 20 * t)
            roll = math.radians(-10 + 20 * (((i * 5 + seed) % 7) / 6.0))
            uv = QUADS[(i + seed) % 4]
            k.leaf_card((x, y, z), w, h, uv, 'tree_leaf',
                        yaw=yaw, pitch=pitch, roll=roll, arch=0.28, droop=0.22,
                        normal_center=norm_center)


def build(k):
    _trunk_and_boughs(k)
    _canopy(k)

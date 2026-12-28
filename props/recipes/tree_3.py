"""Thanh Moc ink-wash forest tree (variant 3 — stout broad-crowned ancient broadleaf).

Height: ~11.0 m, max 1,500 tris, 2 materials ('tree_3' bark + 'tree_leaf' alpha atlas).
"""
import math
from pathlib import Path
from mathutils import Vector

NAME = 'tree_3'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .065
AO_DISTANCE = .95
AO_STRENGTH = .48

LEAF_ATLAS = Path(__file__).resolve().parents[2] / 'art' / 'ink' / 'library' / 'scenery' / 'leaf_clusters.png'
QUADS = [
    (0.01, 0.51, 0.49, 0.99),
    (0.51, 0.51, 0.99, 0.99),
    (0.01, 0.01, 0.49, 0.49),
    (0.51, 0.01, 0.99, 0.49),
]


def _trunk(k):
    k.begin('trunk')

    def flute(theta, u):
        flare = max(0.0, 1.0 - u * 2.8) ** 1.3
        return 1.0 + 0.26 * flare * math.sin(theta * 6.0 - 0.5)

    # Broad stout gnarled trunk forking low into a wide umbrella crown.
    k.tube([(0.0, 0.0, 0.0), (-0.05, 0.04, 1.10), (-0.12, 0.08, 2.55), (-0.06, 0.02, 4.10), (0.04, -0.04, 5.75)],
           [1.04, 0.66, 0.54, 0.46, 0.28], 'ink_bark', segs_hi=28, segs_lo=10, wobble=.026, flute=flute, subdiv_hi=3)

    # 5 wide low-spreading ancient limbs forming a broad umbrella silhouette.
    boughs = [
        ([(-0.08, 0.04, 3.55), (1.35, -0.85, 4.55), (2.75, -1.55, 5.35), (3.85, -1.90, 5.85)], [0.28, 0.21, 0.14, 0.08]),
        ([(-0.08, 0.04, 3.80), (-1.45, -0.95, 4.85), (-2.85, -1.65, 5.65), (-3.80, -2.05, 6.20)], [0.27, 0.20, 0.13, 0.075]),
        ([(-0.04, 0.02, 4.25), (1.30, 1.35, 5.35), (2.55, 2.45, 6.25), (3.45, 3.05, 6.80)], [0.25, 0.18, 0.12, 0.07]),
        ([(-0.04, 0.02, 4.45), (-1.40, 1.25, 5.55), (-2.65, 2.25, 6.45), (-3.45, 2.80, 7.00)], [0.24, 0.17, 0.11, 0.065]),
        ([(0.02, -0.02, 5.45), (0.18, 0.12, 7.05), (-0.10, 0.25, 8.45)], [0.22, 0.15, 0.08]),
    ]
    for pts, rads in boughs:
        k.tube(pts, rads, 'ink_bark', segs_hi=14, segs_lo=5, wobble=.016, subdiv_hi=2)

    for ang, reach, r0 in ((0.6, 1.15, 0.34), (2.1, 1.08, 0.31), (3.7, 1.18, 0.33), (5.3, 1.05, 0.30)):
        ca, sa = math.cos(ang), math.sin(ang)
        k.tube([(ca * 0.38, sa * 0.38, 0.88), (ca * reach * 0.65, sa * reach * 0.65, 0.36), (ca * reach, sa * reach, 0.10)],
               [r0, r0 * 0.72, 0.10], 'ink_bark', segs_hi=12, segs_lo=5, wobble=.018)
    k.stone((0.78, 0.58, 0.16), (0.60, 0.50, 0.32), 'ink_stone_dark', cuts=6, seed=73, wobble=.014)


def _canopy(k):
    k.begin('canopy', direct_tex=str(LEAF_ATLAS), alpha=True, mat_name='tree_leaf', cull=False)
    norm_center = Vector((0.0, 0.0, 5.8))
    clouds = [
        ((0.0, 0.15, 9.65), 2.10, 1.20, 12, 3.05, 19),
        ((3.35, -1.65, 6.25), 1.95, 1.00, 10, 3.10, 29),
        ((-3.30, -1.75, 6.55), 1.95, 1.00, 10, 3.10, 41),
        ((2.95, 2.65, 7.15), 1.90, 1.00, 10, 3.00, 53),
        ((-2.95, 2.45, 7.35), 1.90, 1.00, 10, 3.00, 67),
        ((0.25, -2.15, 7.45), 1.75, 0.90, 9, 2.85, 79),
        ((-0.25, 2.15, 7.85), 1.75, 0.90, 9, 2.85, 91),
        ((1.85, 0.25, 7.75), 1.65, 0.85, 8, 2.80, 103),
    ]
    for (cx, cy, cz), rad, hspan, count, scale, seed in clouds:
        for i in range(count):
            t = (i + 0.5) / count
            a = seed * 0.73 + i * 2.399963
            rr = rad * (0.18 + 0.82 * math.sqrt(t))
            x = cx + rr * math.cos(a)
            y = cy + rr * math.sin(a)
            z = cz + hspan * (0.55 - 0.85 * t) + 0.16 * math.sin(seed + i * 1.9)
            w = scale * (0.86 + 0.28 * ((i * 7 + seed) % 5) / 4.0)
            h = w * (0.88 + 0.20 * ((i * 3 + seed) % 4) / 3.0)
            k.leaf_card((x, y, z), w, h, QUADS[(i + seed) % 4], 'tree_leaf',
                        yaw=a + 0.4 * math.sin(seed + i),
                        pitch=math.radians(12 + 20 * t),
                        roll=math.radians(-10 + 20 * (((i * 5 + seed) % 7) / 6.0)),
                        arch=0.30, droop=0.22, normal_center=norm_center)


def build(k):
    _trunk(k)
    _canopy(k)

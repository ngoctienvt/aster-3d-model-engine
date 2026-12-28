"""Thanh Moc ink-wash forest tree (variant 2 — tall wind-swept twin-leader silhouette).

Height: ~11.0 m, max 1,500 tris, 2 materials ('tree_2' bark + 'tree_leaf' alpha atlas).
"""
import math
from pathlib import Path
from mathutils import Vector

NAME = 'tree_2'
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
        flare = max(0.0, 1.0 - u * 3.0) ** 1.4
        return 1.0 + 0.22 * flare * math.sin(theta * 5.0 + 1.1)

    # Leaning twin-leader Chinese mountain tree trunk.
    k.tube([(0.0, 0.0, 0.0), (0.08, -0.04, 1.05), (0.22, -0.08, 2.50), (0.36, -0.02, 3.85)],
           [0.84, 0.52, 0.42, 0.36], 'ink_bark', segs_hi=26, segs_lo=9, wobble=.022, flute=flute, subdiv_hi=3)
    # High curving eastern leader reaching Z=8.4 m.
    k.tube([(0.34, -0.02, 3.70), (0.85, 0.24, 5.20), (1.15, 0.48, 6.80), (0.85, 0.35, 8.30)],
           [0.32, 0.24, 0.17, 0.09], 'ink_bark', segs_hi=18, segs_lo=7, wobble=.016, subdiv_hi=2)
    # Sweeping lower western leader curving out to (-3.2, -0.8, 6.9).
    k.tube([(0.32, -0.02, 3.60), (-0.75, -0.35, 4.75), (-2.05, -0.75, 5.85), (-3.15, -0.90, 6.65)],
           [0.29, 0.21, 0.14, 0.075], 'ink_bark', segs_hi=16, segs_lo=6, wobble=.016, subdiv_hi=2)
    # Secondary spreading boughs.
    boughs = [
        ([(0.85, 0.24, 5.20), (2.05, -0.55, 6.20), (3.10, -1.05, 6.85)], [0.18, 0.12, 0.065]),
        ([(1.05, 0.40, 6.20), (0.45, 1.65, 7.25), (0.05, 2.55, 7.90)], [0.16, 0.11, 0.06]),
        ([(-0.75, -0.35, 4.75), (-1.25, 0.85, 5.75), (-1.55, 1.85, 6.55)], [0.15, 0.10, 0.055]),
        ([(0.95, 0.38, 7.25), (1.95, 1.05, 8.20), (2.65, 1.45, 8.75)], [0.13, 0.09, 0.05]),
    ]
    for pts, rads in boughs:
        k.tube(pts, rads, 'ink_bark', segs_hi=14, segs_lo=5, wobble=.014, subdiv_hi=2)

    # 3 short hugging roots + mossy base rock.
    for ang, reach, r0 in ((0.4, 0.96, 0.28), (2.5, 1.04, 0.30), (4.6, 0.92, 0.26)):
        ca, sa = math.cos(ang), math.sin(ang)
        k.tube([(ca * 0.30, sa * 0.30, 0.78), (ca * reach * 0.65, sa * reach * 0.65, 0.32), (ca * reach, sa * reach, 0.10)],
               [r0, r0 * 0.70, 0.09], 'ink_bark', segs_hi=12, segs_lo=5, wobble=.016)
    k.stone((-0.55, -0.52, 0.14), (0.50, 0.42, 0.28), 'ink_stone_dark', cuts=6, seed=41, wobble=.012)


def _canopy(k):
    k.begin('canopy', direct_tex=str(LEAF_ATLAS), alpha=True, mat_name='tree_leaf', cull=False)
    norm_center = Vector((0.35, 0.10, 6.6))
    # Tall tiered wind-swept cloud silhouette (peaks cleanly at ~11.0 m).
    clouds = [
        ((0.85, 0.35, 9.75), 1.85, 1.15, 12, 2.85, 17),
        ((2.45, 1.25, 8.75), 1.55, 0.95, 9, 2.70, 31),
        ((2.85, -0.95, 7.15), 1.65, 0.90, 9, 2.80, 43),
        ((-2.85, -0.80, 6.95), 1.75, 0.95, 10, 2.90, 59),
        ((0.15, 2.35, 8.15), 1.55, 0.90, 9, 2.75, 71),
        ((-1.35, 1.65, 6.80), 1.45, 0.80, 8, 2.65, 89),
        ((-0.45, -1.25, 7.60), 1.40, 0.80, 8, 2.60, 101),
    ]
    for (cx, cy, cz), rad, hspan, count, scale, seed in clouds:
        for i in range(count):
            t = (i + 0.5) / count
            a = seed * 0.73 + i * 2.399963
            rr = rad * (0.18 + 0.82 * math.sqrt(t))
            x = cx + rr * math.cos(a)
            y = cy + rr * math.sin(a)
            z = cz + hspan * (0.55 - 0.85 * t) + 0.16 * math.sin(seed + i * 1.7)
            w = scale * (0.86 + 0.28 * ((i * 7 + seed) % 5) / 4.0)
            h = w * (0.88 + 0.20 * ((i * 3 + seed) % 4) / 3.0)
            k.leaf_card((x, y, z), w, h, QUADS[(i + seed) % 4], 'tree_leaf',
                        yaw=a + 0.4 * math.sin(seed + i),
                        pitch=math.radians(14 + 20 * t),
                        roll=math.radians(-10 + 20 * (((i * 5 + seed) % 7) / 6.0)),
                        arch=0.28, droop=0.22, normal_center=norm_center)


def build(k):
    _trunk(k)
    _canopy(k)

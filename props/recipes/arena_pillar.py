"""Ancient Temple Arena Perimeter Pillar (Trụ quanh sân Đền Rễ Cổ).

Exact dimensions: base radius ~1.15 m, height 8.5 m, max 1,500 tris, 2 materials:
  1) 'arena_pillar' baked mossy carved stone column + coiling ancient roots (768 px)
  2) 'jade-glow' luminous jade spirit rune ring near upper shaft (Z = 6.5 m)
"""
import math

NAME = 'arena_pillar'
TEXTURE = 768
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .065
AO_DISTANCE = .95
AO_STRENGTH = .46


def _column_and_roots(k):
    k.begin('pillar')
    # Monumental stepped octagonal mossy temple stone column (r = 1.18 m at base -> 0.84 m at neck, H = 8.50 m).
    prof = [
        (0.0, 0.0), (1.20, 0.0), (1.16, 0.32), (1.06, 0.58), (1.02, 0.82),
        (0.96, 0.92), (0.94, 3.80), (0.88, 6.20), (0.86, 7.65),
        (1.06, 7.82), (1.14, 8.12), (0.98, 8.32), (0.76, 8.50), (0.0, 8.50),
    ]
    k.lathe(prof, 'ink_temple_stone', segs_hi=32, segs_lo=10, wobble=.016, cap_bot=False, cap_top=False)
    if k.hi:
        # Carved horizontal stone molding rings & antique-gold collar bands baked onto the shaft.
        for rz, rr in ((1.05, 0.99), (4.10, 0.96), (6.05, 0.91), (7.72, 1.04)):
            k.lathe([(rr * 0.92, rz - 0.10), (rr * 1.04, rz - 0.06), (rr * 1.04, rz + 0.06), (rr * 0.92, rz + 0.10)],
                    'ink_stone_dark', segs_hi=28, segs_lo=8, closed=True)

    # Two thick ancient gnarled roots spiraling organically up from the ground around the column!
    for idx, (a0, z_top, dir_s) in enumerate(((0.2, 5.4, 1.0), (3.4, 4.2, -1.0))):
        pts, rads = [], []
        steps = 10
        for s in range(steps + 1):
            t = s / steps
            a = a0 + dir_s * t * 3.8
            r = (1.36 - 0.38 * (t ** 0.7)) if t < 0.25 else (1.02 - 0.08 * t)
            z = 0.06 + t * (z_top - 0.06)
            pts.append((r * math.cos(a), r * math.sin(a), z))
            rads.append(0.24 * (1.0 - 0.62 * t))
        k.tube(pts, rads, 'ink_bark', segs_hi=14, segs_lo=5, wobble=.018, subdiv_hi=2)

    # Two mossy base crag stones anchoring the column into the temple courtyard floor.
    k.crag((1.05, -0.58, 0.0), (0.95, 0.82, 0.56), 'ink_cliff', sides=6, tiers=2, seed=17, wobble=.015)
    k.crag((-0.92, 0.72, 0.0), (0.85, 0.76, 0.48), 'ink_cliff', sides=5, tiers=2, seed=29, wobble=.012)


def _rune_ring(k):
    k.begin('jade_glow', mat_name='jade-glow', cull=False,
            solid_mat={'color': (0.40, 0.95, 0.66, 1.0), 'emission': (0.22, 0.88, 0.52, 1.0), 'strength': 1.35, 'roughness': 0.7})
    # Luminous carved emerald-jade spirit seal ring encircling the upper column at Z = 6.50 m.
    pts = [(1.02 * math.cos(2 * math.pi * i / 16), 1.02 * math.sin(2 * math.pi * i / 16), 6.50) for i in range(17)]
    k.tube(pts, 0.068, 'jade', segs_hi=10, segs_lo=5, cap_start=False, cap_end=False, subdiv_hi=1)


def build(k):
    _column_and_roots(k)
    _rune_ring(k)

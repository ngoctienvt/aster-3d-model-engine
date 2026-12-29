"""Sculpted Frosted Alpine Spruce / Frozen Pine (Cây Thông Tuyết Tán Cành Rủ — WuWa / Cithrel's Fall Style).

Replaces bulbous snow-cap cones with a gnarled wind-bent dark trunk, exposed roots, and 5 descending whorls
of drooping feathered evergreen pine boughs (`ice_pine_foliage`) carrying thick sculpted snow on upper needles.
Dimensions: ~4.8 m wide x 4.6 m deep x 8.0 m tall.
"""
import math
import bmesh
from mathutils import Matrix

NAME = 'frozen_pine_dead'
TEXTURE = 1024
STYLIZED_PBR_MODE = True
SMOOTH_NORMALS = True
CAGE = .055
AO_STRENGTH = .32
AO_TINT = (.64, .74, .92)


def _pine_bough(k, origin, angle, length, width, droop, seed=1):
    """Build a sculpted tapering evergreen spruce frond drooping gracefully under snow weight."""
    bm = bmesh.new()
    segs = 4
    rings = []
    for i in range(segs + 1):
        t = i / segs
        # Arch slightly upward then droop down under heavy alpine snow
        r_len = length * t
        z_off = -droop * (t ** 1.45) + 0.14 * math.sin(t * math.pi)
        w = width * (0.28 + 0.85 * math.sin(min(1.0, t * 1.15) * math.pi * 0.72)) * (1.0 - 0.82 * (t ** 1.6))
        h_top = (0.26 * (1.0 - 0.72 * t)) + 0.05 * math.sin(seed + t * 5.0)
        h_bot = 0.14 * (1.0 - 0.75 * t)
        if i == segs:
            tip = bm.verts.new((r_len, 0.0, z_off - 0.04))
            rings.append([tip])
        else:
            # 5-point scalloped diamond cross-section (thick snow-crowned ridge on top, serrated bough edges)
            v_l = bm.verts.new((r_len, -w, z_off - h_bot * 0.4))
            v_lt = bm.verts.new((r_len, -w * 0.48, z_off + h_top * 0.72))
            v_t = bm.verts.new((r_len, 0.0, z_off + h_top))
            v_rt = bm.verts.new((r_len, w * 0.48, z_off + h_top * 0.72))
            v_r = bm.verts.new((r_len, w, z_off - h_bot * 0.4))
            v_b = bm.verts.new((r_len, 0.0, z_off - h_bot))
            rings.append([v_l, v_lt, v_t, v_rt, v_r, v_b])
    for r0, r1 in zip(rings[:-1], rings[1:]):
        if len(r1) == 1:
            tip = r1[0]
            for j in range(len(r0)):
                bm.faces.new((r0[j], r0[(j + 1) % len(r0)], tip))
        else:
            n = len(r0)
            for j in range(n):
                bm.faces.new((r0[j], r0[(j + 1) % n], r1[(j + 1) % n], r1[j]))
    bm.faces.new(rings[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mat = Matrix.Translation(origin) @ Matrix.Rotation(angle, 4, 'Z')
    bmesh.ops.transform(bm, matrix=mat, verts=bm.verts)
    return k._finish(bm, 'ice_pine_foliage', wobble=0.022 if k.hi else 0.0)


def build(k):
    k.begin('pine')
    # Rooted snow mound + gnarled wind-swept alpine trunk
    k.crag((0.0, 0.0, 0.0), (2.15, 2.00, 0.65), 'ice_snow', sides=8, tiers=2, seed=13, wobble=.016)
    trunk = [(0.0, 0.0, 0.12), (0.14, -0.08, 1.95), (0.36, -0.16, 4.10), (0.20, -0.08, 6.25), (0.06, 0.02, 7.85)]
    k.tube(trunk, [0.36, 0.27, 0.20, 0.12, 0.04], 'ice_pine_bark', segs_hi=10, segs_lo=8, wobble=.012, subdiv_hi=1)

    # Exposed roots gripping frozen stone
    for i in range(4):
        a = i * math.pi * 0.5 + 0.38
        k.tube([(0.18 * math.cos(a), 0.18 * math.sin(a), 0.78),
                (0.68 * math.cos(a), 0.68 * math.sin(a), 0.30),
                (1.12 * math.cos(a), 1.12 * math.sin(a), 0.04)],
               [0.15, 0.10, 0.05], 'ice_pine_bark', segs_hi=8, segs_lo=6, wobble=.008, subdiv_hi=1)

    # 5 descending whorls of sweeping snow-laden evergreen spruce fronds
    whorls = [
        # (z, count, base_angle, length, width, droop, ox, oy)
        (2.35, 6, 0.15, 2.45, 0.96, 0.92, 0.16, -0.10),
        (3.45, 6, 0.68, 2.15, 0.86, 0.80, 0.28, -0.14),
        (4.55, 5, 0.32, 1.82, 0.76, 0.68, 0.32, -0.14),
        (5.60, 5, 0.95, 1.42, 0.64, 0.54, 0.24, -0.10),
        (6.55, 4, 0.45, 0.98, 0.48, 0.38, 0.14, -0.04),
    ]
    for wi, (bz, cnt, a0, blen, bw, droop, ox, oy) in enumerate(whorls):
        for i in range(cnt):
            ang = a0 + (i / cnt) * math.tau + 0.16 * math.sin(wi * 3.1 + i * 2.3)
            lv = blen * (0.88 + 0.22 * (0.5 + 0.5 * math.cos(wi * 1.9 + i * 2.7)))
            _pine_bough(k, (ox, oy, bz), ang, lv, bw, droop, seed=wi * 10 + i)

    # Sculpted snow-laden spruce spire leader at top (7.0 -> 8.15 m)
    _pine_bough(k, (0.08, 0.0, 7.25), 0.2, 0.68, 0.36, -0.58, seed=91)
    _pine_bough(k, (0.08, 0.0, 7.25), 2.3, 0.66, 0.36, -0.56, seed=92)
    _pine_bough(k, (0.08, 0.0, 7.25), 4.4, 0.65, 0.36, -0.56, seed=93)

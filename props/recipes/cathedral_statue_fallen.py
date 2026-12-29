"""Sculpted Fallen Gothic Choir Angel Statue (Tượng Thiên Thần Ca Đoàn Đổ Nát — AAA Sculpted Detail).

Upgraded with pleated fluted stone robes, distinct veiled Gothic cowl hood & bowed head, ornate antique-brass
stole & spoked choir halo, layered curved feathered stone wing plumes, and cleaved glacier crystals.
Dimensions: ~3.8 m wide x 2.9 m deep x 3.5 m tall.
"""
import math
import bmesh
from mathutils import Matrix

NAME = 'cathedral_statue_fallen'
TEXTURE = 1024
STYLIZED_PBR_MODE = True
SMOOTH_NORMALS = True
CAGE = .060
AO_STRENGTH = .34
AO_TINT = (.64, .74, .92)


def _pleated_robe(k, center, tilt):
    """Sculpted Gothic choir robe with vertical carved drapery folds, cinched waist, and draped mantle."""
    bm = bmesh.new()
    segs = 28 if k.hi else 24
    # (z, base_r, pleat_amp, pleat_freq)
    profile = [
        (0.00, 0.92, 0.08, 9),
        (0.45, 0.78, 0.07, 9),
        (0.95, 0.62, 0.06, 9),
        (1.42, 0.44, 0.04, 8),   # cinched choir waist
        (1.85, 0.56, 0.04, 7),   # draped chest & cape shoulders
        (2.18, 0.52, 0.03, 6),   # broad stone mantle
        (2.38, 0.30, 0.015, 6),  # neck & cowl base
    ]
    rings = []
    for z, br, amp, freq in profile:
        ring = []
        for i in range(segs):
            a = i * math.tau / segs
            # Asymmetric flowing robe drape (deeper folds along lower skirt & sides)
            r = br + amp * math.sin(a * freq + z * 0.9) + (amp * 0.45) * math.cos(a * (freq - 3) - z * 0.5)
            # Slightly narrower front-to-back chest silhouette
            x = r * math.cos(a) * 1.06
            y = r * math.sin(a) * 0.88
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(segs):
            bm.faces.new((r0[i], r0[(i + 1) % segs], r1[(i + 1) % segs], r1[i]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ tilt, verts=bm.verts)
    return k._finish(bm, 'ice_granite', wobble=0.014 if k.hi else 0.0)


def _curved_feather(k, pos, length, width, rot_xyz):
    """Tapered beveled stone angel feather plume (replaces flat rectangular plank)."""
    bm = bmesh.new()
    segs = 4
    rings = []
    for i in range(segs + 1):
        t = i / segs
        z = length * t
        curve_x = -0.22 * length * (t ** 1.8)
        w = width * math.sin(max(0.08, min(0.98, 0.14 + t * 0.84)) * math.pi)
        th = 0.08 * (1.0 - 0.55 * t)
        if i == segs:
            rings.append([bm.verts.new((curve_x, 0.0, z))])
        else:
            rings.append([
                bm.verts.new((curve_x - w * 0.5, 0.0, z)),
                bm.verts.new((curve_x, th, z)),
                bm.verts.new((curve_x + w * 0.5, 0.0, z)),
                bm.verts.new((curve_x, -th, z)),
            ])
    for r0, r1 in zip(rings[:-1], rings[1:]):
        if len(r1) == 1:
            for j in range(4):
                bm.faces.new((r0[j], r0[(j + 1) % 4], r1[0]))
        else:
            for j in range(4):
                bm.faces.new((r0[j], r0[(j + 1) % 4], r1[(j + 1) % 4], r1[j]))
    bm.faces.new(rings[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    rot = Matrix.Rotation(rot_xyz[2], 4, 'Z') @ Matrix.Rotation(rot_xyz[1], 4, 'Y') @ Matrix.Rotation(rot_xyz[0], 4, 'X')
    bmesh.ops.transform(bm, matrix=Matrix.Translation(pos) @ rot, verts=bm.verts)
    return k._finish(bm, 'ice_granite', wobble=0.008 if k.hi else 0.0)


def build(k):
    k.begin('statue_stone')
    # Ruined stepped Gothic plinth & sculpted snowdrift base
    k.crag((0.0, 0.0, 0.0), (3.70, 2.85, 0.82), 'ice_snow', sides=8, tiers=2, seed=17, wobble=.018)
    k.slab((-0.30, 0.08, 0.44), (2.15, 1.75, 0.62), 'ice_granite_dark', bevel=.040, wobble=.012,
           turn=Matrix.Rotation(0.22, 4, 'Y') @ Matrix.Rotation(0.16, 4, 'Z'))
    k.slab((-0.26, 0.06, 0.78), (1.78, 1.44, 0.24), 'ice_granite', bevel=.025, wobble=.008,
           turn=Matrix.Rotation(0.22, 4, 'Y') @ Matrix.Rotation(0.16, 4, 'Z'))

    # Tilted choir angel monument leaning 24 deg into the ice
    tilt = Matrix.Rotation(math.radians(24), 4, 'Y') @ Matrix.Rotation(math.radians(-10), 4, 'X')
    base_pt = (-0.22, 0.04, 0.48)
    _pleated_robe(k, base_pt, tilt)

    # Distinct hooded Gothic cowl & bowed contemplative face
    head_pos = (0.76, -0.30, 2.74)
    head_rot = tilt @ Matrix.Rotation(math.radians(22), 4, 'X')
    k.lathe([(0.0, 0.0), (0.28, 0.04), (0.34, 0.22), (0.32, 0.46), (0.22, 0.64), (0.0, 0.72)],
            'ice_granite', segs_hi=18, segs_lo=14, center=head_pos, wobble=.012, turn=head_rot)
    # Recessed dark face stone inside the cowl opening
    k.lathe([(0.0, 0.0), (0.17, 0.08), (0.19, 0.26), (0.13, 0.42), (0.0, 0.46)],
            'ice_granite_dark', segs_hi=14, segs_lo=10, center=(0.76, -0.44, 2.72), wobble=.005, turn=head_rot)

    # Folded praying sleeves holding a broken bronze choir staff across the chest
    k.tube([(0.12, -0.22, 1.88), (0.44, -0.48, 2.02), (0.68, -0.44, 2.18)], [0.18, 0.15, 0.13], 'ice_granite', segs_hi=12, segs_lo=8, wobble=.008, subdiv_hi=1)
    k.tube([(0.92, -0.10, 2.16), (0.74, -0.44, 2.04), (0.48, -0.48, 2.02)], [0.17, 0.14, 0.12], 'ice_granite', segs_hi=12, segs_lo=8, wobble=.008, subdiv_hi=1)
    # Antique-brass choir sash & broken staff + ornate spoked halo behind the hooded head
    k.tube([(0.52, -0.48, 2.02), (0.28, -0.50, 1.15)], [0.055, 0.048], 'ice_brass', segs_hi=10, segs_lo=8, subdiv_hi=1)
    halo_pts = [(0.82 + 0.56 * math.cos(a), 0.14, 2.98 + 0.56 * math.sin(a)) for a in [math.radians(-35 + i * 26) for i in range(10)]]
    k.tube(halo_pts, 0.052, 'ice_brass', segs_hi=10, segs_lo=8, subdiv_hi=1)
    # 5 antique-brass radiant crown spikes along the intact halo arc
    for a_deg in (-10, 35, 80, 125, 170):
        ar = math.radians(a_deg)
        p0 = (0.82 + 0.56 * math.cos(ar), 0.14, 2.98 + 0.56 * math.sin(ar))
        p1 = (0.82 + 0.82 * math.cos(ar), 0.14, 2.98 + 0.82 * math.sin(ar))
        k.tube([p0, p1], [0.036, 0.008], 'ice_brass', segs_hi=8, segs_lo=6, subdiv_hi=1)

    # Sweeping two-tier curved feathered left angel wing (primary + covert plumes)
    k.tube([(-0.08, 0.22, 2.28), (-0.75, 0.34, 2.75), (-1.45, 0.42, 2.52)], [0.16, 0.13, 0.08], 'ice_granite', segs_hi=10, segs_lo=8, subdiv_hi=1)
    for i in range(7):
        ang = math.radians(-22 + i * 11)
        fl = 2.25 - i * 0.20
        px = -0.62 - i * 0.17
        pz = 2.55 - i * 0.14
        _curved_feather(k, (px, 0.34 + i * 0.03, pz), fl, 0.34, (0.20, ang - 0.65, 0.22))
    # Upper secondary covert feather layer for sculptural depth
    for i in range(5):
        ang = math.radians(-14 + i * 11)
        _curved_feather(k, (-0.48 - i * 0.15, 0.26, 2.48 - i * 0.10), 1.35 - i * 0.12, 0.28, (0.14, ang - 0.58, 0.18))

    # Shattered right wing stump
    for i in range(3):
        _curved_feather(k, (0.88 + i * 0.12, 0.26, 2.38 - i * 0.14), 1.05 - i * 0.15, 0.30, (0.12, 0.68 + i * 0.14, -0.22))

    # Cleaved glacier crystals bursting around the ruined plinth
    k.begin('statue_ice', mat_name='ice_crystal_mat', cull=False,
            solid_mat={'color': (0.20, 0.58, 0.82, 1.0), 'roughness': 0.10})
    o1 = k.crag((1.05, -0.48, 0.05), (0.95, 0.85, 2.65), 'ice_crystal', sides=6, tiers=3, seed=21, lean=(0.45, -0.25), tilt_top=0.38)
    o2 = k.crag((1.48, -0.24, 0.05), (0.65, 0.58, 1.75), 'ice_crystal', sides=5, tiers=2, seed=37, lean=(0.38, -0.18), tilt_top=0.35)
    o3 = k.crag((-1.25, -0.52, 0.05), (0.72, 0.65, 1.65), 'ice_crystal', sides=5, tiers=2, seed=53, lean=(-0.32, -0.22), tilt_top=0.36)
    for o in (o1, o2, o3):
        o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons))

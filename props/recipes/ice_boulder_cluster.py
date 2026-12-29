"""Chunky Alpine Slate Boulder Cluster with Snow Caps & Ice Shards (Cụm Đá Hộc Tuyết).

Grounds corridor corners, bends, and ruined wall bases in Cithrel's Fall chunky stylized masonry style.
Dimensions: ~3.2 m wide x 2.6 m deep x 1.85 m tall, flat bottom at Z = 0.
"""
import math
import bmesh
from mathutils import Matrix

NAME = 'ice_boulder_cluster'
TEXTURE = 512
STYLIZED_PBR_MODE = True
SMOOTH_NORMALS = False
CAGE = .060
AO_STRENGTH = .26
AO_TINT = (.68, .78, .94)


def _crystal(k, pos, rx, ry, h, seed, lean):
    bm = bmesh.new()
    angles = [2 * math.pi * i / 5 + 0.14 * math.sin(seed + i * 2.1) for i in range(5)]
    rings = []
    for u, sr in ((0.0, 1.0), (0.58, 0.78)):
        rings.append([bm.verts.new((lean[0] * u + rx * sr * math.cos(a), lean[1] * u + ry * sr * math.sin(a), h * u)) for a in angles])
    apex = bm.verts.new((lean[0], lean[1], h))
    for i in range(5):
        j = (i + 1) % 5
        bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
        bm.faces.new((rings[1][i], rings[1][j], apex))
    bm.faces.new(rings[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(pos), verts=bm.verts)
    obj = k._finish(bm, 'ice_crystal')
    obj.data.polygons.foreach_set('use_smooth', [False] * len(obj.data.polygons))
    return obj


def build(k):
    k.begin('boulders')
    o1 = k.crag((0.0, 0.0, 0.0), (2.15, 1.85, 1.78), 'ice_granite', sides=7, tiers=3, seed=19, lean=(0.14, -0.12), tilt_top=0.25, wobble=.022)
    o2 = k.crag((-1.05, -0.35, 0.0), (1.42, 1.25, 1.12), 'ice_granite_dark', sides=6, tiers=3, seed=31, lean=(-0.12, -0.10), tilt_top=0.20, wobble=.018)
    o3 = k.crag((1.02, -0.45, 0.0), (1.28, 1.15, 0.92), 'ice_granite', sides=6, tiers=2, seed=43, wobble=.016)
    k.crag((0.05, -0.82, 0.0), (1.95, 1.10, 0.56), 'ice_snow', sides=7, tiers=2, seed=59, wobble=.018)
    for o in (o1, o2, o3):
        o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons))

    k.begin('boulder_ice', mat_name='ice_crystal_mat', cull=False,
            solid_mat={'color': (0.20, 0.58, 0.82, 1.0), 'roughness': 0.10})
    _crystal(k, (0.52, -0.58, 0.04), 0.28, 0.24, 1.48, 7, (0.28, -0.26))
    _crystal(k, (-0.58, -0.62, 0.04), 0.22, 0.18, 1.05, 17, (-0.22, -0.22))

"""3D Jagged Glacier Barricade Gate (Cổng Gai Băng 3D khóa Encounter).

Replaces the legacy 2D PlaneGeometry GATE_FRAGMENT shader!
Unit width ~2.4 m (scales cleanly along X to match widthAt(LANES, z)), height ~4.4 m.
"""
import math
import bmesh
from mathutils import Matrix

NAME = 'ice_gate_thorns'
TEXTURE = 512
STYLIZED_PBR_MODE = True
SMOOTH_NORMALS = False
CAGE = .045
AO_STRENGTH = .24
AO_TINT = (.68, .78, .96)


def _thorn(k, pos, rx, ry, h, lean):
    bm = bmesh.new()
    angles = [2 * math.pi * i / 5 + 0.12 * i for i in range(5)]
    rings = [
        [bm.verts.new((rx * math.cos(a), ry * math.sin(a), 0.0)) for a in angles],
        [bm.verts.new((lean[0] * 0.55 + rx * 0.68 * math.cos(a), lean[1] * 0.55 + ry * 0.68 * math.sin(a), h * 0.55)) for a in angles],
    ]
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
    k.begin('gate_base')
    k.crag((0.0, 0.0, 0.0), (2.45, 0.95, 0.36), 'ice_snow', sides=6, tiers=2, seed=11, wobble=.015)

    k.begin('gate_thorns', mat_name='ice_crystal_mat', cull=False,
            solid_mat={'color': (0.22, 0.62, 0.86, 1.0), 'roughness': 0.10})
    specs = [
        ((-0.95, 0.05, 0.0), 0.24, 0.20, 3.45, (-0.18, 0.08)),
        ((-0.52, -0.12, 0.0), 0.28, 0.22, 4.15, (0.12, -0.15)),
        ((0.00, 0.08, 0.0), 0.30, 0.24, 4.40, (-0.08, 0.12)),
        ((0.50, -0.10, 0.0), 0.26, 0.22, 3.95, (0.16, -0.14)),
        ((0.94, 0.06, 0.0), 0.23, 0.19, 3.25, (0.20, 0.10)),
        ((-0.24, 0.22, 0.0), 0.18, 0.16, 2.35, (-0.12, 0.26)),
        ((0.28, -0.22, 0.0), 0.18, 0.16, 2.45, (0.14, -0.26)),
    ]
    for pos, rx, ry, h, lean in specs:
        _thorn(k, pos, rx, ry, h, lean)

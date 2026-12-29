"""Boss 1 'Nốt Đọng' Crystallized Organ-Pipe Column (Cột Băng Nốt Đọng của Ca Trưởng).

Slender, musical organ-pipe inspired faceted glacier spire with antique brass collar ring
and frost-violet crystalline resonance. Footprint radius ~0.80 m, height ~4.9 m.
"""
import math
import bmesh
from mathutils import Matrix

NAME = 'ice_column_boss_note'
TEXTURE = 512
STYLIZED_PBR_MODE = True
SMOOTH_NORMALS = False
CAGE = .050
AO_STRENGTH = .24
AO_TINT = (.70, .74, .96)


def _organ_shard(k, pos, r, h, sides=6, lean=(0.0, 0.0), yaw=0.0):
    bm = bmesh.new()
    angles = [2 * math.pi * i / sides for i in range(sides)]
    rings = []
    for u, sr in ((0.0, 1.0), (0.68, 0.84), (0.82, 0.72)):
        ox, oy = lean[0] * u, lean[1] * u
        rings.append([bm.verts.new((ox + r * sr * math.cos(a), oy + r * sr * math.sin(a), h * u)) for a in angles])
    apex = bm.verts.new((lean[0], lean[1], h))
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    for i in range(sides):
        bm.faces.new((rings[-1][i], rings[-1][(i + 1) % sides], apex))
    bm.faces.new(rings[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.35]
    if sharp:
        bmesh.ops.bevel(bm, geom=sharp, offset=r * 0.05, segments=1, profile=0.5, affect='EDGES', clamp_overlap=True)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(pos) @ Matrix.Rotation(yaw, 4, 'Z'), verts=bm.verts)
    obj = k._finish(bm, 'ice_crystal')
    obj.data.polygons.foreach_set('use_smooth', [False] * len(obj.data.polygons))
    return obj


def build(k):
    k.begin('note_collar')
    # Ornate antique-brass & dark-slate resonator ring anchoring the frozen musical note
    k.lathe([(0.0, 0.0), (0.82, 0.0), (0.76, 0.24), (0.62, 0.38), (0.0, 0.40)], 'ice_granite_dark', segs_hi=16, segs_lo=14, cap_bot=False, cap_top=False)
    k.lathe([(0.66, 0.36), (0.74, 0.42), (0.74, 0.56), (0.64, 0.62)], 'ice_brass', segs_hi=16, segs_lo=14, closed=True)

    k.begin('note_ice', mat_name='ice_crystal_boss_mat', cull=False,
            solid_mat={'color': (0.30, 0.52, 0.90, 1.0), 'roughness': 0.10})
    # Central towering organ-crystal needle + 4 flanking harmonic crystal pipes
    _organ_shard(k, (0.0, 0.0, 0.15), 0.36, 4.75, sides=6, lean=(0.05, -0.04))
    for i, (r, h, d, lean_k) in enumerate(((0.24, 3.45, 0.38, 0.18), (0.22, 2.85, 0.38, 0.22),
                                           (0.20, 2.35, 0.36, 0.24), (0.18, 1.90, 0.34, 0.26))):
        a = i * math.pi * 0.5 + 0.35
        _organ_shard(k, (d * math.cos(a), d * math.sin(a), 0.12), r, h, sides=6,
                     lean=(lean_k * math.cos(a), lean_k * math.sin(a)), yaw=a)

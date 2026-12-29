"""AAA Stratified Glacial Cliff Cluster (Vách Sông Băng Phân Tầng — WuWa Mt. Firmament × Cithrel's Fall).

Dimensions: ~6.8 m wide x 4.9 m deep x 8.0 m tall, anchored flat at Z = 0.
Sculpted with sharp overhanging angular alpine strata shelves, stepped rock ribs catching thick snow caps,
and razor-sharp beveled glacier blades bursting diagonally through dark slate fractures.
"""
import math
import bmesh
from mathutils import Matrix

NAME = 'ice_cliff_mid'
TEXTURE = 1024
STYLIZED_PBR_MODE = True
SMOOTH_NORMALS = False
CAGE = .085
AO_STRENGTH = .32
AO_TINT = (.64, .74, .92)


def _chiseled_blade(k, base_pos, rx, ry, height, sides=6, seed=1, lean=(0.0, 0.0), yaw=0.0):
    bm = bmesh.new()
    angles = [2 * math.pi * i / sides + 0.16 * math.sin(seed * 2.1 + i * 1.7) for i in range(sides)]
    r_var = [0.80 + 0.30 * (0.5 + 0.5 * math.cos(seed * 2.9 + i * 2.1)) for i in range(sides)]
    tiers = [(0.0, 1.06, 0.0), (0.30, 0.90, 0.06), (0.65, 0.68, 0.14)]
    rings = []
    for u, sr, tilt in tiers:
        ox, oy = lean[0] * (u ** 1.1), lean[1] * (u ** 1.1)
        ring = []
        for a, rv in zip(angles, r_var):
            x = ox + rx * rv * sr * math.cos(a)
            y = oy + ry * rv * sr * math.sin(a)
            z = 0.0 if u == 0.0 else height * u * (1.0 + tilt * math.cos(a - seed))
            ring.append(bm.verts.new((x, y, max(0.0, z))))
        rings.append(ring)
    apex = bm.verts.new((lean[0] + rx * 0.18, lean[1] - ry * 0.12, height * 1.02))
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(sides):
            bm.faces.new((r0[i], r0[(i + 1) % sides], r1[(i + 1) % sides], r1[i]))
    for i in range(sides):
        bm.faces.new((rings[-1][i], rings[-1][(i + 1) % sides], apex))
    bm.faces.new(rings[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.35]
    if sharp:
        bmesh.ops.bevel(bm, geom=sharp, offset=min(rx, ry) * 0.035, segments=1, profile=0.5, affect='EDGES', clamp_overlap=True)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(base_pos) @ Matrix.Rotation(yaw, 4, 'Z'), verts=bm.verts)
    obj = k._finish(bm, 'ice_crystal', wobble=0.005 if k.hi else 0.0)
    obj.data.polygons.foreach_set('use_smooth', [False] * len(obj.data.polygons))
    return obj


def _rock_mass(k):
    k.begin('cliff_rock')
    # Primary soaring stratified granite crag with stepped alpine shelves
    o1 = k.crag((0.0, 0.35, 0.0), (4.85, 3.80, 7.90), 'ice_granite', sides=9, tiers=5, seed=13,
                lean=(-0.55, -0.68), tilt_top=0.36, wobble=.032)
    # Overhanging stepped geological strata shelves catching bright snow ledges
    o_shelf1 = k.slab((-0.55, -0.75, 2.65), (3.40, 1.95, 0.85), 'ice_granite', bevel=.08, wobble=.022,
                      turn=Matrix.Rotation(0.14, 4, 'Y') @ Matrix.Rotation(-0.18, 4, 'Z'))
    o_shelf2 = k.slab((0.45, -0.45, 4.75), (2.75, 1.75, 0.78), 'ice_granite', bevel=.07, wobble=.020,
                      turn=Matrix.Rotation(-0.16, 4, 'Y') @ Matrix.Rotation(0.22, 4, 'Z'))
    # Left stepped shoulder peak
    o2 = k.crag((-2.25, -0.10, 0.0), (3.10, 2.65, 5.15), 'ice_granite_dark', sides=8, tiers=4, seed=29,
                lean=(-0.38, -0.32), tilt_top=0.32, wobble=.026)
    # Right buttress shelf + lower stepped ledge
    o3 = k.crag((2.15, -0.30, 0.0), (2.80, 2.35, 3.95), 'ice_granite', sides=8, tiers=4, seed=47,
                lean=(0.40, -0.25), tilt_top=0.28, wobble=.024)
    o4 = k.crag((-0.65, -1.25, 0.0), (3.00, 1.65, 1.85), 'ice_granite_dark', sides=7, tiers=3, seed=71,
                lean=(0.12, -0.20), tilt_top=0.24, wobble=.022)
    o5 = k.crag((0.95, -1.45, 0.0), (2.25, 1.40, 1.12), 'ice_snow', sides=7, tiers=2, seed=61, wobble=.018)
    for o in (o1, o_shelf1, o_shelf2, o2, o3, o4):
        o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons))


def _glacier_veins(k):
    k.begin('cliff_ice', mat_name='ice_crystal_mat', cull=False,
            solid_mat={'color': (0.18, 0.56, 0.80, 1.0), 'roughness': 0.10})
    # Razor-sharp cleaved glacier blades bursting diagonally through the dark slate strata
    _chiseled_blade(k, (1.02, -0.72, 0.0), 0.74, 0.60, 5.35, sides=6, seed=17, lean=(0.88, -0.60), yaw=0.45)
    _chiseled_blade(k, (1.52, -0.84, 0.0), 0.46, 0.38, 3.20, sides=5, seed=23, lean=(0.70, -0.44), yaw=1.20)
    _chiseled_blade(k, (-1.28, -0.62, 0.0), 0.60, 0.50, 3.85, sides=6, seed=31, lean=(-0.64, -0.46), yaw=2.10)
    _chiseled_blade(k, (-0.28, -1.20, 0.0), 0.48, 0.40, 2.45, sides=5, seed=53, lean=(0.24, -0.46), yaw=0.90)


def build(k):
    _rock_mass(k)
    _glacier_veins(k)

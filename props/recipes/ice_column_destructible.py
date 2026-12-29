"""AAA Destructible Faceted Glacial Ice Column with 4 Shatter Shards (Cột Băng Thánh Đường).

Upgraded for Stylized Anime Semi-PBR (WuWa Mt. Firmament x Granblue Relink):
  - Sharp cleaved multi-prism geological cluster (NOT a smoothed cone!):
    main stepped asymmetric hexagonal glacier monolith + 6 interlocking angled crystal spears
    + cleaved fracture notches + frosted slate/snow base collar.
  - Visual footprint radius ~0.92 m (matches COLUMNS r = 0.8..0.9 m), height ~4.85 m.
  - Separate parts:
      1) 'base_rock' (baked Stylized Semi-PBR frosted slate rock & snow collar)
      2) 'ice_column' (faceted glacier crystal cluster, material 'ice_crystal_mat')
      3) 'shard_0'..'shard_3' (4 chiseled detachable crystal shatter chunks)
"""
import math
import bmesh
import bpy
from mathutils import Matrix, Vector

NAME = 'ice_column_destructible'
TEXTURE = 1024
STYLIZED_PBR_MODE = True
SMOOTH_NORMALS = False
CAGE = .060
AO_STRENGTH = .26
AO_TINT = (.68, .78, .96)


def _crystal_prism(k, base_pos, radius_x, radius_y, height, sides=6, seed=1,
                   lean=(0.0, 0.0), yaw=0.0, tip_ratio=0.28, notch_z=None):
    """Build a crisp, cleaved geological crystal prism with stepped shoulder, sharp oblique tip, and flat facets."""
    bm = bmesh.new()
    angles = [2 * math.pi * i / sides + 0.14 * math.sin(seed * 2.7 + i * 1.9) for i in range(sides)]
    r_var = [0.84 + 0.26 * (0.5 + 0.5 * math.cos(seed * 3.1 + i * 2.3)) for i in range(sides)]

    # Cross-section tiers: wide rooted base -> slight waist -> stepped mid-crystal flare -> chiseled shoulder -> oblique apex
    tiers = [
        (0.00, 1.05, 0.00),
        (0.18, 0.94, 0.00),
        (0.46, 0.86, 0.04),
        (0.72, 0.74, 0.08),
        (1.0 - tip_ratio, 0.64, 0.14),
    ]
    rings = []
    for u, scale_r, tilt in tiers:
        ox = lean[0] * (u ** 1.15)
        oy = lean[1] * (u ** 1.15)
        ring = []
        for i, (a, rv) in enumerate(zip(angles, r_var)):
            # Optional stepped cleavage notch on one face for authentic broken-glacier silhouette
            notch = 0.78 if (notch_z is not None and abs(u - notch_z) < 0.16 and i in (0, 1)) else 1.0
            rx = radius_x * rv * scale_r * notch
            ry = radius_y * rv * scale_r * notch
            x = ox + rx * math.cos(a)
            y = oy + ry * math.sin(a)
            z = 0.0 if u == 0.0 else height * u * (1.0 + tilt * math.cos(a - seed * 0.7))
            ring.append(bm.verts.new((x, y, max(0.0, z))))
        rings.append(ring)

    # Sharp oblique chiseled apex (off-center crystal point, never a flat cap)
    apex = bm.verts.new((
        lean[0] + radius_x * 0.16 * math.cos(seed),
        lean[1] + radius_y * 0.16 * math.sin(seed),
        height * 1.02,
    ))

    for r0, r1 in zip(rings, rings[1:]):
        for i in range(sides):
            bm.faces.new((r0[i], r0[(i + 1) % sides], r1[(i + 1) % sides], r1[i]))
    top = rings[-1]
    for i in range(sides):
        bm.faces.new((top[i], top[(i + 1) % sides], apex))
    bm.faces.new(rings[0][::-1])

    # Crisp micro-bevel on crystal ridges so specular light catches every cleavage arris cleanly
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.35]
    if sharp:
        bmesh.ops.bevel(bm, geom=sharp, offset=min(radius_x, radius_y) * (0.045 if k.hi else 0.032),
                        segments=1, profile=0.5, affect='EDGES', clamp_overlap=True)

    rot = Matrix.Rotation(yaw, 4, 'Z')
    bmesh.ops.transform(bm, matrix=Matrix.Translation(base_pos) @ rot, verts=bm.verts)
    obj = k._finish(bm, 'ice_crystal', wobble=0.004 if k.hi else 0.0)
    # Keep flat-faceted normals on crystal planes for razor-sharp glacier light breaks
    obj.data.polygons.foreach_set('use_smooth', [False] * len(obj.data.polygons))
    return obj


def _base_and_snow(k):
    k.begin('base_rock')
    # Angular chiseled frosted granite pedestal & packed snow collar anchoring the crystals
    k.crag((0.0, 0.0, 0.0), (1.92, 1.84, 0.52), 'ice_granite_dark', sides=8, tiers=3, seed=41, wobble=.016)
    k.crag((0.58, -0.42, 0.0), (0.94, 0.82, 0.44), 'ice_granite', sides=6, tiers=2, seed=19, wobble=.014)
    k.crag((-0.56, 0.44, 0.0), (1.02, 0.88, 0.40), 'ice_snow', sides=7, tiers=2, seed=27, wobble=.018)
    k.crag((0.15, 0.62, 0.0), (0.86, 0.72, 0.32), 'ice_snow', sides=6, tiers=2, seed=33, wobble=.015)


def _crystal_shaft(k):
    k.begin('ice_column', mat_name='ice_crystal_mat', cull=False,
            solid_mat={'color': (0.20, 0.58, 0.82, 1.0), 'roughness': 0.10})
    # Main towering asymmetric cleaved glacier monolith (Z = 0.08 .. 4.82 m) with mid cleavage notch
    _crystal_prism(k, (0.0, 0.0, 0.08), 0.54, 0.48, 4.74, sides=6, seed=7,
                   lean=(0.16, -0.09), yaw=0.25, tip_ratio=0.26, notch_z=0.52)
    # Twin tall companion spire fused tightly to the main column (creates rich double-peak silhouette)
    _crystal_prism(k, (-0.30, 0.18, 0.06), 0.36, 0.31, 3.65, sides=6, seed=14,
                   lean=(-0.34, 0.22), yaw=1.15, tip_ratio=0.30, notch_z=0.44)
    # 5 angled flanking glacier spears fanning out around the collar (dramatic WuWa Mt. Firmament silhouette)
    flanks = [
        ((0.42, 0.22, 0.05), 0.30, 0.26, 2.55, 6, 21, (0.48, 0.26), 0.60, 0.34),
        ((0.28, -0.42, 0.05), 0.28, 0.24, 2.15, 5, 31, (0.32, -0.44), 2.10, 0.36),
        ((-0.44, -0.26, 0.05), 0.26, 0.23, 1.85, 5, 43, (-0.42, -0.28), 3.60, 0.38),
        ((0.02, 0.48, 0.05), 0.24, 0.20, 1.58, 5, 57, (0.04, 0.42), 1.70, 0.40),
        ((-0.14, -0.52, 0.04), 0.20, 0.18, 1.18, 5, 69, (-0.12, -0.36), 4.40, 0.42),
    ]
    for pos, rx, ry, h, sides, seed, lean, yaw, tr in flanks:
        _crystal_prism(k, pos, rx, ry, h, sides=sides, seed=seed, lean=lean, yaw=yaw, tip_ratio=tr)


def _shatter_shards(k):
    # 4 chiseled faceted crystal chunks centered around their own local pivots for physics breakup
    specs = [
        ('shard_0', (0.36, 0.22, 2.40), 0.26, 0.21, 1.18, 51, (0.12, 0.08)),
        ('shard_1', (-0.34, 0.24, 1.85), 0.24, 0.19, 1.02, 63, (-0.14, 0.06)),
        ('shard_2', (0.12, -0.38, 1.35), 0.22, 0.18, 0.92, 79, (0.06, -0.12)),
        ('shard_3', (-0.18, -0.26, 3.10), 0.20, 0.17, 1.08, 91, (-0.08, -0.08)),
    ]
    for name, piv, rx, ry, h, seed, lean in specs:
        k.begin(name, pivot=piv, mat_name='ice_crystal_mat', cull=False,
                solid_mat={'color': (0.24, 0.64, 0.88, 1.0), 'roughness': 0.10})
        _crystal_prism(k, (piv[0], piv[1], piv[2] - h * 0.4), rx, ry, h, sides=5, seed=seed, lean=lean, tip_ratio=0.38)


def build(k):
    _base_and_snow(k)
    _crystal_shaft(k)
    _shatter_shards(k)

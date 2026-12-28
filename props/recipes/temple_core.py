"""Ancient Root Temple Spirit Core (Lõi cổ thụ phát sáng phía bắc đền).

Exact dimensions: outer radius ~1.60 m (height ~3.20 m), floats & rotates in ArenaScenery.BuildTemple.
Max 1,000 tris, 2 materials:
  1) 'temple_core' baked ancient cradling spirit-root cage & antique gold rings (512 px)
  2) 'jade-glow' luminous faceted emerald-jade heart crystal at center
"""
import math
from mathutils import Matrix

NAME = 'temple_core'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .045
AO_DISTANCE = .55
AO_STRENGTH = .42


def _cradle_cage(k):
    k.begin('cage')
    # 4 gracefully curved ancient spirit-wood root ribs cradling the floating heart crystal (Z = 0 .. 3.20 m).
    for i in range(4):
        a0 = i * math.pi * 0.5
        pts, rads = [], []
        for s in range(9):
            t = s / 8.0
            a = a0 + t * 1.15
            r = 0.25 + 1.32 * math.sin(t * math.pi)
            z = 0.10 + t * 3.00
            pts.append((r * math.cos(a), r * math.sin(a), z))
            rads.append(0.11 + 0.05 * math.sin(t * math.pi))
        k.tube(pts, rads, 'ink_bark_elder', segs_hi=12, segs_lo=5, wobble=.012, subdiv_hi=2)

    # Two intersecting antique-gold celestial seal rings orbiting the core!
    for tilt_x, tilt_y, rad in ((28, 12, 1.56), (-26, 48, 1.44)):
        rot = Matrix.Rotation(math.radians(tilt_x), 4, 'X') @ Matrix.Rotation(math.radians(tilt_y), 4, 'Y')
        pts = []
        for s in range(17):
            a = 2 * math.pi * s / 16
            p = rot @ Matrix.Translation((rad * math.cos(a), rad * math.sin(a), 0.0)).to_translation()
            pts.append((p.x, p.y, 1.60 + p.z))
        k.tube(pts, 0.055, 'old_gold', segs_hi=10, segs_lo=5, cap_start=True, cap_end=True, subdiv_hi=1)


def _heart_crystal(k):
    k.begin('jade_glow', mat_name='jade-glow', cull=False,
            solid_mat={'color': (0.40, 0.96, 0.68, 1.0), 'emission': (0.22, 0.90, 0.54, 1.0), 'strength': 1.55, 'roughness': 0.5})
    # Faceted radiant octagonal spirit-jade bipyramid crystal at center (Z = 0.45 .. 2.75 m, r = 1.02 m).
    prof = [
        (0.0, 0.42), (0.68, 1.02), (1.02, 1.60), (0.68, 2.18), (0.0, 2.78),
    ]
    k.lathe(prof, 'jade', segs_hi=12, segs_lo=8, cap_bot=False, cap_top=False)


def build(k):
    _cradle_cage(k)
    _heart_crystal(k)

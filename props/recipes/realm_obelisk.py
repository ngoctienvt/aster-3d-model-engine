"""Secret Realm Floating Obsidian Monolith (Cột Bí cảnh).

Exact dimensions: ~1.4 x 1.4 x 7.5 m, floats & rotates in ArenaScenery.BuildSecretRealm.
Max 800 tris, 2 materials:
  1) 'realm_obelisk' baked dark indigo-obsidian carved monolith (512 px)
  2) 'realm-glow' luminous violet-azure orbiting rune halo ring & inlaid rune slits
"""
import math
from mathutils import Matrix

NAME = 'realm_obelisk'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .045
AO_DISTANCE = .65
AO_STRENGTH = .45


def _monolith(k):
    k.begin('obelisk')
    # Tapered mystical square-octagonal obsidian monolith (pointed crystal base at Z=0, shaft, pyramid apex at Z=7.5 m).
    prof = [
        (0.0, 0.0), (0.34, 0.45), (0.72, 1.25), (0.86, 1.45),
        (0.76, 1.58), (0.72, 4.40), (0.82, 4.55), (0.70, 4.70),
        (0.64, 6.25), (0.38, 6.95), (0.0, 7.50),
    ]
    k.lathe(prof, 'ink_obsidian', segs_hi=16, segs_lo=8, wobble=.012, cap_bot=False, cap_top=False,
            turn=Matrix.Rotation(math.pi / 8, 4, 'Z'))
    # Antique-bronze celestial band collars framing the monolith waist.
    for rz, rr in ((1.45, 0.88), (4.55, 0.84)):
        k.lathe([(rr * 0.90, rz - 0.12), (rr, rz - 0.06), (rr, rz + 0.06), (rr * 0.90, rz + 0.12)],
                'ink_bronze', segs_hi=16, segs_lo=8, closed=True, turn=Matrix.Rotation(math.pi / 8, 4, 'Z'))


def _celestial_runes(k):
    k.begin('realm_glow', mat_name='realm-glow', cull=False,
            solid_mat={'color': (0.60, 0.72, 1.0, 1.0), 'emission': (0.49, 0.42, 1.0, 1.0), 'strength': 1.45, 'roughness': 0.5})
    # Tilted glowing celestial rune halo ring orbiting the upper monolith (Z ~ 5.55 m, tilted 22 deg).
    tilt = Matrix.Rotation(math.radians(22), 4, 'X')
    ring_pts = []
    for i in range(19):
        a = 2 * math.pi * i / 18
        p = tilt @ Matrix.Translation((1.48 * math.cos(a), 1.48 * math.sin(a), 0.0)).to_translation()
        ring_pts.append((p.x, p.y, 5.55 + p.z))
    k.tube(ring_pts, 0.065, 'jade', segs_hi=10, segs_lo=5, cap_start=False, cap_end=False, subdiv_hi=1)
    # 4 glowing inlaid vertical talisman slits on the 4 cardinal faces of the monolith shaft!
    for i in range(4):
        a = i * math.pi * 0.5
        k.slab((0.72 * math.cos(a), 0.72 * math.sin(a), 3.05), (0.07, 0.16, 2.35), 'jade',
               bevel=.005, turn=Matrix.Rotation(a, 4, 'Z'))


def build(k):
    _monolith(k)
    _celestial_runes(k)

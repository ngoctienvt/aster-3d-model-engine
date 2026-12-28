"""Carved Thanh Moc village wooden lantern post with glowing silk-paper bulb.

Height: ~3.36 m, glowing lantern bulb centered at Z = 3.04 m (matches LanternField 3.05 m).
Max 800 tris, 2 materials:
  1) 'lantern_post' baked opaque stone plinth, curved cedar post, crane arm & tiled cap
  2) 'lantern-glow' separate emissive silk-paper globe driven by LanternField day/night clock
"""
import math

NAME = 'lantern_post'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .030
AO_DISTANCE = .40
AO_STRENGTH = .44


def _post_and_cap(k):
    k.begin('post')
    # Mossy carved hexagonal stone base plinth at Z=0.
    plinth = [
        (0.0, 0.0), (0.27, 0.0), (0.25, 0.14), (0.20, 0.24),
        (0.15, 0.34), (0.11, 0.38), (0.0, 0.38),
    ]
    k.lathe(plinth, 'ink_stone', segs_hi=24, segs_lo=6, cap_bot=False, cap_top=False, wobble=.005)

    # Slender gracefully curved timber post rising to Z = 3.30 m with crane-arm hook toward -Y.
    post_pts = [
        (0.0, 0.00, 0.30),
        (0.0, 0.03, 1.40),
        (0.0, 0.05, 2.55),
        (0.0, 0.00, 3.24),
        (0.0, -0.22, 3.34),
        (0.0, -0.34, 3.30),
    ]
    post_r = [0.105, 0.088, 0.076, 0.068, 0.052, 0.036]
    k.tube(post_pts, post_r, 'ink_wood', segs_hi=18, segs_lo=6, wobble=.004)

    # Decorative curved wooden scroll knee-brace supporting the crane arm.
    k.tube([(0.0, 0.02, 2.74), (0.0, -0.10, 3.06), (0.0, -0.24, 3.28)],
           [0.036, 0.032, 0.028], 'ink_wood_light', segs_hi=12, segs_lo=5)
    # Antique gold hook cap at arm tip.
    k.rod((0.0, -0.35, 3.30), (0, -1, -0.2), 0.042, 0.045, 'old_gold', bevel=.004)

    # Hexagonal curved ceramic-tile lantern canopy cap above the globe (Z = 3.22 .. 3.38 m).
    ly = -0.22
    cap_prof = [
        (0.0, 3.39), (0.06, 3.36), (0.20, 3.29), (0.31, 3.23),
        (0.28, 3.21), (0.14, 3.24), (0.0, 3.24),
    ]
    k.lathe(cap_prof, 'ink_tile', segs_hi=24, segs_lo=6, center=(0.0, ly, 0.0), cap_bot=False, cap_top=False)
    # Top antique-gold lotus bud & bottom wooden lantern collar + hanging tassel.
    k.lathe([(0.0, 3.38), (0.036, 3.41), (0.022, 3.45), (0.0, 3.48)],
            'old_gold', segs_hi=12, segs_lo=5, center=(0.0, ly, 0.0), cap_bot=False, cap_top=False)
    k.lathe([(0.0, 2.82), (0.14, 2.82), (0.15, 2.86), (0.0, 2.86)],
            'ink_wood_dark', segs_hi=16, segs_lo=6, center=(0.0, ly, 0.0), cap_bot=False, cap_top=False)
    # Small crimson-silk tassel pendant below the lantern.
    k.lathe([(0.0, 2.62), (0.040, 2.66), (0.026, 2.78), (0.0, 2.82)],
            'ink_cloth_cinnabar', segs_hi=12, segs_lo=5, center=(0.0, ly, 0.0), cap_bot=False, cap_top=False)
    # 4 slender dark-wood lantern cage ribs framing the glowing silk paper globe!
    for i in range(4):
        a = math.pi * 0.25 + i * math.pi * 0.5
        ca, sa = math.cos(a), math.sin(a)
        k.tube([(ca * 0.145, ly + sa * 0.145, 2.85),
                (ca * 0.222, ly + sa * 0.222, 3.04),
                (ca * 0.145, ly + sa * 0.145, 3.23)],
               0.014, 'ink_wood_dark', segs_hi=8, segs_lo=4)


def _lantern_globe(k):
    # Separate emissive part named 'lantern-glow' centered at Z = 3.04 m (matches LanternField.cs!).
    k.begin('globe', mat_name='lantern-glow', cull=False,
            solid_mat={'color': (1.0, 0.82, 0.44, 1.0), 'emission': (1.0, 0.58, 0.18, 1.0), 'strength': 1.2, 'roughness': 0.9})
    globe_prof = [
        (0.0, 2.84), (0.145, 2.86), (0.205, 2.97), (0.215, 3.05),
        (0.200, 3.14), (0.140, 3.22), (0.0, 3.24),
    ]
    k.lathe(globe_prof, 'ink_paper_warm', segs_hi=18, segs_lo=8, center=(0.0, -0.22, 0.0),
            cap_bot=False, cap_top=False)


def build(k):
    _post_and_cap(k)
    _lantern_globe(k)

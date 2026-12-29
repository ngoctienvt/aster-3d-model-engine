"""Small Arena Fire Brazier (Lò Lửa Nhỏ trong sân Boss 1).

Sleek forged-iron tripod & antique-brass rimmed fire bowl (height ~1.55 m, width ~0.95 m).
"""
import math

NAME = 'brazier_small'
TEXTURE = 512
STYLIZED_PBR_MODE = True
SMOOTH_NORMALS = True
CAGE = .035
AO_STRENGTH = .24
AO_TINT = (.70, .78, .92)


def build(k):
    k.begin('brazier_metal')
    # Compact frosted slate plinth + central forged iron pedestal + flared fire bowl + brass rim
    k.lathe([(0.0, 0.0), (0.48, 0.0), (0.44, 0.16), (0.36, 0.28), (0.0, 0.28)], 'ice_granite_dark', segs_hi=16, segs_lo=14, cap_bot=False, cap_top=False)
    k.lathe([(0.0, 0.26), (0.18, 0.28), (0.12, 0.56), (0.14, 0.84), (0.10, 0.98), (0.24, 1.08),
             (0.42, 1.24), (0.46, 1.40), (0.40, 1.42), (0.30, 1.24), (0.0, 1.18)],
            'ice_iron_frost', segs_hi=24, segs_lo=16, cap_bot=False, cap_top=False)
    k.lathe([(0.44, 1.38), (0.49, 1.41), (0.49, 1.47), (0.43, 1.49)], 'ice_brass', segs_hi=24, segs_lo=16, closed=True)
    k.lathe([(0.14, 0.80), (0.18, 0.83), (0.18, 0.88), (0.14, 0.90)], 'ice_brass', segs_hi=16, segs_lo=14, closed=True)
    for i in range(3):
        a = i * 2 * math.pi / 3
        c, s = math.cos(a), math.sin(a)
        k.tube([(0.34 * c, 0.34 * s, 0.26), (0.36 * c, 0.36 * s, 0.62), (0.24 * c, 0.24 * s, 0.92), (0.36 * c, 0.36 * s, 1.18)],
               [0.042, 0.036, 0.034, 0.038], 'ice_iron_frost', segs_hi=10, segs_lo=6, subdiv_hi=2)

    k.begin('brazier_embers', mat_name='ice_ember_mat', cull=False,
            solid_mat={'color': (1.0, 0.48, 0.14, 1.0), 'emission': (1.0, 0.45, 0.10, 1.0), 'strength': 1.8, 'roughness': 0.5})
    k.lathe([(0.0, 1.20), (0.36, 1.24), (0.34, 1.36), (0.18, 1.42), (0.0, 1.44)], 'ice_brass', segs_hi=16, segs_lo=10, cap_bot=False, cap_top=False)

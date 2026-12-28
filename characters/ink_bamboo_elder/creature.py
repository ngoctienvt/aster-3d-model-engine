"""Ancient Bamboo Elder (Truc Lao, id 105). Polished v2: multi-lock wavy beard & hair bundles, split scholar robes."""
import numpy as np
from meshkit import Builder, shape, sample_sheet

NAME = 'ink_bamboo_elder'
BUILD_MODE = 'mesh'
TRIANGLES = 10800
TEX_SIZE = 1024

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    ink='21242b', ink_mid='444852', grey='c2c5ca',
    hair='eeeeea', hair_shade='c2c6cc',
    mask='dad2c0', root_face='5a4b38', root_dark='362c20',
    gourd='9a8252', gourd_dark='63512f',
    cane='6a5d42', cane_dark='3f3624',
    gold='c8a85c', jade_glow='7ef2be',
).items()}

BONES = [
    ('root', None, (0, 0, 0), (0, -.15, 0)),
    ('hips', 'root', (0, .06, .84), (0, .04, .98)),
    ('spine', 'hips', (0, .04, .98), (0, -.04, 1.18)),
    ('chest', 'spine', (0, -.04, 1.18), (0, -.14, 1.38)),
    ('neck', 'chest', (0, -.14, 1.38), (0, -.20, 1.46)),
    ('head', 'neck', (0, -.20, 1.46), (0, -.24, 1.66)),
    ('hair_c', 'head', (0, -.06, 1.56), (0, .28, .60)),
    ('arm.L', 'chest', (.18, -.12, 1.34), (.20, -.24, 1.10)),
    ('fore.L', 'arm.L', (.20, -.24, 1.10), (.06, -.36, 1.00)),
    ('hand.L', 'fore.L', (.06, -.36, 1.00), (0, -.40, .96)),
    ('thigh.L', 'hips', (.10, .04, .82), (.11, .02, .44)),
    ('shin.L', 'thigh.L', (.11, .02, .44), (.11, .02, .08)),
    ('foot.L', 'shin.L', (.11, .02, .08), (.11, -.10, .03)),
    ('robe_f', 'hips', (0, -.10, .84), (0, -.14, .18)),
    ('robe_b', 'hips', (0, .18, .84), (0, .26, .18)),
]


def _paint_half_root_face(U, V, C):
    split = 0.48 + 0.04 * np.sin(V * 18.0)
    is_root = U < split
    grain = 0.5 + 0.5 * np.sin(U * 40.0 + V * 10.0)
    wood_col = C['mask'] * (0.92 + 0.08 * grain[..., None])
    root_col = C['root_dark'] * (1 - grain[..., None]) + C['root_face'] * grain[..., None]
    img = np.where(is_root[..., None], root_col, wood_col)
    ex = (U - .67)
    ey = (V - .54) - .30 * ex
    e_ink = np.clip((1.0 - np.hypot(ex / .12, ey / .055)) * 16, 0, 1)[..., None]
    e_jd = np.clip((1.0 - np.hypot(ex / .085, ey / .034)) * 16, 0, 1)[..., None]
    img = img * (1 - e_ink) + C['ink'] * e_ink
    img = img * (1 - e_jd) + C['jade_glow'] * e_jd
    rx = (U - .32)
    ry = (V - .54) + .25 * rx
    r_h = np.clip((1.0 - np.hypot(rx / .10, ry / .06)) * 14, 0, 1)[..., None]
    return img * (1 - r_h) + C['ink'] * r_h


def _emit_half_root_face(U, V, C):
    ex = (U - .67)
    ey = (V - .54) - .30 * ex
    e_jd = np.clip((1.0 - np.hypot(ex / .088, ey / .036)) * 16, 0, 1)[..., None]
    return C['jade_glow'] * e_jd * 1.15


def _paint_elder_robe(U, V, C):
    bam = sample_sheet('bamboo', U, V, 1.0, 1.0)[..., 0:1]
    wash = np.clip((0.34 - V) / 0.24, 0, 1)[..., None]
    col = C['ink'] * (1 - 0.62 * wash) + C['grey'] * (0.62 * wash)
    return col * (1 - 0.35 * bam * wash) + C['ink'] * (0.35 * bam * wash)


def _hair(U, V, C):
    """White hair with grey combed lines, darker where locks turn away."""
    line = np.clip((np.sin(U * 31 + 5 * np.sin(5 * V)) - .45) / .4, 0, 1)[..., None]
    side = np.clip(np.abs(U - .5) * 2 - .55, 0, .45)[..., None] / .45
    grey = C['hair'] * .74
    return C['hair'] * (1 - .45 * line) * (1 - .4 * side) + grey * (1 - (1 - .45 * line) * (1 - .4 * side))


def build(out_dir):
    b = Builder(COLORS, tex_size=TEX_SIZE)

    # 1. Hunched upper scholar torso + MULTI-PANEL SPLIT SCHOLAR ROBE (real folds, no foot clipping!)
    b.lathe([(.84, .21), (1.16, .20), (1.36, .18), (1.42, .06)], (0, -.04),
            ['hips', 'spine', 'chest'], _paint_elder_robe, nu=22, x_scale=1.18, y_scale=1.08, rough=0.88, tile=(160, 160))
    for a0, a1, bn in [(-38, 38, ['hips', 'robe_f']), (135, 225, ['hips', 'robe_b']),
                       (34, 142, ['hips', 'thigh.L', 'robe_b']), (-142, -34, ['hips', 'thigh.R', 'robe_b'])]:
        b.cloth_panel(.88, .08, .21, .34, a0, a1, (0, -.04), bn, _paint_elder_robe,
                      nu=12, nv=10, thick=.018, x_scale=1.18, y_scale=1.08, fold_amp=.020, fold_freq=4.0, tile=(160, 192))

    # 2. Hunched head, sculpted 3D half-root/half-wood face, knotted white hair bun + bamboo hairpin + gnarled root antlers!
    b.sculpted_head((0, -.22, 1.53), (.115, .125, .125), 'head', _paint_half_root_face, emit=_emit_half_root_face, rough=0.66, tile=(192, 192))
    b.ellipsoid((0, -.20, 1.69), (.065, .065, .055), 'head', 'hair', nu=12, nv=8, rough=0.84, tile=(48, 48))
    b.tube([(-.13, -.20, 1.69, .010), (.13, -.20, 1.69, .010)], 'head', 'cane', around=6, steps=2, rough=0.58, tile=(32, 32))
    # Gnarled twisted ancient roots bursting from right half of face (-X)
    b.tube([(-.07, -.30, 1.58, .022), (-.14, -.31, 1.66, .016), (-.12, -.30, 1.74, .006)], 'head', 'root_face', around=7, steps=3, rough=0.78, tile=(48, 64))
    b.tube([(-.08, -.28, 1.53, .018), (-.16, -.29, 1.56, .012), (-.21, -.28, 1.62, .005)], 'head', 'root_face', around=6, steps=3, rough=0.78, tile=(48, 64))
    b.tube([(-.06, -.31, 1.48, .015), (-.14, -.33, 1.46, .010)], 'head', 'root_dark', around=6, steps=3, rough=0.80, tile=(32, 48))

    # 3. SCULPTED MULTI-LOCK WAVY FLOOR-SWEEPING BEARD (5 locks!) & BACK HAIR (7 locks!) — NO flat slabs!
    def lock(points, wide, thick, face, bones):
        b.ribbon(points, wide, thick, face, bones, _hair, steps=6, nu=8, rough=.84, tile=(64, 192))
    for k, x in enumerate((-.095, -.062, -.030, 0, .032, .064, .096)):          # Beard: wide locks that overlap, sway and pool on the ground.
        sway, near = .030 * np.sin(1.9 * k), .020 * (k % 2)
        lock([(x * .55, -.335, 1.46), (x * 1.0 + sway, -.405 - near, 1.16), (x * 1.25 - sway, -.420 - near, .78), (x * 1.5 + sway, -.420 - near, .38), (x * 2.3 - sway, -.52 - near, .035)],
             [.034, .050, .054, .048, .006], .034, (0, -1, 0), ['head', 'chest', 'spine', 'robe_f'])
    b.mirror_add(lock, [(.012, -.355, 1.475), (.060, -.385, 1.44), (.085, -.395, 1.36), (.080, -.40, 1.24)], [.018, .026, .020, .003], .020, (0, -1, 0), ['head'])
    for k, x in enumerate((-.20, -.135, -.068, 0, .068, .135, .20)):            # Back hair starts on the crown and wraps the skull.
        sway, near = .045 * np.sin(2.3 * k + 1), .030 * (k % 2)
        lock([(x * .30, -.20, 1.685), (x * .75, -.06, 1.62), (x * 1.05 + sway, .15 + near, 1.40), (x * 1.20 - sway, .30 + near, 1.02), (x * 1.0 + sway, .36 + near, .62), (x * .6 - sway, .43, .24)],
             [.040, .062, .074, .074, .058, .006], .044, (0, .8, .6), ['head', 'chest', 'spine', 'hips'])
    b.mirror_add(lock, [(.03, -.27, 1.67), (.105, -.24, 1.60), (.135, -.20, 1.46), (.130, -.22, 1.26), (.16, -.27, 1.06)], [.024, .040, .040, .030, .004], .026, (1, -.3, 0), ['head', 'chest'])

    # 4. Wide draping scholar sleeves + sculpted gnarled wood hands
    def arms():
        b.tube([(.14, -.12, 1.35, .095), (.20, -.24, 1.10, .135), (.115, -.37, 1.03, .115)],
               ['chest', 'arm.L', 'fore.L'], _paint_elder_robe, around=12, steps=5, rough=0.88, tile=(96, 128))
        b.ribbon([(.20, -.24, 1.06), (.22, -.26, .70), (.24, -.24, .40)], [.11, .14, .06], .032, (1, 0, 0),
                 ['arm.L', 'fore.L'], _paint_elder_robe, steps=4, nu=6, rough=0.88, tile=(64, 96))
        b.tube([(.13, -.33, 1.05, .034), (.07, -.42, 1.055, .030)], ['fore.L', 'hand.L'], 'root_face', around=8, steps=3, nodes=1, rough=.74, tile=(32, 32))
        b.mudra_hand((.075, -.415, 1.055), (-.85, -.35, -.10), (0, -.3, 1), .125, 'hand.L', 'root_face', gesture='open', rough=0.72, tile=(48, 48))
    b.mirror_add(arms)

    # 5. Gnarled bamboo cane + double-bulb gourd with knotted sash & gold tassel!
    b.tube([(-.04, -.44, .01, .028), (-.04, -.44, .52, .028), (-.04, -.44, .98, .034), (-.05, -.42, 1.04, .042)],
           'hand.R', 'cane', around=10, steps=6, nodes=6, node_bulge=0.20, rough=0.66, tile=(64, 160))
    b.ellipsoid((.27, -.02, .72), (.095, .095, .105), 'hips', 'gourd', nu=14, nv=10, rough=0.56, tile=(64, 64))
    b.ellipsoid((.26, -.02, .88), (.068, .068, .072), 'hips', 'gourd', nu=12, nv=8, rough=0.56, tile=(48, 48))
    b.torus_arc((.265, -.02, .81), .058, .016, 0, 360, 'xy', 'hips', 'gold', nu=14, nv=6, rough=0.42, metal=0.45, tile=(48, 24))
    b.ribbon([(.32, -.02, .80), (.35, -.02, .64), (.36, -.02, .52)], [.016, .020, .006], .008, (1, 0, 0), 'hips', 'gold', steps=3, nu=6, rough=0.50, tile=(32, 48))

    b.mirror_add(b.tube, [(.10, .02, .12, .040), (.10, -.10, .032, .026)], 'foot.L', 'ink', around=8, steps=3, rough=0.88, tile=(32, 32))

    b.bake_and_save(NAME, out_dir, BONES, motion_module='motion_humanoid', motion_style='elder',
                    clips=('Idle', 'Walk', 'Attack', 'Spell', 'Death'))

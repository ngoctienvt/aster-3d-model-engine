"""Bamboo Sword Spirit (Truc Kiem Khach, id 104). Polished v2: 3D beveled bamboo greatsword, split tattered ink cloak."""
import numpy as np
from meshkit import Builder, shape, sample_sheet

NAME = 'ink_bamboo_sword'
BUILD_MODE = 'mesh'
TRIANGLES = 9800
TEX_SIZE = 1024

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    ink='1f2229', ink_mid='3c404a', white='eeeee6',
    mask='f3f1e9', mask_line='17191e',
    bamboo='486342', bamboo_dark='293b26',
    leaf='6e8e56', leaf_dark='3a522e',
    blade='4a664b', blade_edge='b4d0ae', gold='c8a85c',
    jade_glow='7ef2be',
).items()}

BONES = [
    ('root', None, (0, 0, 0), (0, -.15, 0)),
    ('hips', 'root', (0, 0, .96), (0, 0, 1.12)),
    ('spine', 'hips', (0, 0, 1.12), (0, 0, 1.32)),
    ('chest', 'spine', (0, 0, 1.32), (0, 0, 1.54)),
    ('neck', 'chest', (0, 0, 1.54), (0, 0, 1.64)),
    ('head', 'neck', (0, 0, 1.64), (0, 0, 1.86)),
    ('hair.L', 'head', (.08, .03, 1.76), (.22, .08, 1.56)),
    ('hair_c', 'head', (0, .08, 1.74), (0, .14, 1.54)),
    ('arm.L', 'chest', (.18, 0, 1.52), (.25, 0, 1.24)),
    ('fore.L', 'arm.L', (.25, 0, 1.24), (.28, -.02, .96)),
    ('hand.L', 'fore.L', (.28, -.02, .96), (.28, -.04, .82)),
    ('thigh.L', 'hips', (.10, 0, .94), (.11, 0, .50)),
    ('shin.L', 'thigh.L', (.11, 0, .50), (.11, .01, .10)),
    ('foot.L', 'shin.L', (.11, .01, .10), (.11, -.12, .03)),
    ('robe_f', 'hips', (0, -.12, .96), (0, -.16, .35)),
    ('robe_b', 'hips', (0, .12, .96), (0, .16, .35)),
]


def _paint_cracked_mask(U, V, C):
    img = np.broadcast_to(C['mask'], (*U.shape, 3)).copy()
    for sgn in (-1.0, 1.0):
        ex = (U - (.5 + sgn * .19)) * sgn
        ey = (V - .48) - .34 * ex
        m_ink = np.clip((1.0 - np.hypot(ex / .14, ey / .062)) * 18, 0, 1)[..., None]
        m_jd = np.clip((1.0 - np.hypot(ex / .105, ey / .036)) * 18, 0, 1)[..., None]
        img = img * (1 - m_ink) + C['mask_line'] * m_ink
        img = img * (1 - m_jd) + C['jade_glow'] * m_jd
    crack = np.exp(-(((U - (.64 + .18 * (V - .32) + .02 * np.sin(V * 35.0))) / .012) ** 2)) * (V < .46)
    img = img * (1 - crack[..., None]) + C['mask_line'] * crack[..., None]
    vbar = (np.abs(U - .5) < .018) & (V > .64) & (V < .86)
    hbar = (np.abs(V - .76) < .016) & (np.abs(U - .5) < .085)
    return np.where((vbar | hbar)[..., None], C['jade_glow'], img)


def _emit_cracked_mask(U, V, C):
    img = np.zeros((*U.shape, 3), np.float32)
    for sgn in (-1.0, 1.0):
        ex = (U - (.5 + sgn * .19)) * sgn
        ey = (V - .48) - .34 * ex
        m_jd = np.clip((1.0 - np.hypot(ex / .108, ey / .038)) * 18, 0, 1)[..., None]
        img = np.maximum(img, C['jade_glow'] * m_jd * 1.1)
    vbar = (np.abs(U - .5) < .018) & (V > .64) & (V < .86)
    hbar = (np.abs(V - .76) < .016) & (np.abs(U - .5) < .085)
    return np.maximum(img, C['jade_glow'] * np.where(vbar | hbar, 1.0, 0.0)[..., None] * 0.9)


def _paint_bamboo_glow(U, V, C):
    node = np.exp(-((((V * 3.0) % 1.0) - 0.5) / 0.08) ** 2)[..., None]
    base = C['bamboo'] * (1 - 0.42 * node) + C['bamboo_dark'] * (0.42 * node)
    merid = np.exp(-(((U - 0.50) / 0.045) ** 2))[..., None]
    return base * (1 - merid) + C['jade_glow'] * merid


def _emit_bamboo_glow(U, V, C):
    merid = np.exp(-(((U - 0.50) / 0.040) ** 2))[..., None]
    return C['jade_glow'] * merid * 0.95


def _paint_white_bamboo(U, V, C):
    bam = sample_sheet('bamboo', U, V, 1.0, 1.0)[..., 0:1]
    return C['white'] * (1 - 0.48 * bam) + C['bamboo_dark'] * (0.48 * bam)


def _paint_dark_cloak(U, V, C):
    bam = sample_sheet('bamboo', U, V, 1.0, 1.0)[..., 0:1]
    mist = np.clip((0.30 - V) / 0.28, 0, 1)[..., None]
    base = C['ink'] * (1 - 0.30 * mist) + C['bamboo'] * (0.30 * mist)
    return base * (1 - 0.35 * bam) + C['leaf'] * (0.35 * bam)


def _paint_blade(U, V, C):
    edge = np.clip((np.abs(U - 0.5) - 0.32) / 0.14, 0, 1)[..., None]
    fuller = np.exp(-(((U - 0.5) / 0.04) ** 2))[..., None]
    node = np.exp(-((((V * 6.0) % 1.0) - 0.5) / 0.04) ** 2)[..., None]
    base = C['blade'] * (1 - 0.35 * node) + C['bamboo_dark'] * (0.35 * node)
    base = base * (1 - 0.30 * fuller) + C['bamboo_dark'] * (0.30 * fuller)
    return base * (1 - edge) + C['blade_edge'] * edge


def build(out_dir):
    b = Builder(COLORS, tex_size=TEX_SIZE)

    # 1. Bamboo neck, spiky dark hair + twin sage-green bamboo leaf tufts + cracked opera mask
    b.tube([(0, 0, 1.50, .044), (0, 0, 1.66, .042)], ['chest', 'neck', 'head'], 'bamboo', around=10, steps=3, nodes=2, rough=0.50, tile=(48, 48))
    b.ellipsoid((0, .01, 1.74), (.092, .105, .112), 'head', 'ink', nu=14, nv=10, rough=0.84, tile=(48, 48))
    # Ragged ink hair falls outward from the crown and frames the mask.
    for deg, reach, drop in ((-150, .17, .16), (-115, .18, .15), (-80, .17, .17), (-48, .15, .15), (-22, .13, .07), (12, .13, .06), (40, .14, .12), (72, .17, .17), (108, .18, .15), (145, .17, .17), (180, .17, .20)):
        a = np.radians(deg)
        way = np.array([np.sin(a), -np.cos(a), 0])
        top = np.array([0, .01, 1.845])
        b.ribbon([top, top + way * reach * .55 + (0, 0, .015), top + way * reach * .92 - (0, 0, drop * .5), top + way * reach * 1.06 - (0, 0, drop)],
                 [.030, .052, .040, .004], .022, tuple(way + (0, 0, .4)), 'head', 'ink', steps=4, nu=6, rough=.84, tile=(32, 48))
    b.mask_shell((0, -.055, 1.73), width=.17, height=.24, depth=.072, thickness=.022,
                 bones='head', paint=_paint_cracked_mask, emit=_emit_cracked_mask, nu=20, nv=20, rough=0.40, tile=(160, 160))
    b.mirror_add(b.ribbon, [(.07, .02, 1.78), (.18, .05, 1.72), (.28, .07, 1.60)], [.030, .042, .005], .014, (0, 1, 0),
                 ['head', 'hair.L'], 'leaf', steps=4, nu=6, rough=0.72, tile=(48, 80))
    b.mirror_add(b.ribbon, [(.07, .04, 1.75), (.16, .08, 1.65), (.23, .11, 1.52)], [.028, .036, .005], .014, (0, 1, 0),
                 ['head', 'hair.L'], 'leaf_dark', steps=4, nu=6, rough=0.72, tile=(48, 80))

    # 2. Asymmetric martial tunic + sash + SPLIT TATTERED CLOAK PANELS (white bamboo front left, long torn dark cloak right!)
    b.lathe([(1.02, .110), (1.26, .148), (1.46, .166), (1.53, .134), (1.555, .048)], (0, 0),
            ['hips', 'spine', 'chest'], _paint_white_bamboo, nu=24, x_scale=1.14, y_scale=0.82, rough=0.86, tile=(160, 160))
    b.lathe([(.95, .125), (1.02, .128), (1.08, .124)], (0, 0), ['hips', 'spine'], 'bamboo_dark', nu=22, x_scale=1.16, y_scale=0.86, rough=0.80, tile=(64, 48))
    # Pale bamboo-painted left-front skirt panel (+X)
    b.cloth_panel(1.00, .34, .126, .235, -18, 96, (0, 0), ['hips', 'robe_f', 'thigh.L'], _paint_white_bamboo,
                  nu=12, nv=10, thick=.018, x_scale=1.14, y_scale=0.90, fold_amp=.016, fold_freq=3.0,
                  hem_drop=lambda U: 0.08 * np.abs(np.sin(U * 3.0 * np.pi)), tile=(160, 192))
    # Long dark tattered swordsman cloak sweeping over right & back (-X / +Y)
    b.cloth_panel(1.00, .20, .126, .285, -185, -12, (0, 0), ['hips', 'robe_b', 'thigh.R'], _paint_dark_cloak,
                  nu=14, nv=12, thick=.018, x_scale=1.14, y_scale=0.92, fold_amp=.022, fold_freq=5.0,
                  hem_drop=lambda U: 0.14 * np.abs(np.sin(U * 4.0 * np.pi)), tile=(192, 192))
    b.cloth_panel(1.00, .26, .126, .260, 92, 182, (0, 0), ['hips', 'robe_b'], _paint_dark_cloak,
                  nu=10, nv=10, thick=.018, x_scale=1.14, y_scale=0.92, fold_amp=.018, fold_freq=3.0, tile=(160, 192))

    # 3. ASYMMETRIC ARMS: Exposed bare bamboo left arm (+X) with glowing jade meridian; dark draped sword arm (-X)
    b.tube([(.17, 0, 1.50, .052), (.24, 0, 1.24, .046), (.28, -.02, .96, .044)],
           ['arm.L', 'fore.L'], _paint_bamboo_glow, emit=_emit_bamboo_glow, around=12, steps=6, nodes=3, rough=0.46, tile=(96, 128))
    b.mudra_hand((.28, -.02, 1.005), (0, -.2, -1), (0, -1, 0), .17, 'hand.L', 'bamboo_dark', gesture='open', rough=0.48, tile=(48, 48))
    b.tube([(.262, -.01, 1.10, .058), (.272, -.015, 1.03, .062), (.280, -.02, .95, .058)], 'fore.L', 'bamboo', around=12, steps=3, nodes=2, rough=.46, tile=(48, 48))
    b.ellipsoid((-.335, -.06, .90), (.062, .058, .070), 'hand.R', 'bamboo_dark', nu=12, nv=8, rough=.5, tile=(32, 32))
    # Right draped shoulder mantle & sword arm (-X)
    b.tube([(-.14, 0, 1.50, .092), (-.22, 0, 1.34, .090), (-.25, 0, 1.22, .078)], ['chest', 'arm.R'], 'ink', around=12, steps=4, rough=0.86, tile=(64, 64))
    b.tube([(-.25, 0, 1.24, .050), (-.28, -.02, .96, .046), (-.28, -.04, .82, .036)], ['fore.R', 'hand.R'], 'bamboo', around=10, steps=4, nodes=2, rough=0.46, tile=(64, 96))

    # 4. Dark trousers & bamboo shin guards
    def legs():
        b.tube([(.10, 0, .94, .078), (.11, 0, .50, .068)], ['hips', 'thigh.L'], 'ink', around=10, steps=3, rough=0.88, tile=(48, 64))
        b.tube([(.11, 0, .50, .054), (.11, .01, .10, .042)], 'shin.L', 'bamboo_dark', around=10, steps=4, nodes=2, rough=0.56, tile=(48, 64))
        b.tube([(.11, .02, .10, .040), (.11, -.14, .028, .024)], 'foot.L', 'ink', around=8, steps=3, rough=0.86, tile=(32, 32))
    b.mirror_add(legs)

    # 5. SCULPTED 3D DOUBLE-EDGED BEVELED BAMBOO GREATSWORD (2.15m long, carved crossguard, pommel, bamboo spine!)
    b.tube([(-.34, -.06, .76, .022), (-.34, -.06, 1.18, .024)], 'hand.R', 'bamboo_dark', around=10, steps=4, nodes=3, rough=0.50, tile=(48, 64))
    b.ellipsoid((-.34, -.06, .74), (.036, .036, .036), 'hand.R', 'gold', nu=10, nv=8, rough=0.35, metal=0.55, tile=(32, 32))
    b.beveled_stone((-.34, -.06, 1.18), (.20, .055, .055), (0, 0, 0), 'hand.R', 'bamboo_dark', bevel=0.25, rock_rough=0.02, rough=0.42, metal=0.35, tile=(64, 32))
    # Thick double-edged sculpted bamboo blade (central spine tube + beveled cutting blade!)
    b.tube([(-.34, -.06, 1.20, .022), (-.34, -.12, 1.85, .020), (-.34, -.18, 2.52, .014), (-.34, -.21, 2.76, .005)],
           'hand.R', 'bamboo_dark', around=8, steps=6, nodes=6, node_bulge=0.22, rough=0.40, tile=(48, 128))
    b.ribbon([(-.34, -.06, 1.20), (-.34, -.10, 1.65), (-.34, -.14, 2.15), (-.34, -.18, 2.58), (-.34, -.21, 2.80)],
             [.076, .080, .074, .054, .006], .014, (0, -1, 0), 'hand.R', _paint_blade, steps=6, nu=8, rough=0.34, metal=0.25, tile=(96, 224))

    b.bake_and_save(NAME, out_dir, BONES, motion_module='motion_humanoid', motion_style='sword',
                    clips=('Idle', 'Walk', 'Attack', 'Spell', 'Death'))

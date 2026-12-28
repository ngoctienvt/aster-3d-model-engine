"""Bamboo Spirit Mage (Truc Phap Su, id 103). Polished v2: split ink-wash Daoist robes, woven bamboo hat, upright bell staff."""
import numpy as np
from meshkit import Builder, shape, sample_sheet

NAME = 'ink_bamboo_mage'
BUILD_MODE = 'mesh'
TRIANGLES = 10000
TEX_SIZE = 1024

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    ink='20232a', ink_mid='3e424d', white='eeeeea',
    hat='393d38', hat_rim='222521',
    mask='f2f0e8', mask_line='17191f',
    bamboo='59754d', bamboo_dark='35482e',
    staff='8c8162', staff_dark='544d38',
    gold='cca85c', paper='ede8d8', jade_glow='7ef2be',
).items()}

BONES = [
    ('root', None, (0, 0, 0), (0, -.15, 0)),
    ('hips', 'root', (0, 0, .96), (0, 0, 1.12)),
    ('spine', 'hips', (0, 0, 1.12), (0, 0, 1.32)),
    ('chest', 'spine', (0, 0, 1.32), (0, 0, 1.56)),
    ('neck', 'chest', (0, 0, 1.56), (0, 0, 1.66)),
    ('head', 'neck', (0, 0, 1.66), (0, 0, 1.88)),
    ('hair_c', 'head', (0, .06, 1.72), (0, .14, 1.24)),
    ('arm.L', 'chest', (.18, 0, 1.54), (.28, -.02, 1.24)),
    ('fore.L', 'arm.L', (.28, -.02, 1.24), (.32, -.06, .96)),
    ('hand.L', 'fore.L', (.32, -.06, .96), (.32, -.08, .84)),
    ('thigh.L', 'hips', (.09, 0, .94), (.10, 0, .50)),
    ('shin.L', 'thigh.L', (.10, 0, .50), (.10, .01, .10)),
    ('foot.L', 'shin.L', (.10, .01, .10), (.10, -.12, .03)),
    ('robe_f', 'hips', (0, -.12, .96), (0, -.18, .20)),
    ('robe_b', 'hips', (0, .12, .96), (0, .18, .20)),
]


def _paint_mask(U, V, C):
    img = np.broadcast_to(C['mask'], (*U.shape, 3)).copy()
    for sgn in (-1.0, 1.0):
        ex = (U - (.5 + sgn * .19)) * sgn
        ey = (V - .50) - .35 * ex
        m_ink = np.clip((1.0 - np.hypot(ex / .14, ey / .062)) * 18, 0, 1)[..., None]
        m_jd = np.clip((1.0 - np.hypot(ex / .105, ey / .038)) * 18, 0, 1)[..., None]
        img = img * (1 - m_ink) + C['mask_line'] * m_ink
        img = img * (1 - m_jd) + C['jade_glow'] * m_jd
    vbar = (np.abs(U - .5) < .018) & (V > .64) & (V < .86)
    hbar = (np.abs(V - .77) < .018) & (np.abs(U - .5) < .09)
    return np.where((vbar | hbar)[..., None], C['jade_glow'], img)


def _emit_mask(U, V, C):
    img = np.zeros((*U.shape, 3), np.float32)
    for sgn in (-1.0, 1.0):
        ex = (U - (.5 + sgn * .19)) * sgn
        ey = (V - .50) - .35 * ex
        m_jd = np.clip((1.0 - np.hypot(ex / .108, ey / .040)) * 18, 0, 1)[..., None]
        img = np.maximum(img, C['jade_glow'] * m_jd * 1.1)
    vbar = (np.abs(U - .5) < .018) & (V > .64) & (V < .86)
    hbar = (np.abs(V - .77) < .018) & (np.abs(U - .5) < .09)
    return np.maximum(img, C['jade_glow'] * np.where(vbar | hbar, 1.0, 0.0)[..., None] * 0.9)


def _paint_hat(U, V, C):
    rib = np.exp(-((((U * 16.0) % 1.0) - 0.5) / 0.07) ** 2)[..., None]
    ring = np.exp(-((((V * 7.0) % 1.0) - 0.5) / 0.09) ** 2)[..., None]
    return C['hat'] * (1 - 0.38 * np.maximum(rib, ring)) + C['hat_rim'] * (0.38 * np.maximum(rib, ring))


def _paint_stole_white(U, V, C):
    """White Daoist front stole with bamboo ink painting + misty mountain hem."""
    bam = sample_sheet('bamboo', U, V, 1.0, 1.0)[..., 0:1]
    mtn = sample_sheet('mountain', U, V, 0.8, 1.2)[..., 0:1]
    col = C['white'] * (1 - 0.45 * bam) + C['ink_mid'] * (0.45 * bam)
    wash = np.clip((0.28 - V) / 0.25 + mtn[..., 0] * 0.45, 0, 1)[..., None] * (V < 0.38)[..., None]
    return col * (1 - 0.65 * wash) + C['ink'] * (0.65 * wash)


def _paint_robe_dark(U, V, C):
    """Dark Daoist outer robe fading into misty white ink-wash mountains at bottom hem."""
    mtn = sample_sheet('mountain', U, V, 1.0, 1.2)
    mist = np.clip((0.34 - V) / 0.28 + mtn[..., 0] * 0.35, 0, 1)[..., None]
    return C['ink'] * (1 - 0.68 * mist) + C['white'] * (0.68 * mist)


def _paint_bamboo(U, V, C):
    node = np.exp(-((((V * 4.0) % 1.0) - 0.5) / 0.08) ** 2)[..., None]
    return C['bamboo'] * (1 - 0.42 * node) + C['bamboo_dark'] * (0.42 * node)


def _paint_staff(U, V, C):
    node = np.exp(-((((V * 8.0) % 1.0) - 0.5) / 0.07) ** 2)[..., None]
    return C['staff'] * (1 - 0.42 * node) + C['staff_dark'] * (0.42 * node)


def _paint_talisman(U, V, C):
    rune = (np.abs(U - 0.5 + 0.16 * np.sin(V * 20.0)) < 0.09) & (V > 0.15) & (V < 0.85)
    return np.where(rune[..., None], C['ink'], C['paper'])


def build(out_dir):
    b = Builder(COLORS, tex_size=TEX_SIZE)

    # 1. Bamboo neck, dark cranium, narrow bone opera mask
    b.tube([(0, 0, 1.52, .042), (0, 0, 1.68, .040)], ['chest', 'neck', 'head'], _paint_bamboo, around=10, steps=3, nodes=2, rough=0.50, tile=(48, 64))
    b.ellipsoid((0, .01, 1.74), (.085, .095, .105), 'head', 'ink', nu=14, nv=10, rough=0.84, tile=(48, 48))
    b.mask_shell((0, -.05, 1.73), width=.155, height=.23, depth=.068, thickness=.020,
                 bones='head', paint=_paint_mask, emit=_emit_mask, nu=20, nv=20, rough=0.42, tile=(160, 160))

    # 2. Wide conical woven bamboo hat (closed with rim torus!) + flowing white chin ribbons
    b.lathe([(1.74, .47), (1.82, .34), (1.92, .18), (1.99, .05), (2.02, .01)], (0, 0), 'head', _paint_hat, nu=26, rough=0.76, tile=(192, 128))
    b.torus_arc((0, 0, 1.74), .465, .016, 0, 360, 'xy', 'head', 'hat_rim', nu=26, nv=8, rough=0.80, tile=(64, 24))
    b.mirror_add(b.ribbon, [(.07, .04, 1.74), (.12, .08, 1.48), (.15, .10, 1.24)], [.034, .038, .014], .012,
                 (0, 1, 0), ['head', 'chest'], 'white', steps=4, nu=6, rough=0.86, tile=(48, 96))

    # 3. Layered Daoist tunic + antique-gold sash + MULTI-PANEL SPLIT ROBE SKIRT (real folds!)
    b.lathe([(1.02, .108), (1.28, .135), (1.48, .155), (1.55, .125), (1.58, .048)], (0, 0),
            ['hips', 'spine', 'chest'], _paint_robe_dark, nu=24, x_scale=1.12, y_scale=0.82, rough=0.86, tile=(160, 160))
    b.lathe([(.98, .122), (1.03, .126), (1.08, .120)], (0, 0), ['hips', 'spine'], 'gold', nu=22, x_scale=1.14, y_scale=0.86, rough=0.38, metal=0.55, tile=(96, 32))
    # Front white Daoist stole panel + split side & back dark ink-mountain panels
    b.cloth_panel(1.02, .08, .126, .240, -24, 24, (0, 0), ['hips', 'robe_f'], _paint_stole_white,
                  nu=12, nv=12, thick=.018, x_scale=1.12, y_scale=0.92, fold_amp=.016, fold_freq=3.0, tile=(160, 192))
    b.cloth_panel(1.02, .06, .126, .310, 140, 220, (0, 0), ['hips', 'robe_b'], _paint_robe_dark,
                  nu=12, nv=12, thick=.018, x_scale=1.12, y_scale=0.92, fold_amp=.020, fold_freq=4.0, tile=(160, 192))
    b.cloth_panel(1.02, .07, .124, .300, 20, 148, (0, 0), ['hips', 'thigh.L', 'robe_f', 'robe_b'], _paint_robe_dark,
                  nu=14, nv=12, thick=.018, x_scale=1.12, y_scale=0.92, fold_amp=.020, fold_freq=4.0, tile=(160, 192))
    b.cloth_panel(1.02, .07, .124, .300, -148, -20, (0, 0), ['hips', 'thigh.R', 'robe_f', 'robe_b'], _paint_robe_dark,
                  nu=14, nv=12, thick=.018, x_scale=1.12, y_scale=0.92, fold_amp=.020, fold_freq=4.0, tile=(160, 192))

    # 4. Seamless wide Daoist sleeves + sculpted bamboo hands
    def arms():
        b.tube([(.14, 0, 1.52, .085), (.23, -.01, 1.32, .112), (.31, -.05, .98, .142)],
               ['chest', 'arm.L', 'fore.L'], _paint_robe_dark, around=12, steps=5, rough=0.86, tile=(128, 128))
        b.ribbon([(.26, -.02, 1.22), (.32, -.04, .88), (.35, -.04, .56)], [.11, .14, .05], .032, (1, 0, 0),
                 ['arm.L', 'fore.L'], _paint_stole_white, steps=4, nu=6, rough=0.86, tile=(64, 96))
        b.mudra_hand((.31, -.05, .96), (0, -.25, -1), (0, -1, 0), .13, 'hand.L', _paint_bamboo, gesture='open', rough=0.50, tile=(48, 48))
    b.mirror_add(arms)

    def legs():
        b.tube([(.09, 0, .94, .058), (.10, 0, .50, .048), (.10, .01, .10, .038)], ['thigh.L', 'shin.L'], 'ink', around=8, steps=3, rough=0.88, tile=(32, 48))
        b.tube([(.10, .02, .10, .036), (.10, -.12, .03, .024)], 'foot.L', 'ink', around=8, steps=3, rough=0.86, tile=(32, 32))
    b.mirror_add(legs)

    # 5. Tall upright curved bamboo staff in right hand + carved gold bell + twin talismans
    b.tube([(-.34, -.08, .02, .024), (-.34, -.08, 1.05, .025), (-.34, -.08, 1.92, .024),
            (-.37, -.08, 2.06, .022), (-.46, -.08, 2.11, .020), (-.52, -.08, 2.02, .016)],
           'hand.R', _paint_staff, around=10, steps=6, nodes=7, node_bulge=0.18, rough=0.54, tile=(64, 192))
    b.lathe([(1.84, .055), (1.92, .042), (1.98, .020)], (-.48, -.08), 'hand.R', 'gold', nu=14, rough=0.38, metal=0.55, tile=(48, 48))
    b.plate((-.45, -.09, 1.66), (.055, .008, .22), (0, 6, 0), 'hand.R', _paint_talisman, rough=0.86, metal=0.0, tile=(48, 96))
    b.plate((-.51, -.07, 1.62), (.055, .008, .22), (0, -8, 0), 'hand.R', _paint_talisman, rough=0.86, metal=0.0, tile=(48, 96))

    b.bake_and_save(NAME, out_dir, BONES, motion_module='motion_humanoid', motion_style='staff',
                    clips=('Idle', 'Walk', 'Attack', 'Spell', 'Death'))

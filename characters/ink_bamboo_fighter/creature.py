"""Bamboo Yao Fist Fighter (Truc Dau Si, id 102). Polished v2: split ink-wash robes, seamless shoulders, sculpted claws."""
import numpy as np
from meshkit import Builder, shape, sample_sheet

NAME = 'ink_bamboo_fighter'
BUILD_MODE = 'mesh'
TRIANGLES = 10500
TEX_SIZE = 1024

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    ink='1f2229', ink_mid='383c46', white='eeeeea',
    mask='f4f2ec', mask_line='16181e',
    bamboo='58784c', bamboo_dark='32472c',
    leaf='6e8e56', leaf_dark='3b522f',
    gold='c8a85e', jade_glow='7ef2be',
).items()}

BONES = [
    ('root', None, (0, 0, 0), (0, -.15, 0)),
    ('hips', 'root', (0, 0, .94), (0, 0, 1.06)),
    ('spine', 'hips', (0, 0, 1.06), (0, 0, 1.24)),
    ('chest', 'spine', (0, 0, 1.24), (0, 0, 1.46)),
    ('neck', 'chest', (0, 0, 1.46), (0, 0, 1.56)),
    ('head', 'neck', (0, 0, 1.56), (0, 0, 1.78)),
    ('hair.L', 'head', (.08, .05, 1.66), (.22, .10, 1.12)),
    ('hair_c', 'head', (0, .09, 1.66), (0, .16, 1.06)),
    ('arm.L', 'chest', (.18, 0, 1.44), (.25, 0, 1.18)),
    ('fore.L', 'arm.L', (.25, 0, 1.18), (.28, -.02, .88)),
    ('hand.L', 'fore.L', (.28, -.02, .88), (.28, -.03, .72)),
    ('thigh.L', 'hips', (.10, 0, .92), (.11, 0, .50)),
    ('shin.L', 'thigh.L', (.11, 0, .50), (.11, .01, .10)),
    ('foot.L', 'shin.L', (.11, .01, .10), (.11, -.12, .03)),
    ('robe_f', 'hips', (0, -.12, .94), (0, -.16, .48)),
    ('robe_b', 'hips', (0, .12, .94), (0, .16, .48)),
]


def _paint_mask(U, V, C):
    img = np.broadcast_to(C['mask'], (*U.shape, 3)).copy()
    edge = np.hypot((U - .5) * 2, (V - .5) * 2)
    rim = np.clip((edge - .86) / .14, 0, 1)[..., None]
    img = img * (1 - .28 * rim) + C['mask_line'] * (.28 * rim)
    for sgn in (-1.0, 1.0):
        ex = (U - (.5 + sgn * .20)) * sgn
        ey = (V - .48) - .38 * ex
        m_ink = np.clip((1.0 - np.hypot(ex / .145, ey / .068)) * 18, 0, 1)[..., None]
        m_jade = np.clip((1.0 - np.hypot(ex / .112, ey / .040)) * 18, 0, 1)[..., None]
        img = img * (1 - m_ink) + C['mask_line'] * m_ink
        img = img * (1 - m_jade) + C['jade_glow'] * m_jade
    rx = (U - .5) / .052
    ry = (V - .72) / .13
    rd = np.hypot((rx - .28 * np.sin(ry * 3.1)) / (1.0 - .55 * np.clip(ry, -1, 1) ** 2), ry)
    m_ri = np.clip((1.0 - rd / 1.15) * 16, 0, 1)[..., None]
    m_rj = np.clip((1.0 - rd / .78) * 16, 0, 1)[..., None]
    img = img * (1 - m_ri) + C['bamboo_dark'] * m_ri
    return img * (1 - m_rj) + C['jade_glow'] * m_rj


def _emit_mask(U, V, C):
    img = np.zeros((*U.shape, 3), np.float32)
    for sgn in (-1.0, 1.0):
        ex = (U - (.5 + sgn * .20)) * sgn
        ey = (V - .48) - .38 * ex
        m_jade = np.clip((1.0 - np.hypot(ex / .115, ey / .042)) * 18, 0, 1)[..., None]
        img = np.maximum(img, C['jade_glow'] * m_jade * 1.1)
    rx = (U - .5) / .052
    ry = (V - .72) / .13
    rd = np.hypot((rx - .28 * np.sin(ry * 3.1)) / (1.0 - .55 * np.clip(ry, -1, 1) ** 2), ry)
    m_rj = np.clip((1.0 - rd / .78) * 16, 0, 1)[..., None]
    return np.maximum(img, C['jade_glow'] * m_rj * 0.9)


def _paint_tunic(U, V, C):
    front_u = ((U + 0.5) % 1.0) - 0.5
    mtn = sample_sheet('mountain', U, V, 1.0, 1.0)
    damask = mtn[..., 2:3]
    img = np.broadcast_to(C['ink'], (*U.shape, 3)) * (0.92 + 0.14 * damask)
    white_side = (front_u > -0.14 + 0.22 * (1.0 - V)) & (front_u < 0.24)
    collar = (np.abs(front_u - (-0.14 + 0.22 * (1.0 - V))) < 0.028) & (V > 0.22)
    w_col = C['white'] * (1.0 - 0.12 * damask)
    img = np.where(white_side[..., None], w_col, img)
    return np.where(collar[..., None], C['ink_mid'], img)


def _paint_panel_white(U, V, C):
    """Front white panel with real Lục Thanh Hà ink-wash mountain blotches rising from bottom hem!"""
    mtn = sample_sheet('mountain', U, V, 0.8, 1.2)
    ink_wash = np.clip(mtn[..., 0] * 1.15 + (0.32 - V) * 1.2, 0, 1) * (V < 0.48)
    edge = ((U < 0.06) | (U > 0.94))[..., None]
    col = C['white'] * (1 - 0.72 * ink_wash[..., None]) + C['ink'] * (0.72 * ink_wash[..., None])
    return np.where(edge, C['ink_mid'], col)


def _paint_panel_dark(U, V, C):
    """Side/back dark martial panels fading to pale ink mist at hem with bamboo shadow texture."""
    mtn = sample_sheet('mountain', U, V, 1.0, 1.0)
    mist = np.clip((0.36 - V) / 0.30 + mtn[..., 0] * 0.25, 0, 1)[..., None]
    return C['ink'] * (1 - 0.68 * mist) + C['white'] * (0.68 * mist)


def _paint_sleeve(U, V, C):
    mtn = sample_sheet('mountain', U, V, 1.0, 1.0)
    ink_t = np.clip((0.44 - V + 0.12 * mtn[..., 0]) / 0.28, 0, 1)[..., None]
    return C['white'] * (1 - ink_t) + C['ink'] * ink_t


def _paint_bamboo(U, V, C):
    node = np.exp(-((((V * 3.0) % 1.0) - 0.5) / 0.085) ** 2)[..., None]
    grain = 0.06 * np.sin(U * 52.0)[..., None]
    return np.clip((C['bamboo'] + grain) * (1 - 0.44 * node) + C['bamboo_dark'] * (0.44 * node), 0, 1)


def _paint_hair_leaf(U, V, C):
    t = np.clip((V - 0.72) / 0.12, 0, 1)[..., None]
    vein = np.exp(-(((U - 0.5) / 0.06) ** 2))[..., None] * t
    leaf_col = C['leaf'] * (1 - 0.30 * vein) + C['leaf_dark'] * (0.30 * vein)
    return C['ink'] * (1 - t) + leaf_col * t


def _paint_sash(U, V, C):
    gold_line = np.clip((V - 0.84) / 0.06, 0, 1)[..., None]
    return C['ink'] * (1 - gold_line) + C['gold'] * gold_line


def _paint_shin_wrap(U, V, C):
    stripe = np.sin((U * 4.0 + V * 14.0) * np.pi)
    t = np.clip(stripe * 2.5 + 0.5, 0, 1)[..., None]
    return C['bamboo_dark'] * (1 - t) + C['bamboo'] * t


def build(out_dir):
    b = Builder(COLORS, tex_size=TEX_SIZE)

    # 1. Head cranium + segmented bamboo neck + curved opera demon mask + bamboo-shoot horns
    b.ellipsoid((0, .01, 1.66), (.092, .105, .118), 'head', 'ink', nu=16, nv=10, rough=0.84, tile=(48, 48))
    b.tube([(0, .01, 1.43, .048), (0, .01, 1.52, .046), (0, .01, 1.60, .045)],
           ['chest', 'neck', 'head'], _paint_bamboo, around=12, steps=4, nodes=2, rough=0.50, tile=(64, 64))
    b.mask_shell((0, -.055, 1.65), width=.175, height=.245, depth=.072, thickness=.022,
                 bones='head', paint=_paint_mask, emit=_emit_mask, nu=22, nv=22, rough=0.40, tile=(192, 192))
    b.mirror_add(b.tube, [(.040, -.01, 1.74, .022), (.062, -.02, 1.82, .016), (.085, -.025, 1.90, .006)],
                 'head', _paint_bamboo, around=10, steps=4, nodes=3, node_bulge=0.18, rough=0.44, tile=(64, 96))

    # 2. Seven sculpted ink-black hair locks ending in bamboo leaves, weighted smoothly along head->chest->spine!
    b.ribbon([(0, .10, 1.72), (0, .15, 1.50), (0, .18, 1.24), (0, .19, 1.00), (0, .20, .86)],
             [.046, .050, .048, .060, .006], .024, (0, 1, 0), ['head', 'chest', 'spine'], _paint_hair_leaf,
             steps=5, nu=8, rough=0.80, tile=(64, 160))
    for pts, ws, fd in [
        ([(.075, .06, 1.71), (.18, .07, 1.50), (.30, .08, 1.28), (.40, .09, 1.06), (.45, .09, .92)], [.040, .044, .042, .056, .006], (.3, 1, 0)),
        ([(.065, .09, 1.70), (.13, .13, 1.46), (.21, .16, 1.20), (.27, .17, .96), (.31, .18, .82)], [.042, .046, .044, .056, .006], (.2, 1, 0)),
        ([(.045, .10, 1.71), (.08, .15, 1.48), (.11, .18, 1.22), (.13, .19, .98), (.14, .20, .84)], [.040, .044, .042, .054, .006], (0, 1, 0)),
    ]:
        b.mirror_add(b.ribbon, pts, ws, .022, fd, ['head', 'chest', 'hair.L'], _paint_hair_leaf, steps=5, nu=8, rough=0.80, tile=(64, 160))

    # 3. Seamless cross-collar martial tunic + wide dark sash with crisp antique-gold top edge
    b.lathe([(1.00, .112), (1.14, .126), (1.28, .156), (1.40, .176), (1.45, .148), (1.475, .052)], (0, 0),
            ['hips', 'spine', 'chest'], _paint_tunic, nu=24, x_scale=1.15, y_scale=0.82, rough=0.86, tile=(192, 160))
    b.lathe([(.92, .126), (.98, .130), (1.05, .125)], (0, 0),
            ['hips', 'spine'], _paint_sash, nu=24, x_scale=1.18, y_scale=0.88, rough=0.76, tile=(160, 64))

    # 4. MULTI-PANEL SPLIT MARTIAL SKIRT (real folds + hem thickness + 0 open edges — replaces truncated cone!)
    b.cloth_panel(.94, .44, .128, .210, -28, 28, (0, 0), ['hips', 'robe_f'], _paint_panel_white,
                  nu=12, nv=10, thick=.018, x_scale=1.18, y_scale=0.92, fold_amp=.014, fold_freq=3.0, tile=(160, 160))
    b.cloth_panel(.94, .46, .128, .225, 145, 215, (0, 0), ['hips', 'robe_b'], _paint_panel_dark,
                  nu=12, nv=10, thick=.018, x_scale=1.18, y_scale=0.92, fold_amp=.016, fold_freq=4.0, tile=(160, 160))
    b.cloth_panel(.94, .42, .126, .248, 22, 152, (0, 0), ['hips', 'thigh.L', 'robe_f', 'robe_b'], _paint_panel_dark,
                  nu=14, nv=10, thick=.018, x_scale=1.18, y_scale=0.92, fold_amp=.018, fold_freq=4.0,
                  hem_drop=lambda U: 0.05 * np.sin(U * np.pi), tile=(160, 160))
    b.cloth_panel(.94, .42, .126, .248, -152, -22, (0, 0), ['hips', 'thigh.R', 'robe_f', 'robe_b'], _paint_panel_dark,
                  nu=14, nv=10, thick=.018, x_scale=1.18, y_scale=0.92, fold_amp=.018, fold_freq=4.0,
                  hem_drop=lambda U: 0.05 * np.sin(U * np.pi), tile=(160, 160))

    # 5. Seamless shoulder sleeves (tapered sleeve tube into torso, NO round white shoulder balls!) + lacquered bamboo gauntlets & claws!
    def arms():
        b.tube([(.14, 0, 1.43, .082), (.20, 0, 1.36, .092), (.24, 0, 1.24, .106), (.25, -.01, 1.14, .112)],
               ['chest', 'arm.L'], _paint_sleeve, around=14, steps=5, rough=0.86, tile=(128, 128))
        # Enlarged lacquered bamboo bracer forearm with bold culm nodes
        b.tube([(.25, 0, 1.18, .068), (.265, -.01, 1.03, .062), (.278, -.018, .88, .066)],
               'fore.L', _paint_bamboo, around=14, steps=6, nodes=3, node_bulge=0.22, rough=0.44, tile=(96, 128))
        b.ellipsoid((.28, -.02, .85), (.044, .034, .042), 'hand.L', 'bamboo_dark', nu=10, nv=8, rough=0.46, tile=(48, 48))
        for ox, oy, dz in [(-.036, -.022, .02), (-.020, -.018, -.01), (0.0, -.014, -.02), (.020, -.012, -.01), (.034, .002, .02)]:
            b.tube([
                (.28 + ox * .7, -.02 + oy * .7, .83, .011),
                (.28 + ox * 1.15, -.03 + oy * 1.15, .76 + dz * .5, .009),
                (.28 + ox * 1.35, -.045 + oy * 1.35, .69 + dz, .003),
            ], 'hand.L', _paint_bamboo, around=7, steps=3, nodes=2, rough=0.38, tile=(32, 64))
    b.mirror_add(arms)

    # 6. Baggy dark trousers, bamboo-strip shin guards, pointed black cloth boots
    def legs():
        b.tube([(.10, 0, .92, .084), (.11, 0, .70, .090), (.11, .01, .50, .072)], ['hips', 'thigh.L'], 'ink', around=12, steps=4, rough=0.88, tile=(48, 64))
        b.tube([(.11, .01, .50, .060), (.11, .01, .30, .050), (.11, .01, .10, .042)], 'shin.L', _paint_shin_wrap, around=12, steps=4, rough=0.60, tile=(96, 128))
        b.tube([(.11, .02, .10, .040), (.11, -.02, .048, .042), (.11, -.11, .032, .032), (.11, -.175, .024, .014)], 'foot.L', 'ink', around=10, steps=4, rough=0.85, tile=(48, 48))
    b.mirror_add(legs)

    b.bake_and_save(NAME, out_dir, BONES, motion_module='motion_humanoid', motion_style='fist',
                    clips=('Idle', 'Walk', 'Attack', 'Spell', 'Death'))

"""Ten-Thousand-Year Tree Demon Sovereign (Van Nien Thu Yeu, 6.0m boss). Polished v2: 3D sculpted head, real gold embroidery, 5-petal blossoms, 9 hair locks."""
import numpy as np
from meshkit import Builder, shape, sample_sheet

NAME = 'ink_tree_king'
BUILD_MODE = 'mesh'
TRIANGLES = 32000
TEX_SIZE = 2048

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    ink='20232b', ink_deep='14161c',
    gold='d8b462', gold_dark='8c6b2d',
    bark='564e44', bark_dark='322d27', bark_pale='8c8578',
    skin='d0dad1', skin_crack='3a5248',
    hair='e9eae7', hair_shade='b0b6b4',
    jade='92d8bd', jade_glow='7df5cc',
    moss='647c3e', blossom='f7f3e4',
    dragon='bccdc0', dragon_dark='667a70',
).items()}

BONES = [
    ('root', None, (0, 0, 0), (0, -.5, 0)),
    ('hips', 'root', (0, 0, 1.50), (0, 0, 2.40)),
    ('spine', 'hips', (0, 0, 2.40), (0, 0, 3.30)),
    ('chest', 'spine', (0, 0, 3.30), (0, 0, 4.15)),
    ('neck', 'chest', (0, 0, 4.15), (0, 0, 4.42)),
    ('head', 'neck', (0, 0, 4.42), (0, 0, 5.05)),
    ('hair_c', 'head', (0, .28, 4.65), (0, .58, 2.60)),
    ('halo', 'chest', (0, .55, 4.35), (0, .55, 5.75)),
    ('arm.L', 'chest', (.62, 0, 3.92), (1.28, -.10, 3.32)),
    ('fore.L', 'arm.L', (1.28, -.10, 3.32), (1.92, -.28, 3.05)),
    ('root_arm.L', 'chest', (.58, .30, 3.72), (1.42, .35, 4.38)),
    ('root_fore.L', 'root_arm.L', (1.42, .35, 4.38), (1.76, .18, 5.25)),
    ('dragon', 'root', (.60, -.75, .65), (1.15, -.95, 1.15)),
]


def _paint_face(U, V, C):
    img = np.broadcast_to(C['skin'], (*U.shape, 3)).copy()
    cheek = np.clip((np.abs(U - .5) - .26) / .24, 0, 1)[..., None]
    img = img * (1 - .22 * cheek) + C['bark_pale'] * (.22 * cheek)
    for sgn in (-1.0, 1.0):
        ex = (U - (.5 + sgn * .16)) * sgn
        ey = (V - .53) - .20 * ex
        brow = np.clip((1.0 - np.hypot(ex / .14, (ey - .07) / .028)) * 14, 0, 1)[..., None]
        img = img * (1 - brow) + C['hair_shade'] * brow
        e_ink = np.clip((1.0 - np.hypot(ex / .11, ey / .040)) * 16, 0, 1)[..., None]
        e_jd = np.clip((1.0 - np.hypot(ex / .078, ey / .022)) * 16, 0, 1)[..., None]
        img = img * (1 - e_ink) + C['ink_deep'] * e_ink
        img = img * (1 - e_jd) + C['jade_glow'] * e_jd
    tx, ty = (U - .5) / .048, (V - .70) / .090
    t_ink = np.clip((1.0 - np.hypot(tx, ty)) * 16, 0, 1)[..., None]
    t_jd = np.clip((1.0 - np.hypot(tx * 1.45, ty * 1.35)) * 16, 0, 1)[..., None]
    img = img * (1 - t_ink) + C['skin_crack'] * t_ink
    img = img * (1 - t_jd) + C['jade_glow'] * t_jd
    mouth = np.exp(-(((V - .30) / .015) ** 2)) * (np.abs(U - .5) < .09)
    img = img * (1 - .45 * mouth[..., None]) + C['skin_crack'] * (.45 * mouth[..., None])
    cr = np.exp(-(((np.abs(U - .5) - .24 - .03 * np.sin(V * 22.0)) / .010) ** 2)) * ((V > .28) & (V < .66))
    return img * (1 - .7 * cr[..., None]) + C['jade_glow'] * (.7 * cr[..., None])


def _emit_face(U, V, C):
    img = np.zeros((*U.shape, 3), np.float32)
    for sgn in (-1.0, 1.0):
        ex = (U - (.5 + sgn * .16)) * sgn
        ey = (V - .53) - .20 * ex
        e_jd = np.clip((1.0 - np.hypot(ex / .082, ey / .025)) * 16, 0, 1)[..., None]
        img = np.maximum(img, C['jade_glow'] * e_jd * 1.1)
    t_jd = np.clip((1.0 - np.hypot((U - .5) / .034, (V - .70) / .068)) * 16, 0, 1)[..., None]
    img = np.maximum(img, C['jade_glow'] * t_jd * 1.2)
    cr = np.exp(-(((np.abs(U - .5) - .24 - .03 * np.sin(V * 22.0)) / .010) ** 2)) * ((V > .28) & (V < .66))
    return np.maximum(img, C['jade_glow'] * cr[..., None] * 0.55)


def _paint_imperial_robe(U, V, C):
    """Real Lục Thanh Hà damask + antique gold cloud embroidery on deep imperial ink robes!"""
    mtn = sample_sheet('mountain', U, V, 2.0, 1.0)
    bam = sample_sheet('bamboo', U, V, 2.0, 1.0)
    damask = mtn[..., 2:3]
    gold_cloud = np.clip(mtn[..., 1] * 1.35 * ((V < 0.35) | (V > 0.72)), 0, 1)
    gold_bam = np.clip(bam[..., 0] * 0.85 * ((V > 0.32) & (V < 0.74)), 0, 1)
    front_u = ((U + 0.5) % 1.0) - 0.5
    center = np.abs(front_u) < 0.06
    border = (np.abs(np.abs(front_u) - 0.065) < 0.012) | (np.abs(V - 0.08) < 0.014) | (np.abs(V - 0.90) < 0.014)
    img = C['ink'] * (0.92 + 0.16 * damask)
    img = np.where(center[..., None], C['ink_deep'], img)
    g = np.clip(np.maximum(np.maximum(gold_cloud, gold_bam), border.astype(np.float32)), 0, 1)[..., None]
    return img * (1 - g) + C['gold'] * g


def _paint_bark_glow(U, V, C):
    groove = 0.5 + 0.5 * np.sin(U * 44.0 + np.sin(V * 14.0) * 1.5)
    base = C['bark_dark'] * (1 - groove[..., None]) + C['bark'] * groove[..., None]
    vein = np.exp(-(((U - 0.5 - 0.06 * np.sin(V * 16.0)) / 0.030) ** 2))[..., None]
    return base * (1 - vein) + C['jade_glow'] * vein


def _emit_bark_glow(U, V, C):
    vein = np.exp(-(((U - 0.5 - 0.06 * np.sin(V * 16.0)) / 0.028) ** 2))[..., None]
    return C['jade_glow'] * vein * 0.90


def _paint_bark(U, V, C):
    groove = 0.5 + 0.5 * np.sin(U * 48.0 + np.sin(V * 16.0) * 1.6)
    return C['bark_dark'] * (1 - groove[..., None]) + C['bark'] * groove[..., None]


def _paint_talisman(U, V, C):
    border = (U < 0.12) | (U > 0.88) | (V < 0.08) | (V > 0.92)
    rune = (np.abs(U - 0.5 + 0.15 * np.sin(V * 24.0)) < 0.07) & (V > 0.18) & (V < 0.82)
    img = np.broadcast_to(C['gold'], (*U.shape, 3)).copy()
    img = np.where(border[..., None], C['gold_dark'], img)
    return np.where(rune[..., None], C['ink_deep'], img)


def _paint_dragon(U, V, C):
    sc = (np.sin(U * 34.0) * np.sin(V * 90.0)) > 0.25
    return np.where(sc[..., None], C['dragon_dark'], C['dragon'])


def build(out_dir):
    b = Builder(COLORS, tex_size=TEX_SIZE)

    # 1. Imperial torso & layered root-draped lower robes with real Lục Thanh Hà gold cloud embroidery!
    b.lathe([(2.20, .62), (2.75, .58), (3.35, .64), (3.95, .74), (4.18, .56), (4.24, .20)], (0, 0),
            ['hips', 'spine', 'chest'], _paint_imperial_robe, nu=28, x_scale=1.18, y_scale=0.84, rough=0.84, tile=(256, 224))
    b.lathe([(.05, 1.82), (.65, 1.56), (1.35, 1.18), (2.25, .68)], (0, 0),
            ['root', 'hips'], _paint_imperial_robe, nu=28, x_scale=1.12, y_scale=0.95, rough=0.86, tile=(256, 224))
    # Front ornate imperial stole panel with real cloth folds
    b.cloth_panel(3.15, .45, .36, .68, -22, 22, (0, -.24), ['hips', 'spine'], _paint_imperial_robe,
                  nu=10, nv=10, thick=.05, fold_amp=.04, fold_freq=3.0, tile=(160, 192))

    # 2. Glowing jade heart core + antique gold bezel & imperial waist girdle
    b.ellipsoid((0, -.58, 3.68), (.24, .18, .34), 'chest', 'jade_glow', emit='jade_glow', nu=16, nv=10, rough=0.22, tile=(64, 64))
    b.torus_arc((0, -.56, 3.68), .30, .065, 0, 360, 'xz', 'chest', 'gold', nu=22, nv=8, rough=0.35, metal=0.48, tile=(64, 32))
    b.lathe([(2.82, .64), (3.00, .68), (3.18, .64)], (0, 0), ['hips', 'spine'], 'gold', nu=24, x_scale=1.20, y_scale=0.86, rough=0.35, metal=0.48, tile=(96, 48))

    # 3. TRUE 3D SCULPTED ANCIENT EMPEROR HEAD + multi-lock flowing white beard & 9 wavy white hair locks!
    b.tube([(0, 0, 4.18, .19), (0, 0, 4.46, .18)], ['chest', 'neck', 'head'], 'skin', around=12, steps=3, rough=0.68, tile=(48, 48))
    b.sculpted_head((0, -.04, 4.66), (.34, .36, .38), 'head', _paint_face, emit=_emit_face, rough=0.58, tile=(256, 256))
    # Flowing multi-lock white beard & mustache
    b.hair_bundle([(0, -.36, 4.38), (0, -.46, 3.98), (0, -.44, 3.50), (0, -.38, 3.05)],
                  [.09, .11, .09, .02], .055, (0, -1, 0), ['head', 'chest'], 'hair', count=5, spread=0.16, wave_amp=0.04, rough=0.84, tile=(96, 160))
    # 9-lock flowing white hair waterfall behind head & shoulders!
    b.hair_bundle([(0, .24, 4.86), (0, .48, 4.05), (0, .60, 3.05), (0, .72, 2.05), (0, .82, 1.20)],
                  [.16, .20, .21, .18, .05], .08, (0, 1, 0), ['head', 'chest', 'spine', 'hips'], 'hair', count=9, spread=0.52, wave_amp=0.08, rough=0.84, tile=(128, 224))

    # 4. Open filigree imperial gold crown + pale-jade antler horns + REAL 5-PETAL CURVED BLOSSOM CLUSTERS!
    b.torus_arc((0, -.02, 4.94), .32, .048, 0, 360, 'xy', 'head', 'gold', nu=24, nv=8, rough=0.32, metal=0.48, tile=(96, 32))
    b.ribbon([(0, -.26, 4.94), (0, -.28, 5.36), (0, -.26, 5.78), (0, -.22, 6.02)], [.11, .09, .05, .01], .032, (0, -1, 0), 'head', 'gold', steps=5, nu=6, rough=0.30, metal=0.48, tile=(48, 96))
    b.mirror_add(b.ribbon, [(.16, -.22, 4.94), (.26, -.22, 5.28), (.20, -.20, 5.62), (.12, -.18, 5.76)], [.065, .055, .035, .01], .024, (0, -1, 0), 'head', 'gold', steps=4, nu=6, rough=0.30, metal=0.48, tile=(48, 80))
    def antler_and_blossoms():
        b.tube([(.18, -.02, 4.98, .072), (.46, -.02, 5.26, .058), (.68, .04, 5.66, .042), (.80, .06, 5.96, .016)], 'head', 'jade', around=10, steps=5, rough=0.36, tile=(64, 96))
        b.tube([(.46, -.02, 5.26, .044), (.40, -.06, 5.62, .028), (.36, -.08, 5.84, .012)], 'head', 'jade', around=8, steps=3, rough=0.36, tile=(48, 64))
        b.tube([(.60, .02, 5.50, .038), (.88, .06, 5.68, .026), (1.06, .08, 5.78, .012)], 'head', 'jade', around=8, steps=3, rough=0.36, tile=(48, 64))
        for bx, by, bz, br in [(.56, -.08, 5.45, .17), (.88, .02, 5.72, .16), (.74, -.28, 4.02, .18), (1.12, .22, 5.32, .18)]:
            b.blossom_cluster((bx, by, bz), br, 'head' if bz > 4.6 else 'chest', 'blossom', 'gold', rough=0.70, tile=(48, 48))
    b.mirror_add(antler_and_blossoms)

    # 5. Sweeping embroidered imperial sleeves + sculpted 5-finger sovereign hands!
    def imperial_arm():
        b.ellipsoid((.76, -.02, 4.02), (.34, .30, .24), 'chest', 'gold', nu=12, nv=8, rough=0.36, metal=0.48, tile=(64, 64))
        b.tube([(.66, 0, 3.92, .32), (1.18, -.08, 3.44, .38), (1.68, -.22, 3.10, .34)], ['arm.L', 'fore.L'], _paint_imperial_robe, around=14, steps=5, rough=0.85, tile=(192, 160))
        b.ribbon([(1.12, -.04, 3.36), (1.28, -.06, 2.65), (1.36, -.08, 2.00)], [.34, .38, .20], .08, (0, -1, 0), ['arm.L', 'fore.L'], _paint_imperial_robe, steps=4, nu=8, rough=0.86, tile=(128, 128))
        b.ribbon([(1.48, -.14, 3.00), (1.58, -.14, 2.45), (1.62, -.16, 1.98)], [.16, .14, .04], .05, (0, -1, 0), 'fore.L', 'moss', steps=4, nu=6, rough=0.90, tile=(48, 64))
        b.tube([(1.64, -.20, 3.10, .14), (1.98, -.28, 3.06, .11)], 'fore.L', 'skin', around=10, steps=3, rough=0.64, tile=(48, 48))
        b.mudra_hand((1.98, -.28, 3.06), (1, -.25, .1), (0, 0, 1), .36, 'fore.L', 'skin', gesture='open', rough=0.64, tile=(48, 48))
    b.mirror_add(imperial_arm)

    # 6. Two colossal twisted root arms rising behind shoulders with glowing jade qi veins & dragon claws!
    def giant_root_arm():
        b.tube([(.56, .28, 3.68, .30), (1.18, .36, 4.02, .28), (1.58, .32, 4.62, .25), (1.76, .20, 5.26, .22)],
               ['root_arm.L', 'root_fore.L'], _paint_bark_glow, emit=_emit_bark_glow, around=14, steps=6, rough=0.78, tile=(160, 192))
        for cp in [
            [(1.74, .18, 5.28, .09), (1.60, .04, 5.66, .065), (1.36, -.12, 5.76, .022)],
            [(1.78, .20, 5.28, .09), (1.78, .04, 5.74, .065), (1.56, -.12, 5.90, .022)],
            [(1.82, .22, 5.24, .085), (1.96, .08, 5.64, .060), (1.82, -.08, 5.82, .020)],
            [(1.64, .16, 5.14, .080), (1.42, -.02, 5.30, .055), (1.28, -.16, 5.22, .020)],
        ]:
            b.tube(cp, 'root_fore.L', _paint_bark, around=8, steps=4, rough=0.72, tile=(64, 96))
    b.mirror_add(giant_root_arm)

    # 7. Great broken circular root-and-gold halo + hanging carved gold talisman plaques
    b.torus_arc((0, .58, 4.46), 1.48, .095, -42, 222, 'xz', 'halo', _paint_bark, nu=34, nv=10, rough=0.76, tile=(192, 64))
    b.torus_arc((0, .54, 4.46), 1.54, .055, 20, 160, 'xz', 'halo', 'gold', nu=24, nv=8, rough=0.34, metal=0.48, tile=(128, 48))
    b.mirror_add(lambda: [b.plate((px, py, pz), (sx, .04, sz), (0, 0, 0), 'halo', _paint_talisman, rough=0.36, metal=0.48, tile=(96, 160))
                          for px, py, pz, sx, sz in [(.66, .46, 4.72, .16, .42), (1.46, .34, 3.85, .17, .46)]])

    # 8. Vast gnarled ancient root throne + detailed horned sleeping pale-jade dragon (with dorsal fins & whiskers!)
    for rc in [
        [(0, -.52, 2.30, .20), (.55, -.78, 1.55, .24), (1.15, -.95, .75, .28), (1.75, -.88, .18, .24), (2.10, -.55, .10, .14)],
        [(.35, -.38, 2.20, .18), (1.05, -.42, 1.35, .24), (1.68, -.15, .58, .26), (2.05, .35, .16, .20)],
        [(.40, .42, 2.15, .20), (1.12, .68, 1.25, .26), (1.68, .82, .45, .26), (1.98, .92, .14, .18)],
        [(0, .58, 2.25, .22), (.42, .98, 1.20, .26), (.85, 1.35, .42, .26), (1.28, 1.60, .14, .18)],
    ]:
        b.mirror_add(b.tube, rc, ['root', 'hips'], _paint_bark, around=10, steps=6, rough=0.82, tile=(128, 192))

    # Sleeping pale-jade wooden dragon with snout, beard/whiskers, dorsal mane ridge, antlers, glowing jade eyes
    b.tube([(-1.45, .42, .32, .22), (-1.28, -.68, .55, .26), (-.55, -1.22, .68, .29),
            (.25, -1.26, .66, .28), (.92, -1.08, .78, .26), (1.12, -1.16, 1.04, .22)],
           ['root', 'dragon'], _paint_dragon, around=14, steps=8, rough=0.58, tile=(192, 128))
    b.ellipsoid((1.16, -1.28, 1.06), (.22, .34, .18), 'dragon', 'dragon', nu=14, nv=10, rough=0.54, tile=(64, 64))
    b.tube([(1.16, -1.52, 1.02, .12), (1.18, -1.80, .98, .08)], 'dragon', 'dragon', around=10, steps=3, rough=0.54, tile=(48, 48))
    for sgn in (-1, 1):
        b.tube([(1.16 + sgn * .12, -1.14, 1.18, .05), (1.16 + sgn * .24, -.86, 1.46, .02)], 'dragon', 'jade', around=7, steps=3, rough=0.38, tile=(32, 48))
        b.tube([(1.16 + sgn * .10, -1.72, .98, .020), (1.16 + sgn * .36, -1.62, .92, .014), (1.16 + sgn * .50, -1.40, 1.02, .006)], 'dragon', 'hair', around=6, steps=4, rough=0.72, tile=(32, 48))
        b.ellipsoid((1.16 + sgn * .14, -1.42, 1.12), (.045, .05, .035), 'dragon', 'jade_glow', emit='jade_glow', nu=8, nv=6, rough=0.22, tile=(32, 32))

    b.bake_and_save(NAME, out_dir, BONES, motion_module='motion_rooted', motion_style='tree_king',
                    clips=('Idle', 'Attack', 'Spell', 'Death'),
                    extra_rig={'game_clips': {'stand': 'Idle', 'attack': 'Attack', 'spell': 'Spell', 'death': 'Death'}})

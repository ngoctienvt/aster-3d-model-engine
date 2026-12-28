"""Corrupted Wood Deity (Moc Than, 5.8m boss). Polished v2: 3D sculpted half-rotted face, 6 articulated mudra hands, glowing gold halo, real ink-branch silk."""
import numpy as np
from meshkit import Builder, shape, sample_sheet

NAME = 'ink_wood_god'
BUILD_MODE = 'mesh'
TRIANGLES = 28000
TEX_SIZE = 2048

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    ivory='ede9de', ivory_shade='cbc5b6',
    ink='22252b', ink_deep='14161b',
    bark='4c4338', bark_dark='2d2720',
    skin='e2dbcc', rot='35322c',
    gold='dbb664', gold_dark='8c6c2d',
    lotus='eff1e8', lotus_tip='94a89a',
    jade_glow='7df5cc', blossom='f7f3e6',
).items()}

BONES = [
    ('root', None, (0, 0, 0), (0, -.5, 0)),
    ('hips', 'root', (0, 0, 1.80), (0, 0, 2.70)),
    ('spine', 'hips', (0, 0, 2.70), (0, 0, 3.50)),
    ('chest', 'spine', (0, 0, 3.50), (0, 0, 4.35)),
    ('neck', 'chest', (0, 0, 4.35), (0, 0, 4.60)),
    ('head', 'neck', (0, 0, 4.60), (0, 0, 5.15)),
    ('hair_c', 'head', (0, .20, 4.75), (0, .46, 2.50)),
    ('halo', 'chest', (0, .38, 4.70), (0, .38, 5.95)),
    ('arm.L', 'chest', (.36, -.02, 4.12), (.56, -.12, 3.45)),
    ('fore.L', 'arm.L', (.56, -.12, 3.45), (.16, -.36, 3.30)),
    ('arm2.L', 'chest', (.38, .08, 4.18), (1.02, .02, 4.02)),
    ('fore2.L', 'arm2.L', (1.02, .02, 4.02), (1.36, -.10, 4.54)),
    ('arm3.L', 'chest', (.38, .04, 3.92), (1.14, -.04, 3.76)),
]


def _paint_half_rotted_face(U, V, C):
    split = 0.50 + 0.03 * np.sin(V * 20.0)
    is_rot = U < split
    grain = 0.5 + 0.5 * np.sin(U * 42.0 + V * 12.0)
    rot_col = C['bark_dark'] * (1 - grain[..., None]) + C['rot'] * grain[..., None]
    img = np.where(is_rot[..., None], rot_col, C['skin'])
    ex = (U - .66)
    ey = (V - .53) - .10 * ex
    serene_eye = np.clip((1.0 - np.hypot(ex / .105, ey / .026)) * 18, 0, 1)[..., None]
    img = img * (1 - serene_eye) + C['ink_deep'] * serene_eye
    rx = (U - .34)
    ry = (V - .53) + .18 * rx
    r_hole = np.clip((1.0 - np.hypot(rx / .11, ry / .06)) * 16, 0, 1)[..., None]
    r_jd = np.clip((1.0 - np.hypot(rx / .062, ry / .032)) * 18, 0, 1)[..., None]
    img = img * (1 - r_hole) + C['ink_deep'] * r_hole
    img = img * (1 - r_jd) + C['jade_glow'] * r_jd
    cr = np.exp(-(((U - .36 - .03 * np.sin(V * 26.0)) / .010) ** 2)) * (V < .62)
    img = img * (1 - .8 * cr[..., None]) + C['jade_glow'] * (.8 * cr[..., None])
    lip = np.exp(-(((V - .28) / .015) ** 2)) * (np.abs(U - .50) < .08)
    return img * (1 - .38 * lip[..., None]) + C['bark'] * (.38 * lip[..., None])


def _emit_half_rotted_face(U, V, C):
    rx, ry = (U - .34), (V - .53) + .18 * (U - .34)
    r_jd = np.clip((1.0 - np.hypot(rx / .066, ry / .034)) * 18, 0, 1)[..., None]
    cr = np.exp(-(((U - .36 - .03 * np.sin(V * 26.0)) / .010) ** 2)) * (V < .62)
    return np.maximum(C['jade_glow'] * r_jd * 1.2, C['jade_glow'] * cr[..., None] * 0.72)


def _paint_celestial_robe(U, V, C):
    """Ivory celestial silk robe with real Lục Thanh Hà ink bamboo & mountain brushwork + gold borders."""
    bam = sample_sheet('bamboo', U, V, 1.5, 1.0)[..., 0:1]
    mtn = sample_sheet('mountain', U, V, 1.5, 1.0)[..., 0:1]
    front_u = ((U + 0.5) % 1.0) - 0.5
    img = C['ivory'] * (1 - 0.55 * bam) + C['ink'] * (0.55 * bam)
    img = img * (1 - 0.35 * mtn * (V < 0.45)[..., None]) + C['ink'] * (0.35 * mtn * (V < 0.45)[..., None])
    trim = (np.abs(front_u) < 0.020) | (np.abs(np.abs(front_u) - 0.13) < 0.011)
    return np.where(trim[..., None], C['gold'], img)


def _paint_lotus_petal(U, V, C):
    tip = np.clip((V - 0.70) / 0.25, 0, 1)[..., None]
    col = C['lotus'] * (1 - tip) + C['lotus_tip'] * tip
    vein = np.exp(-(((U - 0.5) / 0.028) ** 2)) * (V < 0.76)
    return col * (1 - 0.70 * vein[..., None]) + C['jade_glow'] * (0.70 * vein[..., None])


def _emit_lotus_petal(U, V, C):
    vein = np.exp(-(((U - 0.5) / 0.024) ** 2)) * (V < 0.74)
    return C['jade_glow'] * vein[..., None] * 0.60


def build(out_dir):
    b = Builder(COLORS, tex_size=TEX_SIZE)

    # 1. Tall slender celestial deity gown + layered folded drapery panels!
    b.lathe([(1.10, .86), (2.00, .58), (2.95, .40), (3.65, .36), (4.18, .44), (4.36, .18)], (0, 0),
            ['hips', 'spine', 'chest'], _paint_celestial_robe, nu=28, x_scale=1.12, y_scale=0.84, rough=0.82, tile=(256, 256))
    b.cloth_panel(3.60, 1.05, .36, .88, -32, 32, (0, -.04), ['hips', 'spine'], _paint_celestial_robe,
                  nu=12, nv=12, thick=.04, fold_amp=.04, fold_freq=4.0, tile=(160, 224))
    b.lotus_bud((0, -.36, 3.74), .18, .28, 'chest', 'gold', layers=1, rough=0.34, tile=(64, 64))
    b.ribbon([(0, -.38, 3.66), (0, -.44, 2.75), (0, -.52, 1.85)], [.10, .08, .02], .03, (0, -1, 0), ['chest', 'spine', 'hips'], 'gold', steps=5, nu=6, rough=0.36, metal=0.45, tile=(48, 128))

    # 2. TRUE 3D SCULPTED HALF-SERENE / HALF-ROTTED CELESTIAL FACE + wavy hair waterfall + branch crown & 5-petal blossoms!
    b.tube([(0, 0, 4.30, .13), (0, 0, 4.62, .12)], ['chest', 'neck', 'head'], 'skin', around=12, steps=3, rough=0.66, tile=(48, 48))
    b.sculpted_head((0, -.02, 4.82), (.26, .28, .33), 'head', _paint_half_rotted_face, emit=_emit_half_rotted_face, rough=0.58, tile=(256, 256))
    b.hair_bundle([(0, .20, 4.96), (0, .42, 4.05), (0, .54, 2.90), (0, .64, 1.55)],
                  [.12, .16, .16, .04], .06, (0, 1, 0), ['head', 'chest', 'spine', 'hips'], 'ivory_shade', count=7, spread=0.30, wave_amp=0.06, rough=0.84, tile=(96, 192))
    # Antique-gold lotus forehead ornament + slender dark branch crown + 5-petal blossoms
    b.ribbon([(0, -.22, 5.06), (0, -.22, 5.34), (0, -.20, 5.52)], [.12, .08, .01], .03, (0, -1, 0), 'head', 'gold', steps=4, nu=6, rough=0.32, metal=0.45, tile=(48, 64))
    b.mirror_add(b.tube, [(.14, -.02, 5.04, .052), (.36, .02, 5.38, .038), (.58, .06, 5.74, .016)], 'head', 'bark', around=8, steps=4, rough=0.78, tile=(48, 96))
    b.mirror_add(b.blossom_cluster, (.48, -.02, 5.58), .14, 'head', 'blossom', 'gold', rough=0.70, tile=(48, 48))

    # 3. Bright antique-gold celestial halo ring + spire (metal=0.42 so it gleams brightly in both viewer & game!)
    b.torus_arc((0, .38, 4.92), .88, .048, 0, 360, 'xz', 'halo', 'gold', nu=36, nv=8, rough=0.32, metal=0.42, tile=(160, 32))
    b.ribbon([(0, .38, 5.78), (0, .38, 6.08), (0, .38, 6.26)], [.08, .05, .01], .028, (0, -1, 0), 'halo', 'gold', steps=3, nu=6, rough=0.32, metal=0.42, tile=(32, 64))
    b.mirror_add(b.tube, [(.88, .38, 4.92, .024), (.88, .38, 4.25, .018)], 'halo', 'gold', around=6, steps=3, rough=0.32, metal=0.42, tile=(32, 64))

    # 4. SIX SLENDER ARMS WITH REAL 5-FINGER ARTICULATED BODHISATTVA MUDRA HANDS + soft draped silk ribbons!
    def six_arms():
        # Pair 1: Center chest mudra arms + hands
        b.tube([(.36, -.02, 4.12, .11), (.56, -.12, 3.45, .092), (.22, -.36, 3.30, .078)], ['arm.L', 'fore.L'], 'skin', around=10, steps=5, rough=0.64, tile=(64, 128))
        b.mudra_hand((.22, -.36, 3.30), (-1, -.3, .1), (0, 0, 1), .26, 'fore.L', 'skin', gesture='vitarka', rough=0.64, tile=(48, 48))
        # Pair 2: Upper raised mudra arms + vitarka mudra hands!
        b.tube([(.38, .08, 4.18, .10), (.96, .02, 4.04, .086), (1.36, -.10, 4.54, .070)], ['arm2.L', 'fore2.L'], 'skin', around=10, steps=5, rough=0.64, tile=(64, 128))
        b.mudra_hand((1.36, -.10, 4.54), (.2, -.3, 1), (0, -1, 0), .28, 'fore2.L', 'skin', gesture='vitarka', rough=0.64, tile=(48, 48))
        b.torus_arc((1.28, -.08, 4.44), .088, .022, 0, 360, 'xy', 'fore2.L', 'gold', nu=12, nv=6, rough=0.34, metal=0.45, tile=(32, 24))
        # Pair 3: Mid-level outstretched blessing arms + open palm hands!
        b.tube([(.38, .04, 3.92, .10), (1.12, -.04, 3.76, .082), (1.66, -.10, 3.78, .064)], 'arm3.L', 'skin', around=10, steps=5, rough=0.64, tile=(64, 128))
        b.mudra_hand((1.66, -.10, 3.78), (1, -.2, .1), (0, 0, 1), .28, 'arm3.L', 'skin', gesture='open', rough=0.64, tile=(48, 48))
        b.torus_arc((1.52, -.10, 3.77), .082, .020, 0, 360, 'yz', 'arm3.L', 'gold', nu=12, nv=6, rough=0.34, metal=0.45, tile=(32, 24))
        # Soft flowing celestial silk ribbon draping close along her silhouette
        b.ribbon([(.88, .06, 4.02), (1.18, .10, 3.12), (1.28, .14, 2.08), (1.18, .16, 1.12)],
                 [.13, .16, .14, .03], .032, (0, -1, 0), ['arm2.L', 'spine', 'hips'], 'ivory', steps=6, nu=8, rough=0.82, tile=(64, 160))
        b.tube([(.46, .16, 3.20, .11), (.82, .24, 2.15, .14), (1.18, .28, 1.15, .16), (1.42, .30, .45, .14)],
               ['spine', 'hips', 'root'], 'bark', around=8, steps=5, rough=0.82, tile=(64, 128))
    b.mirror_add(six_arms)

    # 5. Grand blooming white-and-jade lotus throne seated atop coiled gnarled dark roots!
    b.lathe([(0.0, 1.88), (.35, 1.70), (.78, 1.38), (1.15, .95)], (0, 0), 'root', 'bark_dark', nu=24, rough=0.86, tile=(160, 128))
    for tier, (r_in, r_out, z0, z1, n_pet) in enumerate([(.72, 1.56, .62, 1.58, 10), (.95, 1.92, .28, 1.18, 12)]):
        for i in range(n_pet):
            a = (i + tier * 0.5) * (2 * np.pi / n_pet)
            ca, sa = np.cos(a), np.sin(a)
            pts = [
                (ca * r_in, sa * r_in, z0),
                (ca * ((r_in + r_out) * .56), sa * ((r_in + r_out) * .56), z0 + (z1 - z0) * .45),
                (ca * r_out, sa * r_out, z1),
            ]
            b.ribbon(pts, [.26, .34, .035], .062, (ca, sa, -.25), 'root', _paint_lotus_petal, emit=_emit_lotus_petal, steps=4, nu=8, rough=0.64, tile=(96, 128))

    b.bake_and_save(NAME, out_dir, BONES, motion_module='motion_rooted', motion_style='wood_god',
                    clips=('Idle', 'Attack', 'Spell', 'Death'),
                    extra_rig={'game_clips': {'stand': 'Idle', 'attack': 'Attack', 'spell': 'Spell', 'death': 'Death'}})

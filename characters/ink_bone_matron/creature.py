"""Bone Matron (Cot Mau, 5.4m gliding boss). Polished v2: 3D sculpted half-skull face, multi-petal glowing lotus bud, grounded hair waterfall, sculpted ribs."""
import numpy as np
from meshkit import Builder, shape, sample_sheet

NAME = 'ink_bone_matron'
BUILD_MODE = 'mesh'
TRIANGLES = 30000
TEX_SIZE = 2048

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    ink='191b22', ink_mid='383c48',
    white='f0f0ec', white_shade='c8cbd0',
    skin='ece8e0',
    bone='eae4d6', bone_dark='989080',
    gold='d8b460', gold_dark='8a6929',
    jade_glow='7df5cc', lotus='f5faf4',
).items()}

BONES = [
    ('root', None, (0, 0, 0), (0, -.5, 0)),
    ('hips', 'root', (0, -.10, 2.00), (0, -.10, 2.75)),
    ('spine', 'hips', (0, -.10, 2.75), (0, -.10, 3.45)),
    ('chest', 'spine', (0, -.10, 3.45), (0, -.10, 4.18)),
    ('neck', 'chest', (0, -.10, 4.18), (0, -.10, 4.44)),
    ('head', 'neck', (0, -.10, 4.44), (0, -.10, 4.98)),
    ('hair_c', 'head', (0, .18, 4.66), (0, .72, 1.20)),
    ('arm.L', 'chest', (.40, -.10, 4.02), (.68, -.28, 3.38)),
    ('fore.L', 'arm.L', (.68, -.28, 3.38), (.22, -.66, 3.48)),
    ('tail1', 'hips', (0, -.05, 1.95), (0, .48, .75)),
    ('tail2', 'tail1', (0, .48, .75), (0, 1.55, .36)),
    ('tail3', 'tail2', (0, 1.55, .36), (.42, 2.65, .28)),
    ('tail4', 'tail3', (.42, 2.65, .28), (1.05, 3.45, .18)),
]


def _paint_half_skull_face(U, V, C):
    is_skull = U > 0.50
    img = np.where(is_skull[..., None], C['bone'], C['skin']).copy()
    ex = (U - .33)
    ey = (V - .53) + .16 * ex
    eye_b = np.clip((1.0 - np.hypot(ex / .105, ey / .030)) * 18, 0, 1)[..., None]
    img = img * (1 - eye_b) + C['ink'] * eye_b
    sx, sy = (U - .67), (V - .53)
    sock = np.clip((1.0 - np.hypot(sx / .12, sy / .082)) * 16, 0, 1)[..., None]
    jd = np.clip((1.0 - np.hypot(sx / .064, sy / .044)) * 18, 0, 1)[..., None]
    img = img * (1 - sock) + C['ink'] * sock
    img = img * (1 - jd) + C['jade_glow'] * jd
    nasal = np.clip((1.0 - np.hypot((U - .54) / .038, (V - .38) / .058)) * 16, 0, 1)[..., None]
    teeth = (np.abs(V - .25) < .040) & (U > .50) & (U < .75) & (np.sin(U * 95.0) > 0.1)
    img = img * (1 - nasal) + C['ink'] * nasal
    img = np.where(teeth[..., None], C['ink'], img)
    lip = np.exp(-(((V - .26) / .016) ** 2)) * ((U > .36) & (U <= .50))
    return img * (1 - .55 * lip[..., None]) + C['ink_mid'] * (.55 * lip[..., None])


def _emit_half_skull_face(U, V, C):
    sx, sy = (U - .67), (V - .53)
    jd = np.clip((1.0 - np.hypot(sx / .068, sy / .048)) * 18, 0, 1)[..., None]
    return C['jade_glow'] * jd * 1.25


def _paint_mourning_robe(U, V, C):
    mtn = sample_sheet('mountain', U, V, 1.2, 1.0)[..., 0:1]
    front_u = ((U + 0.5) % 1.0) - 0.5
    center = np.abs(front_u) < 0.15
    wash = np.clip((0.46 - V) / 0.28 + mtn[..., 0] * 0.35, 0, 1)[..., None]
    white_wash = C['white'] * (1 - 0.80 * wash) + C['ink'] * (0.80 * wash)
    return np.where(center[..., None], C['ink'], white_wash)


def _paint_sleeve_wash(U, V, C):
    mtn = sample_sheet('mountain', U, V, 1.0, 1.2)[..., 0:1]
    wash = np.clip((0.46 - V) / 0.28 + mtn[..., 0] * 0.40, 0, 1)[..., None]
    return C['white'] * (1 - 0.86 * wash) + C['ink'] * (0.86 * wash)


def build(out_dir):
    b = Builder(COLORS, tex_size=TEX_SIZE)

    # 1. Regal empress upper torso + parted ink-wash mourning skirts revealing skeletal serpent spine!
    b.lathe([(2.00, .48), (2.75, .38), (3.45, .40), (4.05, .48), (4.22, .18)], (0, -.10),
            ['hips', 'spine', 'chest'], _paint_mourning_robe, nu=28, x_scale=1.15, y_scale=0.82, rough=0.84, tile=(224, 224))
    b.ribbon([(0, -.44, 3.88), (0, -.46, 3.00), (0, -.48, 2.25)], [.12, .10, .03], .03, (0, -1, 0), ['chest', 'spine'], 'gold', steps=4, nu=6, rough=0.34, metal=0.45, tile=(48, 128))
    b.cloth_panel(2.30, .14, .46, 1.48, 22, 145, (0, -.06), ['hips', 'tail1'], _paint_sleeve_wash,
                  nu=12, nv=12, thick=.05, fold_amp=.06, fold_freq=4.0, tile=(160, 224))
    b.cloth_panel(2.30, .14, .46, 1.48, -145, -22, (0, -.06), ['hips', 'tail1'], _paint_sleeve_wash,
                  nu=12, nv=12, thick=.05, fold_amp=.06, fold_freq=4.0, tile=(160, 224))

    # 2. TRUE 3D SCULPTED HALF-BEAUTY / HALF-SKULL HEAD + towering bone-and-gold tiara + 7-lock GROUNDED hair waterfall!
    b.tube([(0, -.10, 4.16, .13), (0, -.10, 4.46, .12)], ['chest', 'neck', 'head'], 'skin', around=12, steps=3, rough=0.66, tile=(48, 48))
    b.sculpted_head((0, -.12, 4.68), (.27, .29, .34), 'head', _paint_half_skull_face, emit=_emit_half_skull_face, rough=0.56, tile=(256, 256))
    b.torus_arc((0, -.12, 4.98), .52, .055, -18, 198, 'xz', 'head', 'bone', nu=26, nv=8, rough=0.48, tile=(96, 32))
    b.tube([(0, -.18, 4.96, .085), (0, -.18, 5.42, .062), (0, -.16, 5.76, .022)], 'head', 'bone', around=10, steps=4, nodes=4, node_bulge=0.22, rough=0.46, tile=(48, 96))
    b.lotus_bud((0, -.28, 4.94), .16, .24, 'head', 'gold', layers=1, rough=0.34, tile=(48, 48))
    b.mirror_add(b.tube, [(.38, -.16, 4.96, .042), (.62, -.14, 5.26, .035), (.56, -.12, 5.56, .016)], 'head', 'bone', around=8, steps=4, rough=0.48, tile=(48, 80))
    b.mirror_add(b.tube, [(.54, -.16, 4.90, .018), (.56, -.16, 4.24, .014)], 'head', 'gold', around=6, steps=3, rough=0.34, metal=0.45, tile=(32, 64))
    # Weighted along head->chest->spine->hips->tail1 so hair drapes smoothly and NEVER lifts into the air!
    b.hair_bundle([(0, .18, 4.86), (0, .38, 3.85), (0, .54, 2.35), (0, .86, .85), (0, 1.48, .10)],
                  [.16, .22, .26, .28, .12], .07, (0, 1, 0), ['head', 'chest', 'spine', 'hips', 'tail1'],
                  'ink', count=7, spread=0.44, wave_amp=0.06, rough=0.84, tile=(128, 224))

    # 3. Sweeping funeral sleeves + articulated 5-finger hands cradling a REAL MULTI-PETAL GLOWING LOTUS BUD!
    def arms():
        b.tube([(.36, -.10, 4.02, .16), (.64, -.26, 3.38, .22), (.26, -.64, 3.46, .14)], ['chest', 'arm.L', 'fore.L'], _paint_sleeve_wash, around=12, steps=5, rough=0.84, tile=(128, 128))
        b.ribbon([(.62, -.24, 3.36), (.84, -.18, 2.38), (.96, -.08, 1.38), (.92, .02, .62)],
                 [.30, .44, .42, .16], .055, (1, -.2, 0), ['arm.L', 'chest'], _paint_sleeve_wash, steps=5, nu=8, rough=0.86, tile=(160, 192))
        b.mudra_hand((.26, -.64, 3.46), (-1, -.35, .15), (0, 0, 1), .26, 'fore.L', 'skin', gesture='open', rough=0.64, tile=(48, 48))
    b.mirror_add(arms)
    # Multi-layered blooming white-jade lotus bud cradled at chest (replaces smooth egg!)
    b.lotus_bud((0, -.76, 3.48), .28, .44, 'chest', 'lotus', emit='jade_glow', layers=2, rough=0.38, tile=(96, 128))

    # 4. Colossal bleached skeletal serpent spine + dorsal spinous processes + sculpted curved rib arches!
    spine_pts = [
        (0, -.12, 2.00, .38), (0, -.04, 1.38, .42), (0, .20, .78, .44), (0, .82, .44, .40),
        (.16, 1.68, .34, .34), (.52, 2.58, .26, .26), (1.02, 3.38, .18, .14), (1.42, 3.92, .10, .04),
    ]
    b.tube(spine_pts, ['hips', 'tail1', 'tail2', 'tail3', 'tail4'], 'bone', around=14, steps=8, nodes=14, node_bulge=0.26, rough=0.50, tile=(160, 256))
    for rx, ry, rz, rw, rbn in [
        (0, -.08, 1.72, .56, 'tail1'), (0, -.02, 1.32, .64, 'tail1'), (0, .14, .92, .68, 'tail1'),
        (0, .52, .56, .66, 'tail2'), (0, 1.06, .42, .62, 'tail2'), (.14, 1.62, .35, .54, 'tail2'),
        (.36, 2.18, .30, .46, 'tail3'), (.64, 2.74, .24, .36, 'tail3'), (.96, 3.24, .18, .26, 'tail4'),
    ]:
        # Dorsal vertebral spine fin
        b.tube([(rx, ry, rz + .24, .065), (rx, ry + .14, rz + .48, .016)], rbn, 'bone_dark', around=6, steps=3, rough=0.52, tile=(32, 48))
        for sgn in (-1, 1):
            b.tube([(rx, ry, rz + .10, .068), (rx + sgn * rw * .75, ry - .08, rz + .04, .058), (rx + sgn * rw, ry - .16, max(.06, rz - .22), .024)],
                   rbn, 'bone', around=8, steps=4, rough=0.48, tile=(48, 96))

    b.bake_and_save(NAME, out_dir, BONES, motion_module='motion_rooted', motion_style='bone_matron',
                    clips=('Idle', 'Walk', 'Attack', 'Spell', 'Death'),
                    extra_rig={'game_clips': {'stand': 'Idle', 'walk': 'Walk', 'attack': 'Attack', 'spell': 'Spell', 'death': 'Death'}})

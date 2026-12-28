"""Dark Root Demon Spider (Nhen Re, id 107). Polished v2: matte chitin with crisp razor-sharp demon-mask painting, 0 folded faces."""
import numpy as np
from meshkit import Builder, shape

NAME = 'ink_brood'
BUILD_MODE = 'mesh'
TRIANGLES = 7400
TEX_SIZE = 1024

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    ink='1f222a', ink_deep='12141a',
    bark='3a3d46',
    bone='f0efe6', bone_shade='c8c8be',
    jade='98cfb6', jade_glow='7df5cc',
).items()}

BONES = [
    ('root', None, (0, 0, 0), (0, -.20, 0)),
    ('hips', 'root', (0, -.05, .36), (0, -.22, .36)),
    ('head', 'hips', (0, -.22, .36), (0, -.48, .32)),
    ('abdomen', 'hips', (0, .02, .40), (0, .52, .50)),
    ('fang.L', 'head', (.09, -.46, .28), (.10, -.60, .14)),
    ('leg1.L', 'hips', (.18, -.28, .34), (.54, -.64, .76)),
    ('knee1.L', 'leg1.L', (.54, -.64, .76), (.78, -.82, .02)),
    ('leg2.L', 'hips', (.20, -.14, .36), (.66, -.26, .84)),
    ('knee2.L', 'leg2.L', (.66, -.26, .84), (.94, -.32, .02)),
    ('leg3.L', 'hips', (.20, .04, .36), (.66, .20, .82)),
    ('knee3.L', 'leg3.L', (.66, .20, .82), (.92, .30, .02)),
    ('leg4.L', 'hips', (.18, .20, .36), (.56, .58, .74)),
    ('knee4.L', 'leg4.L', (.56, .58, .74), (.78, .78, .02)),
]


def _paint_abdomen(U, V, C):
    """Razor-sharp high-contrast Chinese demon-mask ink pattern painted on matte dark chitin (matching brood.png!)."""
    img = np.broadcast_to(C['ink'], (*U.shape, 3)).copy()
    for u_c in (0.25, 0.75):
        du = ((U - u_c + 0.5) % 1.0) - 0.5
        dv = V - 0.64
        # Crisp fierce sweeping brows, curled cheek fangs, forehead flame crown, grinning jaws
        brow = (np.abs(dv - 0.11 + 0.36 * np.abs(du) - 0.032 * np.cos(du * 46.0)) < 0.022) & (np.abs(du) < 0.17)
        cheek = (np.abs(dv + 0.07 - 0.28 * np.abs(du) - 0.022 * np.sin(du * 38.0)) < 0.024) & (np.abs(du) < 0.16)
        snout = (np.hypot(du / 0.055, (dv + 0.02) / 0.045) < 1.0)
        crown = (np.hypot(du / 0.045, (dv - 0.20) / 0.055) < 1.0)
        teeth = (np.abs(dv + 0.14) < 0.020) & (np.abs(du) < 0.10) & (np.sin(du * 120.0) > -0.1)
        white_mask = (brow | cheek | snout | crown | teeth)
        img = np.where(white_mask[..., None], C['bone'], img)
        # Sharp glowing slanted jade demon eyes framed in pitch black
        for sgn in (-1.0, 1.0):
            ex = (du - sgn * 0.068) * sgn
            ey = (dv - 0.03) - 0.30 * ex
            e_rim = np.hypot(ex / 0.052, ey / 0.032) < 1.0
            e_jd = np.hypot(ex / 0.038, ey / 0.020) < 1.0
            img = np.where(e_rim[..., None], C['ink_deep'], img)
            img = np.where(e_jd[..., None], C['jade_glow'], img)
    return img


def _emit_abdomen(U, V, C):
    img = np.zeros((*U.shape, 3), np.float32)
    for u_c in (0.25, 0.75):
        du = ((U - u_c + 0.5) % 1.0) - 0.5
        dv = V - 0.64
        for sgn in (-1.0, 1.0):
            ex = (du - sgn * 0.068) * sgn
            ey = (dv - 0.03) - 0.30 * ex
            e_jd = np.hypot(ex / 0.040, ey / 0.022) < 1.0
            img = np.where(e_jd[..., None], C['jade_glow'] * 1.15, img)
    return img


def _paint_leg_root(U, V, C):
    t = np.clip((V - 0.72) / 0.18, 0, 1)[..., None]
    groove = 0.06 * np.sin(U * 26.0)[..., None]
    return np.clip((C['ink'] + groove) * (1 - t) + C['jade'] * t, 0, 1)


def build(out_dir):
    b = Builder(COLORS, tex_size=TEX_SIZE)

    # 1. Matte dark chitin abdomen (rough=0.78 -> zero specular washout!) + compact cephalothorax
    b.ellipsoid((0, .28, .54), (.46, .48, .42), 'abdomen', _paint_abdomen, emit=_emit_abdomen, nu=26, nv=16, rough=0.78, tile=(256, 256))
    b.ellipsoid((0, -.28, .36), (.24, .26, .20), ['hips', 'head'], 'ink_deep', nu=16, nv=10, rough=0.74, tile=(64, 64))

    def head_details():
        for ex, ey, ez, er in [(.055, -.51, .41, .036), (.115, -.47, .39, .030), (.045, -.49, .47, .026), (.110, -.44, .45, .022)]:
            b.ellipsoid((ex, ey, ez), (er, er, er), 'head', 'jade_glow', emit='jade_glow', nu=8, nv=6, rough=0.20, tile=(32, 32))
        b.tube([(.09, -.46, .28, .055), (.13, -.58, .22, .042), (.07, -.61, .11, .010)], 'fang.L', 'ink_deep', around=8, steps=4, rough=0.40, tile=(48, 64))
        b.tube([(.18, -.34, .42, .032), (.32, -.38, .46, .024), (.40, -.36, .38, .012)], 'head', 'bark', around=7, steps=3, rough=0.80, tile=(32, 48))
        b.tube([(.16, -.36, .34, .026), (.28, -.44, .34, .018), (.34, -.46, .26, .010)], 'head', 'bark', around=7, steps=3, rough=0.80, tile=(32, 48))
    b.mirror_add(head_details)

    leg_specs = [
        ('leg1.L', 'knee1.L', (.18, -.28, .34), (.54, -.64, .76), (.78, -.82, .02)),
        ('leg2.L', 'knee2.L', (.20, -.14, .36), (.66, -.26, .84), (.94, -.32, .02)),
        ('leg3.L', 'knee3.L', (.20, .04, .36), (.66, .20, .82), (.92, .30, .02)),
        ('leg4.L', 'knee4.L', (.18, .20, .36), (.56, .58, .74), (.78, .78, .02)),
    ]
    def spider_legs():
        for lb, kb, p0, p1, p2 in leg_specs:
            mid1 = ((p0[0] + p1[0]) * .5, (p0[1] + p1[1]) * .5, (p0[2] + p1[2]) * .5 + .06)
            mid2 = ((p1[0] + p2[0]) * .55 + p1[0] * .05, (p1[1] + p2[1]) * .55, (p1[2] + p2[2]) * .52 + .06)
            b.tube([(*p0, .062), (*mid1, .056), (*p1, .054)], lb, 'ink', around=10, steps=4, nodes=2, rough=0.58, tile=(48, 96))
            b.tube([(*p1, .052), (*mid2, .042), (*p2, .009)], kb, _paint_leg_root, around=10, steps=5, nodes=2, rough=0.50, tile=(64, 128))
    b.mirror_add(spider_legs)

    b.bake_and_save(NAME, out_dir, BONES, motion_module='motion_special', motion_style='spider',
                    clips=('Idle', 'Walk', 'Attack', 'Spell', 'Death'))

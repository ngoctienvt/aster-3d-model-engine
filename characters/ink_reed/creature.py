"""Reed Spirit Sprite (Tinh Co, id 117). Polished v2: lush continuous sculpted cloud-plume crest, layered curved leaf cloak."""
import numpy as np
from meshkit import Builder, shape

NAME = 'ink_reed'
BUILD_MODE = 'mesh'
TRIANGLES = 6200
TEX_SIZE = 1024

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    ink='191c20',
    plume='f5f4ee', plume_shade='d4d7d4',
    leaf_top='6d865d', leaf_mid='485d41', leaf_dark='293626',
    root='3a342a',
    jade_glow='7df5cc',
).items()}

BONES = [
    ('root', None, (0, 0, 0), (0, -.12, 0)),
    ('hips', 'root', (0, 0, .28), (0, 0, .42)),
    ('body', 'hips', (0, 0, .42), (0, 0, .60)),
    ('head', 'body', (0, 0, .60), (0, 0, .82)),
    ('plume', 'head', (0, 0, .80), (0, .18, 1.30)),
    ('arm.L', 'body', (.12, 0, .54), (.24, -.04, .36)),
    ('leg.L', 'hips', (.07, 0, .26), (.07, -.02, .02)),
]


def _paint_plume(U, V, C):
    base = np.clip((0.20 - V) / 0.20, 0, 1)[..., None]
    streak = 0.05 * np.sin(U * 38.0)[..., None]
    return np.clip(C['plume'] * (1 - 0.22 * base) + C['plume_shade'] * (0.22 * base) - streak, 0, 1)


def _paint_leaf(U, V, C):
    midrib = np.exp(-(((U - 0.5) / 0.04) ** 2))[..., None]
    tip = np.clip((0.30 - V) / 0.30, 0, 1)[..., None]
    col = C['leaf_top'] * (1 - tip) + C['leaf_dark'] * tip
    return col * (1 - 0.30 * midrib) + C['ink'] * (0.30 * midrib)


def build(out_dir):
    b = Builder(COLORS, tex_size=TEX_SIZE)

    # 1. Pitch-black round faceless head + two bright glowing jade dot eyes
    b.ellipsoid((0, 0, .68), (.135, .135, .135), 'head', 'ink', nu=18, nv=12, rough=0.72, tile=(64, 64))
    b.mirror_add(b.ellipsoid, (.048, -.126, .690), (.024, .018, .026), 'head', 'jade_glow', emit='jade_glow', nu=8, nv=6, rough=0.20, tile=(32, 32))

    # 2. LUSH CONTINUOUS SCULPTED REED PLUME CREST (smooth organic swept plume tubes, ZERO boxy breaks!)
    b.tube([(0, 0, .77, .12), (0, .02, .94, .19), (0, .08, 1.12, .20), (0, .20, 1.24, .14), (0, .36, 1.28, .03)],
           ['head', 'plume'], _paint_plume, around=14, steps=6, flat=1.1, flat_axis=(1, 0, 0), rough=0.88, tile=(96, 160))
    b.tube([(0, -.04, .80, .10), (0, -.06, .98, .14), (0, .04, 1.16, .13), (0, .22, 1.26, .03)],
           ['head', 'plume'], _paint_plume, around=12, steps=5, rough=0.88, tile=(96, 160))
    b.mirror_add(b.tube, [(.06, 0, .79, .09), (.16, .05, .96, .13), (.24, .14, 1.12, .10), (.30, .26, 1.16, .025)],
                 ['head', 'plume'], _paint_plume, around=12, steps=5, rough=0.88, tile=(80, 128))
    b.mirror_add(b.tube, [(.08, .02, .77, .07), (.19, .04, .86, .09), (.29, .08, .92, .06), (.35, .12, .90, .018)],
                 ['head', 'plume'], _paint_plume, around=10, steps=4, rough=0.88, tile=(80, 128))

    # 3. Layered individual overlapping curved pointed leaves forming the cloak (2 lush tiers + inner stem!)
    b.lathe([(.18, .15), (.40, .14), (.56, .09)], (0, 0), ['hips', 'body'], 'leaf_dark', nu=16, rough=0.86, tile=(64, 64))
    for tier, (n_leaves, z_top, z_bot, r_mid, w_mid, col) in enumerate([
        (7, .58, .28, .22, .10, _paint_leaf),
        (8, .44, .12, .26, .11, 'leaf_dark'),
    ]):
        for i in range(n_leaves):
            a = (i + tier * 0.5) * 2.0 * np.pi / n_leaves
            ca, sa = np.cos(a), np.sin(a)
            pts = [
                (ca * .08, sa * .08, z_top),
                (ca * r_mid, sa * r_mid, (z_top + z_bot) * 0.54),
                (ca * (r_mid * 1.12), sa * (r_mid * 1.12), z_bot),
            ]
            b.ribbon(pts, [.04, w_mid, .008], .018, (ca, sa, 0), ['hips', 'body'], col, steps=4, nu=6, rough=0.82, tile=(64, 96))

    # 4. Tiny dark twig arms & root feet
    b.mirror_add(b.tube, [(.12, 0, .52, .024), (.20, -.02, .42, .018), (.26, -.04, .34, .008)], 'arm.L', 'root', around=8, steps=3, rough=0.78, tile=(32, 48))
    b.mirror_add(b.tube, [(.07, 0, .24, .028), (.07, 0, .06, .024), (.07, -.08, .018, .014)], 'leg.L', 'root', around=8, steps=3, rough=0.78, tile=(32, 48))

    b.bake_and_save(NAME, out_dir, BONES, motion_module='motion_special', motion_style='sprite',
                    clips=('Idle', 'Walk', 'Attack', 'Spell', 'Death'))

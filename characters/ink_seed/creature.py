"""Demon Lotus Root Bud (Hat / Nu, id 126 & 190). Polished v2: double-layered cupped veined lotus petals, 0 open edges."""
import numpy as np
from meshkit import Builder, shape

NAME = 'ink_seed'
BUILD_MODE = 'mesh'
TRIANGLES = 5400
TEX_SIZE = 1024

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    white='eeeee8', ink='22252d', ink_deep='14161b',
    bark='3a3c42', bark_dark='222429',
    jade_glow='7df5cc', jade='58c29e',
).items()}

BONES = [
    ('root', None, (0, 0, 0), (0, -.15, 0)),
    ('hips', 'root', (0, 0, .24), (0, 0, .42)),
    ('stem', 'hips', (0, 0, .42), (0, 0, .82)),
    ('core', 'stem', (0, 0, .74), (0, 0, .94)),
    ('petal1', 'stem', (0, -.16, .34), (0, -.26, .92)),
    ('petal2', 'stem', (.14, -.08, .34), (.22, -.13, .92)),
    ('petal3', 'stem', (.14, .08, .34), (.22, .13, .92)),
    ('petal4', 'stem', (0, .16, .34), (0, .26, .92)),
    ('petal5', 'stem', (-.14, .08, .34), (-.22, .13, .92)),
    ('petal6', 'stem', (-.14, -.08, .34), (-.22, -.13, .92)),
]


def _paint_petal(U, V, C):
    t = np.clip((V - 0.30) / 0.48, 0, 1)[..., None]
    col = C['white'] * (1 - t) + C['ink'] * t
    v1 = np.exp(-(((U - 0.5) / 0.024) ** 2)) * (V > 0.14) * (V < 0.86)
    v2 = np.exp(-(((np.abs(U - 0.5) - 0.18 * V) / 0.018) ** 2)) * (V > 0.28) * (V < 0.80)
    vein = np.maximum(v1, v2 * 0.7)[..., None]
    return col * (1 - 0.70 * vein) + C['jade'] * (0.70 * vein)


def _emit_petal(U, V, C):
    v1 = np.exp(-(((U - 0.5) / 0.020) ** 2)) * (V > 0.18) * (V < 0.82)
    return C['jade_glow'] * v1[..., None] * 0.50


def build(out_dir):
    b = Builder(COLORS, tex_size=TEX_SIZE)

    b.lathe([(0.0, .34), (.14, .24), (.28, .20), (.38, .22)], (0, 0), ['root', 'hips'], 'bark_dark', nu=18, rough=0.86, tile=(96, 96))
    for i in range(6):
        a = i * np.pi / 3.0
        ca, sa = np.cos(a), np.sin(a)
        ca2, sa2 = np.cos(a + 0.45), np.sin(a + 0.45)
        b.tube([
            (ca * .14, sa * .14, .34, .062),
            (ca2 * .26, sa2 * .26, .20, .054),
            (ca2 * .38, sa2 * .38, .05, .040),
            (ca2 * .44, sa2 * .44, .01, .016),
        ], ['root', 'hips'], 'bark', around=8, steps=4, rough=0.84, tile=(64, 96))

    b.ellipsoid((0, 0, .82), (.13, .13, .16), 'core', 'jade_glow', emit='jade_glow', nu=14, nv=10, rough=0.18, tile=(64, 64))

    for i in range(6):
        a = -np.pi / 2.0 + i * (np.pi / 3.0)
        ca, sa = np.cos(a), np.sin(a)
        r_off = 0.032 if (i % 2 == 1) else 0.0
        pts = [
            (ca * (.16 + r_off), sa * (.16 + r_off), .32),
            (ca * (.35 + r_off), sa * (.35 + r_off), .52),
            (ca * (.31 + r_off), sa * (.31 + r_off), .76),
            (ca * (.14 + r_off), sa * (.14 + r_off), .96),
            (ca * (.08 + r_off), sa * (.08 + r_off), 1.03),
        ]
        b.ribbon(pts, [.12, .22, .18, .06, .006], .038, (ca, sa, 0), f'petal{i + 1}',
                 _paint_petal, emit=_emit_petal, steps=5, nu=8, rough=0.66, tile=(128, 160))

    b.bake_and_save(NAME, out_dir, BONES, motion_module='motion_rooted', motion_style='seed',
                    clips=('Idle', 'Attack', 'Spell', 'Death'),
                    extra_rig={'game_clips': {'stand': 'Idle', 'attack': 'Attack', 'spell': 'Spell', 'death': 'Death'}})

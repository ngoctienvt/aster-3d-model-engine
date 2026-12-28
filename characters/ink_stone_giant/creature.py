"""Root-Bound Temple Stone Giant (Thach Nhan, id 512, Elite). Polished v2: beveled carved granite monoliths, sculpted colossal fist, mossy joints."""
import numpy as np
from meshkit import Builder, shape, _norm, _rot_matrix, _smooth_normals
from treekit import grooved

NAME = 'ink_stone_giant'
BUILD_MODE = 'mesh'
TRIANGLES = 20000
TEX_SIZE = 2048

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    stone='aba69b', stone_light='c6c1b6', stone_dark='6a665e', stone_deep='3c3a35',
    moss='586b40', moss_dark='3a482a',
    bark='544638', bark_dark='332a21',
    gold='d0ae5c', gold_dark='82662b',
    jade_glow='7df5cc',
).items()}

BONES = [
    ('root', None, (0, 0, 0), (0, -.30, 0)),
    ('hips', 'root', (0, 0, 1.56), (0, 0, 1.88)),
    ('spine', 'hips', (0, 0, 1.88), (0, 0, 2.38)),
    ('chest', 'spine', (0, 0, 2.38), (0, 0, 3.05)),
    ('neck', 'chest', (0, -.04, 3.05), (0, -.06, 3.22)),
    ('head', 'neck', (0, -.06, 3.22), (0, -.08, 3.55)),
    ('arm.L', 'chest', (.78, 0, 2.86), (1.02, 0, 2.24)),
    ('fore.L', 'arm.L', (1.02, 0, 2.24), (1.08, -.06, 1.68)),
    ('hand.L', 'fore.L', (1.08, -.06, 1.68), (1.08, -.10, 1.44)),
    ('arm.R', 'chest', (-.88, 0, 2.94), (-1.24, -.04, 2.18)),
    ('fore.R', 'arm.R', (-1.24, -.04, 2.18), (-1.38, -.12, 1.24)),
    ('hand.R', 'fore.R', (-1.38, -.12, 1.24), (-1.38, -.18, .82)),
    ('thigh.L', 'hips', (.38, 0, 1.50), (.42, 0, .86)),
    ('shin.L', 'thigh.L', (.42, 0, .86), (.44, 0, .18)),
    ('foot.L', 'shin.L', (.44, 0, .18), (.44, -.26, .06)),
    ('robe_f', 'hips', (0, -.34, 1.56), (0, -.42, .68)),
]


def _stone(carved=False, moss=.0):
    """Granite in broad planes. `carved` puts one key-fret panel on the front face, `moss` is how far it creeps down."""
    def paint(U, V, C):
        wash = .5 + .5 * np.sin(6 * np.pi * U + 3 * np.sin(5 * V))
        img = C['stone'] * (1 - .30 * wash[..., None]) + C['stone_light'] * .30 * wash[..., None]
        low = np.clip((.30 - V) / .30, 0, 1)[..., None]
        img = img * (1 - .45 * low) + C['stone_dark'] * .45 * low
        if carved:                                           # The front of a block is U = .75.
            x, y = np.abs(U - .75) / .085, np.abs(V - .52) / .20
            box = np.maximum(x, y)
            fret = ((np.abs(box - .92) < .08) | ((np.abs(box - .52) < .08) & ~((U > .75) & (V > .52) & (y < .3))) | ((box < .16)))
            img = np.where((fret & (y < 1.05))[..., None], C['stone_dark'] * .82, img)
        if moss:
            edge = 1 - moss * (.62 + .30 * np.sin(6 * np.pi * U + 1) * np.sin(10 * np.pi * U + 2))
            img = np.where((V > edge)[..., None], C['moss'], img)
            img = np.where((V > edge + .06)[..., None] & (np.sin(6 * np.pi * U + 2.2) * np.sin(16 * V + 1) > .25)[..., None], C['moss_dark'], img)
        return img
    return paint


def _paint_stone_head(U, V, C):
    img = np.broadcast_to(C['stone'], (*U.shape, 3)).copy()
    brow = (np.abs(V - .575 - .34 * np.abs(U - .5)) < .034) & (np.abs(U - .5) < .34)
    jaw = (np.abs(V - .27 + .30 * np.abs(U - .5)) < .022) & (np.abs(U - .5) < .17)
    rune = (np.abs(U - 0.5) < 0.022) & (V > 0.68) & (V < 0.88)
    img = np.where((brow | jaw | rune)[..., None], C['stone_deep'], img)
    for sgn in (-1.0, 1.0):
        ex = (U - (.5 + sgn * .19)) * sgn
        ey = (V - .52)
        e_ink = np.clip((1.0 - np.hypot(ex / .12, ey / .06)) * 18, 0, 1)[..., None]
        e_jd = np.clip((1.0 - np.hypot(ex / .085, ey / .036)) * 18, 0, 1)[..., None]
        img = img * (1 - e_ink) + C['stone_deep'] * e_ink
        img = img * (1 - e_jd) + C['jade_glow'] * e_jd
    return img


def _emit_stone_head(U, V, C):
    img = np.zeros((*U.shape, 3), np.float32)
    for sgn in (-1.0, 1.0):
        ex = (U - (.5 + sgn * .19)) * sgn
        ey = (V - .52)
        e_jd = np.clip((1.0 - np.hypot(ex / .088, ey / .040)) * 18, 0, 1)[..., None]
        img = np.maximum(img, C['jade_glow'] * e_jd * 1.2)
    return img


def _paint_gold_seal_band(U, V, C):
    rune = (np.sin(U * 60.0) > 0.35) & (np.abs(V - 0.5) < 0.24)
    return np.where(rune[..., None], C['gold_dark'], C['gold'])


def block(b, centre, size, bones, paint, rot=(0, 0, 0), top=1., low=1., bevel=.20, seed=1, tile=(128, 128)):
    """Chiselled block that may taper; its light follows the real faces, so planes stay crisp."""
    before = len(b.parts)
    b.beveled_stone((0, 0, 0), size, (0, 0, 0), bones, paint, bevel=bevel, rock_rough=.035, seed=seed, tile=tile)
    part = b.parts[before]
    v = part['v'].astype(np.float64)
    k = v[:, 2:] / size[2] + .5
    v[:, :2] *= low + (top - low) * k
    v = v @ _rot_matrix(rot).T + centre
    n = _smooth_normals(v, part['f'])
    if ((v - centre) * n).sum() < 0:
        n = -n
    part['v'], part['n'] = v.astype(np.float32), n.astype(np.float32)


def fist(b, centre, size, bone, side, seed):
    """Closed fist: palm block, four finger blocks in front with gaps, one thumb."""
    c, s = np.asarray(centre), size
    block(b, c, (.86 * s, .80 * s, .74 * s), bone, _stone(True), seed=seed, tile=(160, 160))
    for k in range(4):
        x = (-.33 + .22 * k) * s
        block(b, c + (x, -.34 * s, -.22 * s), (.205 * s, .36 * s, .44 * s), bone, _stone(), seed=seed + k, tile=(64, 64))
        block(b, c + (x, -.12 * s, -.44 * s), (.200 * s, .44 * s, .24 * s), bone, 'stone_dark', seed=seed + k, tile=(48, 48))
    block(b, c + (-side * .42 * s, -.34 * s, .02 * s), (.24 * s, .42 * s, .30 * s), bone, _stone(), rot=(0, 0, side * 18), seed=seed + 5, tile=(64, 64))


def build(out_dir):
    b = Builder(COLORS, tex_size=TEX_SIZE)
    root = lambda pts, bones, n=8: grooved(b, pts, bones, _root, n, 4, 3, 2.6, .16, tile=(96, 200))

    # Broad chest over a narrow root-bound waist.
    block(b, (0, .02, 2.70), (1.62, 1.04, .92), ['spine', 'chest'], _stone(), top=1.04, low=.70, seed=1, tile=(256, 224))
    block(b, (0, -.42, 2.74), (.78, .30, .56), 'chest', _stone(True), top=1., low=.86, seed=2, tile=(224, 192))
    b.mirror_add(block, b, (.30, -.40, 2.32), (.46, .26, .34), 'spine', _stone(), rot=(0, 14, 0), seed=3, tile=(96, 96))
    block(b, (0, 0, 2.08), (.92, .70, .56), ['hips', 'spine'], _stone(), seed=4, tile=(128, 128))
    for z, tilt, r in ((1.96, .06, .56), (1.84, -.07, .60), (1.74, .04, .57)):
        ring = [(r * np.sin(a), -r * .84 * np.cos(a), z + tilt * np.sin(a + z * 9), .078) for a in np.linspace(0, 2 * np.pi, 13)]
        root(ring, 'hips')
    glow = [(.60 * np.sin(a), -.54 * np.cos(a) - .04, 1.93 - .14 * np.sin(a), .046) for a in np.linspace(-1.5, 1.6, 9)]
    grooved(b, glow, 'hips', 'jade_glow', 8, 4, 3, 1, .05, emit='jade_glow', rough=.3, tile=(48, 48))

    # War skirt: long carved front tablet, side slabs, dark cloth between.
    b.lathe([(.86, .62), (1.30, .55), (1.78, .46)], (0, .02), ['hips'], 'moss_dark', nu=20, x_scale=1.1, y_scale=.86, rough=.92, tile=(64, 64))
    block(b, (0, -.52, 1.20), (.46, .15, 1.08), ['hips', 'robe_f'], _stone(True), rot=(-5, 0, 0), top=.82, low=1.05, seed=5, tile=(160, 256))
    block(b, (0, .52, 1.22), (.56, .15, 1.00), 'hips', _stone(True), rot=(5, 0, 0), seed=6, tile=(128, 192))
    b.mirror_add(block, b, (.48, -.36, 1.30), (.42, .16, .82), ['hips', 'thigh.L'], _stone(), rot=(-6, -14, 30), top=.8, low=1.05, seed=7, tile=(128, 160))
    b.mirror_add(block, b, (.62, .16, 1.32), (.20, .60, .76), ['hips', 'thigh.L'], _stone(), rot=(0, -14, 0), top=.8, low=1.05, seed=8, tile=(128, 160))

    # Guardian head, forward and above the collar so the high camera still finds the face.
    block(b, (0, .02, 3.18), (.62, .56, .26), ['chest', 'neck'], 'stone_deep', seed=9, tile=(48, 48))
    b.sculpted_head((0, -.24, 3.42), (.27, .28, .28), 'head', _paint_stone_head, emit=_emit_stone_head, rough=.8, tile=(224, 224))
    block(b, (0, -.20, 3.68), (.42, .46, .16), 'head', _stone(True), seed=10, tile=(96, 96))
    block(b, (0, -.22, 3.80), (.20, .34, .18), 'head', _stone(), seed=11, tile=(64, 64))
    b.mirror_add(block, b, (.26, -.18, 3.42), (.11, .24, .34), 'head', _stone(), seed=12, tile=(64, 64))

    # Right side (-X): shoulder boulder, pillar arm with two gold seals and the great fist.
    block(b, (-1.02, .02, 3.12), (1.06, 1.16, .82), ['chest', 'arm.R'], _stone(True, moss=.34), rot=(0, 16, 0), top=.90, low=1.04, seed=13, tile=(256, 224))
    block(b, (-1.16, 0, 2.74), (.92, .98, .34), 'arm.R', _stone(), rot=(0, 14, 0), seed=14, tile=(128, 96))
    block(b, (-1.16, -.02, 2.36), (.62, .64, .66), 'arm.R', _stone(), seed=15, tile=(128, 128))
    block(b, (-1.34, -.08, 1.72), (.94, .92, 1.04), 'fore.R', _stone(), top=.88, low=1.06, seed=16, tile=(192, 192))
    for z, r in ((2.04, .50), (1.46, .55)):
        b.torus_arc((-1.33, -.08, z), r, .085, 0, 360, 'xy', 'fore.R', _paint_gold_seal_band, nu=26, nv=8, rough=.38, metal=.55, tile=(160, 40))
    fist(b, (-1.40, -.16, .92), 1.0, 'hand.R', -1, 20)
    root([(-.40, -.42, 2.98, .07), (-.80, -.62, 3.16, .10), (-1.30, -.60, 2.92, .10), (-1.62, -.30, 2.50, .08), (-1.60, .06, 2.16, .02)], ['chest', 'arm.R'])
    root([(-.42, .34, 3.10, .07), (-.92, .46, 3.52, .10), (-1.42, .10, 3.36, .09), (-1.66, -.18, 2.86, .07), (-1.56, -.44, 2.36, .02)], ['chest', 'arm.R'])
    grooved(b, [(-1.16 + .44 * np.sin(a), -.02 - .44 * np.cos(a), 2.42 + .10 * np.sin(a), .05) for a in np.linspace(0, 2 * np.pi, 11)], 'arm.R', 'jade_glow', 8, 3, 3, 1, .05, emit='jade_glow', rough=.3, tile=(48, 48))

    # Left side (+X) is small on purpose.
    block(b, (.88, 0, 3.00), (.70, .84, .56), ['chest', 'arm.L'], _stone(True, moss=.30), rot=(0, -20, 0), low=1.08, top=.86, seed=30, tile=(160, 160))
    block(b, (.98, 0, 2.52), (.36, .38, .56), 'arm.L', _stone(), seed=31, tile=(96, 96))
    block(b, (1.08, -.04, 1.98), (.44, .46, .66), 'fore.L', _stone(True), top=1.08, low=.84, seed=32, tile=(128, 128))
    fist(b, (1.09, -.10, 1.54), .42, 'hand.L', 1, 33)

    def legs():
        block(b, (.42, 0, 1.18), (.54, .58, .66), 'thigh.L', _stone(), seed=40, tile=(96, 96))
        ring = [(.42 + .30 * np.sin(a), -.32 * np.cos(a), .84 + .04 * np.sin(a), .048) for a in np.linspace(0, 2 * np.pi, 11)]
        grooved(b, ring, ['thigh.L', 'shin.L'], 'jade_glow', 8, 3, 3, 1, .05, emit='jade_glow', rough=.3, tile=(48, 48))
        block(b, (.45, 0, .50), (.62, .66, .66), 'shin.L', _stone(True, moss=.16), top=1.06, low=.90, seed=41, tile=(160, 160))
        block(b, (.45, -.14, .13), (.66, .92, .27), 'foot.L', _stone(moss=.10), top=.88, low=1.05, seed=42, tile=(128, 96))
    b.mirror_add(legs)

    b.bake_and_save(NAME, out_dir, BONES, motion_module='motion_humanoid', motion_style='giant',
                    clips=('Idle', 'Walk', 'Attack', 'Spell', 'Death'))


def _root(U, V, C):
    grain = (np.sin(U * 25 + 9 * V) > .55)[..., None]
    return np.where(grain, C['bark_dark'], C['bark'])

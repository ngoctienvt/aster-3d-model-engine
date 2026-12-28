"""Ten-Thousand-Year Tree Yao, true form (6 m rooted boss): a leaning ink pine with one vertical jade eye in the trunk.

Approved picture: art/ink/library/creature/tree-king-t1.png. Front is -Y. Twisted strands run from the roots to the crown;
the same strand function shapes the bark and paints it, so drawn grooves always sit in real grooves.
"""
import numpy as np
from meshkit import Builder, shape
from treekit import ball, bark as _bark, crack as _crack, foliage, grooved, heading, tuft_paint

NAME = 'ink_tree_eye'
BUILD_MODE = 'mesh'
TRIANGLES = 60000
TEX_SIZE = 2048

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    ink='1b1c22', bark='42434b', bark_pale='6a6a70', dead='d9d5cc', dead_dark='948f88',
    jade='8fdcc0', jade_glow='7df5cc', jade_deep='2f8f78', leaf='2f5a50', leaf_dark='1b3833', leaf_pale='5d8f7c',
).items()}

STRANDS, TWIST = 9, 3.2
EYE = np.array([-.04, -.52, 2.42])
EYE_R, EYE_H = .52, .84
TRUNK = [(0, .10, -.15, 1.78), (.06, .02, .45, 1.34), (.02, -.02, 1.15, 1.04), (-.10, .02, 1.85, .94), (-.10, .16, 2.60, .90),
         (.16, .48, 3.40, .72), (.36, .95, 4.10, .55), (.14, 1.42, 4.68, .40), (-.22, 1.72, 5.10, .24)]
TENTACLES = [(46, .92), (-50, .88), (92, 1.08), (-97, 1.12), (147, .96), (-150, 1.04)]     # degrees from the front, size
# Foliage: branch start on the trunk, pad centre, pad width. All sit beside or behind the eye.
PADS = [((-.05, 1.50, 4.80), (-.55, 2.00, 5.55), 1.85), ((.34, 1.00, 4.15), (2.25, 1.10, 4.75), 1.42),
        ((.02, .40, 3.25), (-2.45, .90, 4.00), 1.38), ((.20, .70, 3.70), (1.75, 2.50, 3.70), 1.20)]


def tentacle_path(deg, size):
    """Root whip: leaves the trunk low, touches the ground, rears up and curls outwards at the tip."""
    out = heading(deg)
    knots = [(.75, .60, .46), (1.55, .26, .44), (2.20, .46, .39), (2.62, 1.15, .31), (2.60, 1.90, .22), (2.92, 2.50, .12), (3.45, 2.62, .015)]
    return [(*(out * r)[:2], z * size, w * size) for r, z, w in knots]


def _tentacle_bones():
    rows = []
    for i, (deg, size) in enumerate(TENTACLES, 1):
        p = [np.array(k[:3]) for k in tentacle_path(deg, size)]
        rows += [(f'whip{i}a', 'root', tuple(p[1]), tuple(p[3])), (f'whip{i}b', f'whip{i}a', tuple(p[3]), tuple(p[4])),
                 (f'whip{i}c', f'whip{i}b', tuple(p[4]), tuple(p[6]))]
    return rows


BONES = [
    ('root', None, (0, 0, 0), (0, -.5, 0)),
    ('hips', 'root', (0, .02, .60), (-.05, .05, 1.75)),
    ('trunk', 'hips', (-.05, .05, 1.75), (.12, .42, 3.20)),
    ('crown', 'trunk', (.12, .42, 3.20), (-.22, 1.62, 5.02)),
    ('eyeball', 'trunk', tuple(EYE), tuple(EYE + (0, -.4, 0))),
    ('cover.L', 'trunk', (0, 0, 0), (0, 0, 1)),            # Both covers turn around the eye axis; set below.
    ('cover.R', 'trunk', (0, 0, 0), (0, 0, 1)),
    *[(f'pad{i}', 'crown' if i != 3 else 'trunk', a, c) for i, (a, c, _) in enumerate(PADS, 1)],
    *_tentacle_bones(),
]
# Names ending in .L are mirrored by the builder, so the covers use plain names.
BONES = [(n.replace('cover.L', 'cover_l').replace('cover.R', 'cover_r'), p, *((tuple(EYE), tuple(EYE + (0, 0, .5))) if n.startswith('cover') else (a, b)))
         for n, p, a, b in BONES]


TRUNK_PALE = [(1, .0, .62), (5, .30, 1.02), (7, .0, .42)]
TRUNK_CRACK = [(0, .08, .50), (3, .18, .70), (6, .10, .55), (8, .35, .80), (4, .02, .34)]


def trunk_paint(U, V, C):
    glow = _crack(U, V, STRANDS, TWIST, TRUNK_CRACK)
    return _bark(U, V, C, STRANDS, TWIST, TRUNK_PALE) * (1 - glow) + C['jade_glow'] * glow


def trunk_emit(U, V, C):
    return C['jade_glow'] * _crack(U, V, STRANDS, TWIST, TRUNK_CRACK) * .75


def root_paint(U, V, C):
    return _bark(U, V, C, 5, 1.4, [(2, -.2, .75)])


def branch_paint(U, V, C):
    return _bark(U, V, C, 4, 1.0, [])


def whip_paint(U, V, C):
    glow = _crack(U, V, 5, 1.6, [(1, .05, .72), (4, .25, .80)])
    img = _bark(U, V, C, 5, 1.6, [(3, .28, 1.3)])
    tip = np.clip((V - .74) / .20, 0, 1)[..., None]
    return (img * (1 - tip) + C['dead'] * tip) * (1 - glow) + C['jade_glow'] * glow


def whip_emit(U, V, C):
    return C['jade_glow'] * _crack(U, V, 5, 1.6, [(1, .05, .72), (4, .25, .80)]) * .75


def _eye_parts(U, V):
    a, z = (U - .5) * 2 * np.pi, (V - .5) * 2
    slit = np.abs(a) / np.maximum(.20 * (1 - np.abs(z / .80) ** 1.7), .001)
    r = np.hypot(a / 1.05, z / .95)
    vein = np.abs(np.sin(6 * np.arctan2(z, a) + 7 * r + 1.6 * np.sin(9 * r)))
    return slit, r, vein


def eye_paint(U, V, C):
    slit, r, vein = _eye_parts(U, V)
    k = np.clip(r, 0, 1)[..., None]
    img = C['jade_glow'] * (1 - k) + C['jade_deep'] * k
    img = np.where((vein < .13)[..., None], img * .55 + .45, img)
    img = np.where((slit < 1.35)[..., None], C['jade_deep'], img)
    return np.where((slit < 1)[..., None], C['ink'] * .5, img)


def eye_emit(U, V, C):
    slit, r, _ = _eye_parts(U, V)
    return C['jade_glow'] * (np.clip(1.1 - .8 * r, .15, 1) * (slit > 1.35))[..., None] * .8


def lid_paint(U, V, C):
    grain = (np.sin(U * 46 + 2.5 * np.sin(V * 9)) > .72)[..., None]
    img = np.where(grain, C['dead_dark'], C['dead'])
    return np.where((U < .05)[..., None], C['ink'], img)


def build(out_dir):
    b = Builder(COLORS, tex_size=TEX_SIZE)
    grooved(b, TRUNK, ['hips', 'trunk', 'crown'], trunk_paint, 108, 11, STRANDS, TWIST, .20, flare=.22, emit=trunk_emit, tile=(760, 980))

    # The eye, two wooden covers around the same axis and thick folds that frame it.
    ball(b, EYE, (EYE_R, EYE_R, EYE_H), 'eyeball', eye_paint, 41, 25, span=(-np.pi, np.pi), emit=eye_emit, rough=.24, tile=(560, 420))
    for bone, sgn in (('cover_l', 1), ('cover_r', -1)):
        ball(b, EYE, (EYE_R * 1.07, EYE_R * 1.07, EYE_H * 1.05), bone, lid_paint, 14, 21, span=(sgn * .72, sgn * 2.35), rough=.8, tile=(160, 256))
        x0, y0, z0 = EYE
        fold = [(x0 + sgn * .30, .10, z0 + 1.75, .04), (x0 + sgn * .10, -.40, z0 + 1.18, .13), (x0 + sgn * .40, -.72, z0 + .66, .19), (x0 + sgn * .62, -.80, z0 + .04, .24),
                (x0 + sgn * .42, -.92, z0 - .66, .22), (x0 + sgn * .24, -1.10, z0 - 1.26, .24), (x0 + sgn * .62, -1.42, z0 - 1.92, .24),
                (x0 + sgn * .80, -2.10, z0 - 2.30, .15), (x0 + sgn * .55, -2.75, z0 - 2.46, .02)]
        grooved(b, fold, ['trunk', 'hips'], fold_paint, 20, 5, 4, 1.2, .18, tile=(256, 560))
    for x, y, z, tilt in [(.72, -.40, 3.12, 20), (-.86, -.42, 1.75, -18), (.88, -.50, 1.55, 24), (-.76, -.14, 3.15, -24)]:
        ball(b, (x, y, z), (.20, .17, .10), 'trunk' if z > 1.8 else 'hips', knot_paint, 15, 9, rough=.8, tile=(96, 96))

    # Ground roots between the whips.
    rng = np.random.default_rng(7)
    for deg in (12, -14, 64, -68, 118, -122, 172, -176, 40, -96):
        way, bend = heading(deg), heading(deg + 90) * rng.uniform(-.32, .32)
        far = rng.uniform(2.3, 2.9)
        path = [(way * .62 + (0, 0, .62)), way * 1.20 + bend * .5 + (0, 0, .24), way * 1.85 + bend * 1.2 + (0, 0, .16), way * far + bend * .3 + (0, 0, -.06)]
        grooved(b, [(*p, r) for p, r in zip(path, (.36, .30, .20, .03))], 'root', root_paint, 14, 5, 5, 1.4, .18, tile=(224, 384))
    for i, (deg, size) in enumerate(TENTACLES, 1):
        grooved(b, tentacle_path(deg, size), [f'whip{i}a', f'whip{i}b', f'whip{i}c'], whip_paint, 18, 5, 5, 1.6, .16, emit=whip_emit, tile=(256, 512))

    for i, (start, centre, width) in enumerate(PADS, 1):
        a, c = np.array(start), np.array(centre)
        mid = a * .45 + c * .55 + (0, .06, -.30)
        for dx, dy, r in ((0, 0, .17), (.42, .10, .10), (-.42, -.06, .10)):
            end = c + np.array([dx * width, dy * width, -.02])
            grooved(b, [(*a, r), (*(mid * .7 + a * .3), r * .92), (*(mid * .6 + end * .4), r * .7), (*end, r * .3)], [f'pad{i}'], branch_paint, 10, 4, 4, 1., .14, tile=(128, 224))
        foliage(b, centre, width, f'pad{i}', 20 + i, needle_paint)

    b.bake_and_save(NAME, out_dir, BONES, motion_module='motion_tree', clips=('Idle', 'Attack', 'Spell', 'Death'),
                    extra_rig={'whips': [deg for deg, _ in TENTACLES],
                               'game_clips': {'stand': 'Idle', 'attack': 'Attack', 'spell': 'Spell', 'death': 'Death'}})


def fold_paint(U, V, C):
    return _bark(U, V, C, 4, 1.2, [(n, .04, .74 + .07 * (n % 3)) for n in range(4)])


needle_paint = tuft_paint('leaf_dark', 'leaf', 'leaf_pale')


def knot_paint(U, V, C):
    line = np.abs(V - .52 - .05 * np.cos((U - .5) * 6)) < .055
    return np.where(line[..., None], C['ink'], C['dead_dark'] * .4 + C['dead'] * .6)

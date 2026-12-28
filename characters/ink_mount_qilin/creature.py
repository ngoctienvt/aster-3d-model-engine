"""Ink Qilin Mount (Mac Ky Lan, mount_7000050).

Majestic xianxia ink-wash equine-cervid spirit steed with branching antique-gold antlers,
billowing ink-indigo cloud mane & lion-tuft tail, dark-teal & gold brocade riding saddlecloth,
celadon-jade spirit meridians, and antique-bronze cloven hooves.
Numbers read off design.jpg (580 px = 1 m, total height ~1.42 m, saddle back at z = 0.80 m).
"""
import numpy as np
from field import tube, ball, blend, carve, mirror, turn_x, step, stroke

NAME = 'ink_mount_qilin'
TRIANGLES = 10000
TEX_SIZE = 1024

BOUNDS = ((0, -.82, -.01), (.38, .86, 1.46))
JAW_OPEN = 5.
JAW = (0, -.54, 1.00)
LIP = 1.006
LEG_X = .102

CLIPS = ('Idle', 'Walk', 'Run')
GAME_CLIPS = {'stand': 'Idle', 'walk': 'Walk'}
SPRINGS = ('ear.L', 'ear.R')
EMIT = ('jade_glow',)
ROUGH = {
    'slate': .70, 'mist': .84, 'ivory': .88, 'ink': .86, 'mane': .88,
    'saddle': .72, 'gold': .34, 'gold_dark': .40, 'hoof': .34, 'antler': .38,
    'jade': .52, 'jade_glow': .26, 'nose': .32, 'mouth': .45, 'tongue': .35, 'tooth': .24,
}

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    slate='626a75', mist='adb4bc', ivory='e8e5de', ink='2d333e', mane='373e4b',
    saddle='2b4e4b', gold='caa456', gold_dark='7c612c', hoof='5c4932', antler='a88c52',
    jade='9edbc4', jade_glow='aef5da',
    nose='242830', mouth='5c2d38', tongue='b86878', tooth='f2efe6', line='1c2028',
).items()}

GUM = [(0, -.55, .992, .034), (0, -.63, .994, .026), (0, -.70, .996, .019)]
INNER = [(.078, -.48, 1.13, .015), (.115, -.46, 1.16, .010), (.148, -.44, 1.18, .004)]


def torso(P):
    """Broad athletic equine-qilin torso with proud arched neck and saddle-ready level back."""
    body = tube(P, [
        (0, -.37, .64, .165),
        (0, -.18, .64, .160),
        (0,  .03, .65, .154),
        (0,  .22, .66, .160),
        (0,  .35, .63, .146),
    ], 1.12, (0, 0, 1))
    neck = tube(P, [
        (0, -.35, .66, .148),
        (0, -.41, .81, .128),
        (0, -.45, .96, .108),
        (0, -.49, 1.09, .094),
    ], 1.15, (1, 0, 0))
    # Sculpted low-profile brocade saddlecloth hugging the level back smoothly.
    saddle = tube(P, [
        (0, -.15, .68, .172),
        (0,  .02, .67, .168),
        (0,  .19, .68, .168),
    ], 1.04, (0, 0, 1))
    saddle = carve(saddle, .49 - P[:, 2], .012)
    # Sculpted antique-bronze chest collar + jade medallion integrated cleanly onto chest.
    collar = tube(P, [
        (.13, -.28, .69, .032),
        (.10, -.42, .61, .034),
        (0.0, -.50, .55, .036),
    ])
    medallion = ball(P, (0, -.515, .52), (.042, .026, .044))
    d = blend(body, neck, .055)
    d = blend(d, saddle, .016)
    return blend(d, blend(collar, medallion, .012), .016)


def mane(P):
    """Billowing ink-indigo cloud mane cascading down the arched neck and pale ivory chest ruff."""
    crest = tube(P, [
        (0, -.46, 1.17, .062),
        (0, -.37, 1.09, .082),
        (0, -.27, .98, .092),
        (0, -.18, .86, .086),
        (0, -.11, .76, .048),
    ], 1.35, (1, 0, 0))
    lock1 = tube(P, [
        (.05, -.40, 1.07, .048),
        (.10, -.30, .99, .056),
        (.12, -.18, .92, .044),
        (.08, -.08, .86, .016),
    ], 1.25, (.4, 1, 0))
    lock2 = tube(P, [
        (.05, -.36, .93, .050),
        (.09, -.24, .85, .054),
        (.08, -.12, .79, .034),
    ], 1.20, (.4, 1, 0))
    chest_ruff = tube(P, [
        (0, -.47, .93, .068),
        (0, -.50, .74, .092),
        (0, -.47, .54, .076),
        (0, -.41, .38, .026),
    ], 1.20, (0, -1, .2))
    return blend(blend(crest, blend(lock1, lock2, .024), .024), chest_ruff, .024)


def upper(P):
    """Noble dragon-deer cranium and slender sculpted muzzle."""
    d = ball(P, (0, -.53, 1.08), (.092, .122, .092))
    d = blend(d, ball(P, (.052, -.56, 1.045), (.052, .064, .046)), .025)
    snout = tube(P, [
        (0, -.58, 1.045, .062),
        (0, -.67, 1.028, .044),
        (0, -.75, 1.020, .032),
    ], 1.05)
    snout = carve(snout, P[:, 2] - LIP, .008)
    return blend(d, snout, .032)


def jaw_rest(P):
    return carve(tube(P, GUM), LIP - .002 - P[:, 2], .007)


def jaw(P):
    return jaw_rest(turn_x(P, JAW, -JAW_OPEN))


def ears(P):
    d = tube(P, [
        (.066, -.48, 1.12, .042),
        (.114, -.46, 1.16, .032),
        (.162, -.44, 1.195, .007),
    ], 1.55, (.2, -1, .15))
    return carve(d, tube(P, INNER, 1.35, (.2, -1, .15)), .005)


def hoof(P, x, y):
    h = tube(P, [(x, y, .088, .046), (x, y - .014, .044, .050), (x, y - .022, .005, .056)])
    tuft = tube(P, [(x, y + .018, .170, .044), (x, y + .044, .108, .040), (x, y + .058, .068, .016)])
    return np.maximum(blend(h, tuft, .018), -P[:, 2])


def front_leg(P):
    d = tube(P, [
        (.100, -.35, .60, .090),
        (.104, -.36, .40, .066),
        (.104, -.36, .22, .048),
        (.104, -.37, .08, .044),
    ])
    return blend(d, hoof(P, .104, -.37), .024)


def hind_leg(P):
    d = tube(P, [
        (.098, .29, .60, .108),
        (.106, .24, .41, .078),
        (.108, .35, .24, .052),
        (.106, .33, .08, .044),
    ])
    return blend(d, hoof(P, .106, .33), .024)


def tail(P):
    """Billowing lion-cloud ink tail arching gracefully back and curving down in wisps."""
    t0 = tube(P, [
        (0, .37, .64, .066),
        (0, .49, .78, .104),
        (0, .62, .90, .128),
        (0, .72, .80, .108),
        (0, .75, .62, .078),
        (0, .69, .46, .034),
    ], 1.25, (1, 0, 0))
    curl = tube(P, [
        (0, .54, .88, .086),
        (0, .62, 1.02, .064),
        (0, .68, 1.09, .018),
    ], 1.20, (1, 0, 0))
    return blend(t0, curl, .026)


NOSE = ((0, -.758, 1.024), (.020, .014, .014))


def nose(P):
    return ball(P, *NOSE)


def tongue(P):
    return tube(turn_x(P, JAW, -JAW_OPEN), [(0, -.56, .996, .014), (0, -.63, .998, .012), (0, -.68, .996, .009)], 2.0, (0, 0, 1))


FANGS = []

# Branching antique-gold deer-dragon antlers + sleek ink chin beard (no floating belly tassels!).
PARTS = [
    dict(line=[(.052, -.51, 1.15, .022), (.092, -.46, 1.24, .019), (.138, -.38, 1.34, .015), (.158, -.31, 1.42, .005)],
         colours=('gold_dark', 'antler'), bones=('head',), rough=.38, rings=4, steps=6),
    dict(line=[(.080, -.48, 1.21, .015), (.124, -.53, 1.26, .011), (.146, -.56, 1.30, .004)],
         colours=('gold_dark', 'antler'), bones=('head',), rough=.38, rings=3, steps=4),
    dict(line=[(.118, -.42, 1.29, .014), (.166, -.41, 1.35, .010), (.196, -.38, 1.39, .004)],
         colours=('gold_dark', 'antler'), bones=('head',), rough=.38, rings=3, steps=4),
    dict(line=[(0.0, -.68, .97, .020), (0.0, -.70, .90, .016), (0.0, -.68, .82, .011), (0.0, -.69, .76, .004)],
         colours=('ink', 'mane'), bones=('jaw',), rough=.85, rings=0, steps=5),
]


def shape(P):
    d = blend(torso(P), front_leg(P), .045)
    d = blend(d, hind_leg(P), .045)
    d = blend(d, tail(P), .032)
    d = blend(d, mane(P), .020)
    head = blend(upper(P), ears(P), .016)
    d = blend(d, head, .020)
    d = blend(d, jaw(P), .010)
    return np.maximum(blend(d, tongue(P), .004), -P[:, 2])


def owners(P):
    return np.stack([torso(P), front_leg(P), hind_leg(P), tail(P), mane(P), mane(P), upper(P), ears(P), upper(P), jaw(P)]).argmin(0)


REACH = [
    ['hips', 'chest', 'neck', 'neck2'],
    ['chest', 'arm', 'fore', 'hand'],
    ['hips', 'thigh', 'shin', 'hock', 'foot'],
    ['hips', 'tail1', 'tail2', 'tail3', 'tail4'],
    ['head', 'neck', 'neck2', 'chest'],
    ['chest', 'neck'],
    ['head'],
    ['head', 'ear'],
    ['head'],
    ['jaw'],
]

EYE = dict(
    centre=(.064, -.620, 1.078), out=(.58, -.80, .08), wide=.030, tall=.018, lift=.0015,
    lid='slate', pupil=.46, emit=True,
    iris=((.10, .42, .32), (.48, .96, .78), (.22, .72, .56)),
    glint=(.92, 1.0, .96),
)


def mix(c, name, amount):
    return c + (COLORS[name] - c) * np.clip(amount, 0, 1)[:, None]


def paint(P):
    P = mirror(P)
    x, y, z = P.T
    o = owners(P)
    c = np.repeat(COLORS['mist'][None], len(P), 0)

    # Shanshui ink-slate upper hide & shoulders blending down to mist grey and pale ivory belly/legs!
    c = mix(c, 'slate', step(0, z - (.56 + .04 * np.cos(y * 5)), .065) * (o == 0))
    c = mix(c, 'ivory', step(0, .52 - z + .04 * np.cos(y * 6), .045) * (o == 0))
    c = mix(c, 'slate', step(0, z - .44, .055) * ((o == 1) | (o == 2)))
    c = mix(c, 'ivory', step(0, .34 - z, .050) * ((o == 1) | (o == 2)))

    # Antique-bronze cloven hooves at Z < 0.092.
    c = mix(c, 'hoof', step(0, .092 - z, .008) * ((o == 1) | (o == 2)))

    # Ornate dark-teal & refined antique-gold brocade riding saddlecloth (crisp double border + thin gold cloud scroll!).
    in_saddle = (o == 0) & (y > -.18) & (y < .22) & (z > .50)
    outer_border = in_saddle & ((np.abs(y - .02) > .172) | (z < .532))
    inner_border = in_saddle & (
        ((np.abs(y - .02) > .142) & (np.abs(y - .02) < .154)) |
        ((z > .548) & (z < .560) & (np.abs(y - .02) < .154))
    )
    wave_scroll = in_saddle & (np.abs((z - .65) - .032 * np.sin((y - .02) * 26)) < .009) & (np.abs(y - .02) < .14)
    c = mix(c, 'saddle', in_saddle * 1.0)
    c = mix(c, 'gold', np.maximum(outer_border, np.maximum(inner_border * .85, wave_scroll * .88)))

    # Continuous antique-bronze chest breastplate collar & hanging jade medallion across BOTH torso & chest ruff!
    med_d = np.hypot(x, np.hypot(y + .515, z - .52))
    col_d = np.abs(z - (.525 + .62 * np.maximum(0.0, y + .50)))
    on_chest = (o == 0) | (o == 4)
    c = mix(c, 'gold', step(0, .028 - col_d, .005) * on_chest * (y < -.16) * (y > -.56) * (z > .48) * (z < .74))
    c = mix(c, 'jade', step(0, .048 - med_d, .004) * on_chest)

    # Delicate glowing celadon-jade spiritual meridian lines on shoulder & flank!
    sh_merid = stroke(y, z, [(-.36, .53, .008), (-.30, .60, .010), (-.24, .67, .007)])
    fl_merid = stroke(y, z, [(.25, .53, .008), (.31, .59, .010), (.35, .65, .007)])
    c = mix(c, 'jade_glow', step(0, .002 - sh_merid, .002) * (o == 0) * (x > .09))
    c = mix(c, 'jade_glow', step(0, .002 - fl_merid, .002) * (o == 0) * (x > .09))

    # Billowing ink-indigo mane on neck crest, pale ivory chest ruff below throat.
    c = mix(c, 'mane', ((o == 4) & (y > -.42)) * 1.0)
    c = mix(c, 'ivory', ((o == 4) & (y <= -.42)) * 1.0)
    c = mix(c, 'mist', ((o == 4) & (y > -.16) & (z > .84)) * .55)

    # Tail: deep ink-indigo base -> soft mist grey body -> delicate celadon-jade mist ONLY at very outer tip!
    c = mix(c, 'mane', (o == 3) * 1.0)
    c = mix(c, 'mist', step(0, (y - .66) + np.maximum(0, z - .92) * .4 + np.maximum(0, .62 - z) * .5, .050) * (o == 3))
    c = mix(c, 'jade', step(0, (y - .74) + np.maximum(0, z - 1.00) * .6 + np.maximum(0, .52 - z) * .6, .030) * (o == 3) * .65)

    # Head & face: mist-ivory muzzle & cheeks, dark ink forehead crown, delicate jade brow flame!
    c = mix(c, 'ivory', step(0, -.58 - y, .030) * (o == 6))
    c = mix(c, 'ink', step(0, z - 1.11, .018) * (o == 6))
    brow = stroke(x, z - 1.115, [(.016, -.016, .005), (.038, .004, .006), (.060, .020, .004)])
    c = mix(c, 'jade_glow', step(0, .002 - brow, .0015) * (o == 6) * (y < -.50))
    c = mix(c, 'ink', step(0, x - .125, .012) * (o == 7))

    # Mouth, tongue, nose
    q = turn_x(P, JAW, -JAW_OPEN)
    c = mix(c, 'mouth', ((o == 6) & (tube(P, GUM) < -.004) & (z < LIP + .004)) * 1.)
    c = mix(c, 'mouth', ((o == 9) & (q[:, 2] > LIP - .0045)) * 1.)
    c = mix(c, 'tongue', step(0, .001 - tongue(P)))
    c = mix(c, 'nose', step(0, .0015 - nose(P)))
    return c


BONES = [
    ('root', None, (0, 0, 0), (0, -.15, 0)),
    ('hips', 'root', (0, .28, .63), (0, .02, .64)),
    ('chest', 'hips', (0, .02, .64), (0, -.35, .65)),
    ('neck', 'chest', (0, -.35, .65), (0, -.43, .87)),
    ('neck2', 'neck', (0, -.43, .87), (0, -.49, 1.07)),
    ('head', 'neck2', (0, -.49, 1.07), (0, -.72, 1.03)),
    ('jaw', 'head', JAW, (0, -.70, .96)),
    ('ear.L', 'head', (.070, -.48, 1.12), (.160, -.44, 1.19)),
    ('tail1', 'hips', (0, .37, .64), (0, .50, .78)),
    ('tail2', 'tail1', (0, .50, .78), (0, .62, .90)),
    ('tail3', 'tail2', (0, .62, .90), (0, .74, .74)),
    ('tail4', 'tail3', (0, .74, .74), (0, .69, .48)),
    ('arm.L', 'chest', (.100, -.35, .60), (.104, -.36, .38)),
    ('fore.L', 'arm.L', (.104, -.36, .38), (.104, -.37, .14)),
    ('hand.L', 'fore.L', (.104, -.37, .14), (.104, -.40, .03)),
    ('thigh.L', 'hips', (.098, .29, .60), (.106, .24, .39)),
    ('shin.L', 'thigh.L', (.106, .24, .39), (.108, .35, .22)),
    ('hock.L', 'shin.L', (.108, .35, .22), (.106, .33, .10)),
    ('foot.L', 'hock.L', (.106, .33, .10), (.106, .29, .03)),
]

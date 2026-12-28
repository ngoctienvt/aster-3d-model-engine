"""Dark Wood demon wolf (Thanh Moc Lam pack beast). Seamless SDF matching wolf-v3.png with centered jade horn."""
import numpy as np
from field import tube, ball, blend, carve, mirror, turn_x, step, stroke

NAME = 'ink_wolf'
TRIANGLES = 5000
TEX_SIZE = 1024
PX = 575.
SIDE_CX = 686.
FLOOR = 808.


def at(dx, px, py, *r):
    return (dx / PX, (px - SIDE_CX) / PX, (FLOOR - py) / PX, *(v / PX for v in r))


def row(*pts):
    return [at(*p) for p in pts]


BOUNDS = ((0, -.82, -.01), (.30, .86, 1.32))
JAW_OPEN = 16.
JAW = at(0, 326, 366)
LIP = at(0, 0, 366)[2]
LEG_X = 44 / PX

CLIPS = ('Idle', 'Walk', 'Run', 'Bite', 'Howl', 'Death', 'Hurt')
GAME_CLIPS = {'stand': 'Idle', 'walk': 'Run', 'attack': 'Bite', 'spell': 'Howl', 'death': 'Death'}
SPRINGS = ('ear.L', 'ear.R')
EMIT = ('jade_glow',)
ROUGH = {'body': .86, 'mane': .88, 'cream': .86, 'horn': .34, 'horn_dark': .40,
         'jade_glow': .28, 'flame': .72, 'nose': .32, 'mouth': .42, 'tongue': .30, 'tooth': .22, 'claw': .34}

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    body='38363e', mane='585662', cream='e2dedc',
    jade_glow='7df0cb', horn='9de6cc', horn_dark='4d8274', flame='8ca89d',
    nose='1b1c22', mouth='6e2c3e', tongue='cf6d7e', tooth='f8f6ef', claw='1b1d24', line='181a22',
).items()}

GUM = row((0, 328, 370, 22), (0, 292, 375, 16), (0, 264, 380, 12))
INNER = row((27, 316, 276, 10), (35, 326, 244, 7.5), (41, 336, 218, 3.0))


def upper(P):
    d = ball(P, at(0, 336, 322), (48 / PX, 54 / PX, 50 / PX))
    d = blend(d, ball(P, at(28, 318, 340), (26 / PX, 32 / PX, 24 / PX)), .032)
    snout = tube(P, row((0, 305, 346, 30), (0, 278, 358, 23), (0, 256, 367, 17)), 1.05)
    snout = carve(snout, P[:, 2] - LIP, .009)
    return blend(d, snout, .038)


def jaw_rest(P):
    return carve(tube(P, GUM), LIP - .002 - P[:, 2], .008)


def jaw(P):
    return jaw_rest(turn_x(P, JAW, -JAW_OPEN))


def ears(P):
    d = tube(P, row((28, 332, 282, 24), (38, 340, 240, 17), (43, 350, 200, 4.2)), 1.55, (.25, -1, .08))
    return carve(d, tube(P, INNER, 1.35, (.25, -1, .08)), .005)


def ruff(P):
    """Crisp swept moon-white chest ruff (no buried tips)."""
    d = ball(P, at(0, 412, 416), (50 / PX, 48 / PX, 62 / PX))
    rows = [
        ((0, 382, 392, 28), (0, 376, 444, 22), (0, 394, 488, 7.0)),
        ((22, 396, 404, 22), (32, 408, 452, 16), (36, 434, 490, 7.0)),
    ]
    for r in rows:
        d = blend(d, tube(P, row(*r), 1.25, (0, 1, .2)), .010)
    return d


def mane(P):
    """Sleek swept-back cloud-curl flame mane (narrow from front, solid genus-0, zero tunnels, faithful to wolf-v3.png)."""
    base = tube(P, row((0, 368, 286, 36), (0, 434, 260, 44), (0, 506, 272, 44), (0, 574, 308, 38), (0, 620, 348, 28)), 1.15)
    locks = [
        # 1. Top crown crest wave sweeping up & back
        ([(0, 380, 242, 30), (0, 444, 172, 34), (0, 514, 152, 28), (0, 566, 170, 16)], 1.25, (1, 0, 0)),
        # 2. Upper mid wave
        ([(10, 424, 258, 30), (14, 500, 212, 32), (14, 576, 204, 26), (12, 628, 228, 14)], 1.25, (1, 0, 0)),
        # 3. Rear sweeping lower wave
        ([(12, 492, 312, 30), (16, 568, 290, 30), (14, 636, 292, 22), (10, 678, 314, 14)], 1.25, (1, 0, 0)),
        # 4. Sleek cheek/neck plume framing the face (kept narrow so ears & brow dominate from front!)
        ([(24, 386, 306, 24), (32, 458, 296, 26), (30, 530, 308, 22), (22, 582, 330, 14)], 1.25, (.9, -.2, .1)),
    ]
    d = base
    for pts, flat, face in locks:
        d = blend(d, tube(P, row(*pts), flat, face), .024)
    return d


def spine_scales(P):
    """Overlapping dark dorsal scale ridge rooted deep into the back (zero tunnels)."""
    d = tube(P, row((0, 626, 384, 30), (0, 706, 376, 30), (0, 785, 378, 28), (0, 850, 396, 24)), 1.25)
    for i in range(4):
        t = i / 3.0
        px = 656 + t * 172
        py = 356 - 8 * np.sin(np.pi * t)
        d = blend(d, tube(P, row((0, px - 6, py + 24, 18), (0, px + 8, py - 2, 14), (0, px + 18, py - 8, 8)), 1.25, (1, 0, 0)), .018)
    return d


def torso(P):
    d = tube(P, row(
        (0, 448, 430, 68),
        (0, 545, 444, 62),
        (0, 645, 434, 50),
        (0, 735, 424, 48),
        (0, 825, 422, 58),
        (0, 872, 438, 44),
    ))
    neck = tube(P, row((0, 440, 412, 58), (0, 385, 365, 52), (0, 348, 336, 46)))
    return blend(d, neck, .042)


def foot(P, dx, px):
    d = ball(P, at(dx, px, 790), (24 / PX, 34 / PX, 17 / PX))
    for k, out in ((-1, 4), (0, -5), (1, 4)):
        d = blend(d, ball(P, at(dx + k * 13, px - 26 + out, 795), (10 / PX, 17 / PX, 11 / PX)), .008)
    return np.maximum(d, -P[:, 2])


def front_leg(P):
    d = tube(P, row((44, 466, 468, 40), (46, 462, 575, 28), (46, 466, 685, 21), (46, 466, 770, 19)))
    tuft = tube(P, row((46, 480, 744, 15), (46, 498, 720, 14), (48, 500, 688, 7.0)), 1.3, (1, 0, 0))
    d = blend(d, tuft, .012)
    return blend(d, foot(P, 46, 448), .024)


def hind_leg(P):
    d = tube(P, row((44, 810, 456, 54), (48, 795, 558, 40), (50, 855, 648, 24), (48, 845, 766, 19)))
    tuft = tube(P, row((48, 860, 742, 15), (48, 878, 716, 14), (50, 880, 684, 7.0)), 1.3, (1, 0, 0))
    d = blend(d, tuft, .012)
    return blend(d, foot(P, 48, 822), .024)


def tail(P):
    """Two thick solid cloud-curl tails (solid merge at root, zero loop tunnels)."""
    t1 = tube(P, row(
        (16, 870, 430, 32),
        (32, 945, 476, 38),
        (42, 1018, 550, 42),
        (46, 1072, 594, 38),
        (44, 1094, 556, 30),
    ), 1.15)
    t2 = tube(P, row(
        (24, 922, 460, 28),
        (38, 998, 480, 32),
        (44, 1066, 466, 28),
        (44, 1094, 436, 20),
    ), 1.15)
    return blend(t1, t2, .022)


NOSE = (at(0, 255, 367), (13 / PX, 10 / PX, 9 / PX))


def nose(P):
    return ball(P, *NOSE)


def tongue(P):
    return tube(turn_x(P, JAW, -JAW_OPEN), row((0, 315, 378, 10), (0, 288, 382, 9), (0, 270, 384, 6)), 2.0, (0, 0, 1))


FANGS = [
    (at(13, 274, 372), at(13.5, 272, 389), 4.0 / PX, 'head'),
    (at(9, 280, 380), at(9, 279, 366), 3.2 / PX, 'jaw'),
]

PARTS = [
    dict(line=row((0, 304, 288, 12), (0, 294, 252, 10), (0, 294, 214, 8), (0, 308, 184, 3.0)),
         colours=('horn_dark', 'horn'), bones=('head',), rough=.34, rings=4, steps=6),
]
for own, leg, end in (('hand', 46, 448), ('foot', 48, 822)):
    PARTS += [dict(line=row((leg + k * 13, end - 34 + out, 795, 4.5), (leg + k * 14, end - 44 + out, 800, 3.5), (leg + k * 14, end - 50 + out, 806, 1.2)),
                   colours=('claw', 'claw'), bones=(own,), rough=.32, rings=0) for k, out in ((-1, 4), (0, -5), (1, 4))]


def shape(P):
    d = blend(torso(P), front_leg(P), .036)
    d = blend(d, hind_leg(P), .036)
    d = blend(d, tail(P), .028)
    d = blend(d, mane(P), .016)
    d = blend(d, spine_scales(P), .012)
    d = blend(d, ruff(P), .014)
    head = blend(upper(P), ears(P), .016)
    d = blend(d, head, .016)
    d = blend(d, jaw(P), .010)
    return np.maximum(blend(d, tongue(P), .004), -P[:, 2])


def owners(P):
    return np.stack([torso(P), front_leg(P), hind_leg(P), tail(P), mane(P), ruff(P), upper(P), ears(P), spine_scales(P), jaw(P)]).argmin(0)


REACH = [
    ['hips', 'chest', 'neck'],
    ['chest', 'arm', 'fore', 'hand'],
    ['hips', 'thigh', 'shin', 'hock', 'foot'],
    ['hips', 'tail1', 'tail2', 'tail3', 'tail4'],
    ['chest', 'neck', 'head'],
    ['chest', 'neck'],
    ['head'],
    ['head', 'ear'],
    ['hips', 'chest'],
    ['jaw'],
]

EYE = dict(
    centre=at(34.5, 290.5, 322.5), out=(.54, -.84, .06), wide=.034, tall=.021, lift=.0018,
    lid='body', pupil=.46, emit=True,
    iris=((.15, .42, .35), (.55, .98, .82), (.30, .78, .64)),
    glint=(.90, 1.0, .96),
)


def mix(c, name, amount):
    return c + (COLORS[name] - c) * np.clip(amount, 0, 1)[:, None]


def paint(P):
    P = mirror(P)
    dx, px, py = P[:, 0] * PX, P[:, 1] * PX + SIDE_CX, FLOOR - P[:, 2] * PX
    o = owners(P)
    c = np.repeat(COLORS['body'][None], len(P), 0)

    belly_line = 470 + 24 * np.sin((px - 500) / 140.)
    c = mix(c, 'cream', step(0, py - belly_line, 2.5) * (o == 0))
    leg_cap_f = 505 + 24 * np.sin((px - 455) * .08)
    leg_cap_h = 535 + 26 * np.sin((px - 810) * .07)
    c = mix(c, 'cream', step(0, py - leg_cap_f, 2.5) * (o == 1))
    c = mix(c, 'cream', step(0, py - leg_cap_h, 2.5) * (o == 2))
    c = mix(c, 'flame', ((o == 1) & (px > 474) & (py > 680) & (py < 762)) * 1.)
    c = mix(c, 'flame', ((o == 2) & (px > 854) & (py > 678) & (py < 760)) * 1.)

    c = mix(c, 'mane', ((o == 4) | (o == 8)) * 1.)
    # Tail: upper curl slate mane, lower underside deep charcoal body (matches wolf-v3.png shading!)
    c = mix(c, 'mane', (o == 3) * step(0, 520 - py, 14.))
    c = mix(c, 'cream', ((o == 5) | (o == 9)) * 1.)

    c = mix(c, 'cream', step(0, py - (348 + .32 * (px - 290)), 2.0) * (o == 6))
    inner = tube(P, [(a, b + .005, h, r + .002) for a, b, h, r in INNER], 1.45, (.25, -1, .08))
    c = mix(c, 'cream', step(0, -inner) * (o == 7) * (px < 346))

    rune_d = stroke(dx / PX, (py - 298) / PX, [(0, -.022, .0035), (.007, -.004, .006), (0, .016, .005), (0, .026, .0025)])
    c = mix(c, 'jade_glow', step(0, .002 - rune_d, .0015) * (o == 6) * (px < 328))

    flank_pts = [((p_x - SIDE_CX) / PX, (FLOOR - p_y) / PX, r / PX) for p_x, p_y, r in
                 [(575, 434, 4.5), (635, 444, 5.2), (705, 422, 5.6), (765, 405, 5.2), (820, 422, 4.2), (848, 444, 2.5)]]
    merid = stroke((px - SIDE_CX) / PX, (FLOOR - py) / PX, flank_pts)
    c = mix(c, 'jade_glow', step(0, .002 - merid, .0015) * ((o == 0) | (o == 2)) * (dx > 20))

    q = turn_x(P, JAW, -JAW_OPEN)
    c = mix(c, 'mouth', ((o == 6) & (tube(P, GUM) < -.005) & (P[:, 2] < LIP + .005)) * 1.)
    c = mix(c, 'mouth', ((o == 9) & (q[:, 2] > LIP - .0055)) * 1.)
    c = mix(c, 'tongue', step(0, .001 - tongue(P)))
    c = mix(c, 'nose', step(0, .0015 - nose(P)))
    for cy, cx, own in ((448, 46, 1), (822, 48, 2)):
        gap = np.abs(np.abs(dx - cx) - 7.0)
        c = mix(c, 'line', step(0, 1.3 - gap, .4) * (px < cy - 22) * (py > 778) * (o == own))
    return c


BONES = [
    ('root', None, (0, 0, 0), (0, -.15, 0)),
    ('hips', 'root', at(0, 815, 434), at(0, 675, 432)),
    ('chest', 'hips', at(0, 675, 432), at(0, 460, 430)),
    ('neck', 'chest', at(0, 445, 412), at(0, 365, 345)),
    ('head', 'neck', at(0, 355, 336), at(0, 272, 358)),
    ('jaw', 'head', JAW, at(0, 260, 385)),
    ('ear.L', 'head', at(32, 332, 275), at(42, 348, 200)),
    ('tail1.L', 'hips', at(16, 870, 430), at(32, 945, 476)),
    ('tail2.L', 'tail1.L', at(32, 945, 476), at(42, 1018, 550)),
    ('tail3.L', 'tail2.L', at(42, 1018, 550), at(46, 1072, 594)),
    ('tail4.L', 'tail3.L', at(46, 1072, 594), at(44, 1094, 556)),
    ('arm.L', 'chest', at(44, 466, 468), at(46, 464, 585)),
    ('fore.L', 'arm.L', at(46, 464, 585), at(46, 466, 756)),
    ('hand.L', 'fore.L', at(46, 466, 756), at(46, 432, 795)),
    ('thigh.L', 'hips', at(44, 810, 456), at(48, 795, 565)),
    ('shin.L', 'thigh.L', at(48, 795, 565), at(50, 855, 650)),
    ('hock.L', 'shin.L', at(50, 855, 650), at(48, 845, 760)),
    ('foot.L', 'hock.L', at(48, 845, 760), at(48, 804, 795)),
]

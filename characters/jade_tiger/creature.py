"""Jade tiger: an original monster-RPG style creature. Numbers were read off the design sheet (400 px = 1 m)."""
import numpy as np
from field import tube, ball, blend, carve, curve, mirror, turn_x, step, stroke

NAME = 'jade_tiger'
BOUNDS = ((0, -.72, -.01), (.40, .83, 1.16))
JAW_OPEN = 18.
JAW = (0, -.405, .600)
LIP = .588
LEG_X = .165
CLIPS = ('Idle', 'Walk', 'Run', 'Bite', 'Swipe', 'Roar', 'Hurt')
SPRINGS = ('ear.L', 'ear.R', 'crest1', 'crest2')
TAIL_SCALE = -.7                               # This tail hangs, so clips raise it where the wolf's is lowered.

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    body='f0a03e', dark='3d3856', cream='fbf0d8', jade='2fa888', glow='6fdcae', nose='262238', snout='a85f5c',
    mouth='8e2f42', tongue='f0808a', tooth='fffaf0', line='5a3a40').items()}

GUM = [(0, -.41, .552, .088), (0, -.50, .546, .078), (0, -.562, .552, .054)]
FACING = (.38, -1, .08)
EAR = [(.196, -.300, .870, .070), (.226, -.290, .930, .078)]
INNER = [(.212, -.345, .872, .046), (.240, -.335, .926, .052)]


def upper(P):
    d = ball(P, (0, -.355, .775), (.238, .222, .208))
    d = blend(d, ball(P, (.105, -.395, .690), (.130, .150, .100)), .07)
    snout = tube(P, [(0, -.46, .668, .098), (0, -.555, .652, .070)])
    snout = blend(snout, ball(P, (.052, -.574, .626), (.068, .068, .049)), .020)
    return blend(d, carve(snout, P[:, 2] - LIP + .008, .010), .050)


def jaw_rest(P):
    return carve(tube(P, GUM), LIP - .002 - P[:, 2], .010)


def jaw(P):
    return jaw_rest(turn_x(P, JAW, -JAW_OPEN))


def ears(P):
    return carve(tube(P, EAR, 1.75, FACING), tube(P, INNER, 1.3, FACING), .014)


def cheeks(P):
    """Four broad layered points on each side of the face."""
    rows = [[(.15, -.345, .775, .085), (.250, -.295, .785, .056), (.328, -.245, .815, .004)],
            [(.15, -.355, .700, .090), (.262, -.305, .700, .060), (.358, -.255, .712, .004)],
            [(.14, -.365, .640, .085), (.240, -.335, .622, .056), (.325, -.300, .592, .004)],
            [(.12, -.350, .600, .072), (.190, -.345, .565, .048), (.250, -.335, .525, .004)]]
    d = np.full(len(P), 9., np.float32)
    for r in rows:
        d = blend(d, tube(P, r, 1.4, (.5, -1, 0)), .008)
    return d


def ruff(P):
    rows = [[(0, -.28, .46, .090), (0, -.365, .35, .064), (0, -.375, .235, .004)],
            [(.07, -.27, .47, .080), (.095, -.340, .37, .054), (.105, -.355, .285, .004)],
            [(.10, -.25, .50, .080), (.142, -.305, .43, .048), (.160, -.325, .355, .004)]]
    d = ball(P, (0, -.255, .43), (.150, .120, .150))
    for r in rows:
        d = blend(d, tube(P, r, 1.25, (0, 1, .3)), .008)
    return d


CREST = [([(0, -.475, .905, .060), (0, -.450, 1.010, .056), (0, -.375, 1.115, .004)], 1.05),
         ([(.030, -.455, .920, .045), (.062, -.430, .985, .036), (.082, -.375, 1.050, .004)], 1.1),
         ([(0, -.400, .950, .074), (0, -.300, 1.040, .064), (0, -.170, 1.092, .004)], 1.15),
         ([(0, -.300, .930, .080), (0, -.165, .965, .062), (0, -.035, .940, .004)], 1.15),
         ([(0, -.210, .840, .078), (0, -.100, .835, .056), (0, .010, .780, .004)], 1.15),
         ([(0, -.170, .730, .070), (0, -.085, .705, .048), (0, -.015, .632, .004)], 1.15)]


def mane(P):
    """Jade crest from the forehead down to the shoulders."""
    d = np.full(len(P), 9., np.float32)
    for line, flat in CREST:
        d = blend(d, tube(P, line, flat), .010)
    return d


def torso(P):
    d = tube(P, [(0, -.19, .400, .186), (0, 0, .405, .180), (0, .15, .408, .178), (0, .215, .412, .146)])
    return blend(d, tube(P, [(0, -.17, .47, .168), (0, -.27, .68, .172)]), .07)


def foot(P, x, y):
    d = ball(P, (x, y, .060), (.096, .098, .066))
    for k, out in ((-.069, .014), (-.024, -.006), (.024, -.006), (.069, .014)):
        d = blend(d, ball(P, (x + k, y - .066 + out, .045), (.029, .046, .044)), .008)
    return np.maximum(d, -P[:, 2])


def front_leg(P):
    d = tube(P, [(.125, -.185, .40, .118), (.156, -.185, .27, .100), (.165, -.19, .15, .086), (.166, -.195, .06, .080)])
    return blend(d, foot(P, .168, -.222), .035)


def hind_leg(P):
    d = tube(P, [(.105, .200, .38, .138), (.142, .175, .27, .114), (.154, .250, .16, .082), (.155, .245, .06, .074)])
    return blend(d, foot(P, .158, .232), .035)


ROPE = [(0, .30, .500, .058), (0, .385, .385, .047), (0, .445, .275, .045), (0, .535, .228, .046), (0, .620, .275, .050)]


def tail(P):
    d = tube(P, ROPE)
    for line in ([(0, .590, .262, .052), (0, .660, .335, .082), (0, .672, .435, .054), (0, .690, .560, .004)],
                 [(0, .640, .290, .055), (0, .735, .360, .044), (0, .790, .470, .004)],
                 [(0, .620, .310, .052), (0, .588, .395, .038), (0, .545, .485, .004)]):
        d = blend(d, tube(P, line, 1.1), .010)
    return d


NOSE = ((0, -.632, .672), (.050, .024, .029), .38)      # Centre, radii, narrowing towards the lip.


def tongue(P):
    return tube(turn_x(P, JAW, -JAW_OPEN), [(0, -.43, .580, .034), (0, -.51, .582, .034), (0, -.560, .580, .022)], 2.2, (0, 0, 1))


FANGS = [((.040, -.592, .596), (.041, -.598, .546), .0130, 'head'), ((.030, -.572, .574), (.030, -.577, .616), .0100, 'jaw')]


def shape(P):
    """Everything as one skin; P must already be mirrored."""
    d = blend(torso(P), front_leg(P), .06)
    d = blend(d, hind_leg(P), .05)
    d = blend(d, tail(P), .035)
    d = blend(d, ruff(P), .012)
    head = blend(upper(P), ears(P), .022)
    head = blend(head, cheeks(P), .014)
    d = blend(d, head, .020)
    d = blend(d, mane(P), .008)
    d = blend(d, jaw(P), .010)
    d = blend(d, tongue(P), .004)
    return np.maximum(d, -P[:, 2])              # Thick legs end flat on the ground.


def owners(P):
    """Index of the body part nearest to each point; P must already be mirrored."""
    return np.stack([torso(P), front_leg(P), hind_leg(P), tail(P), mane(P), ruff(P), upper(P), ears(P), cheeks(P), jaw(P)]).argmin(0)


REACH = [['hips', 'chest', 'neck'], ['chest', 'arm', 'fore', 'hand'], ['hips', 'thigh', 'shin', 'hock', 'foot'],
         ['hips', 'tail1', 'tail2', 'tail3', 'tail4'], ['head', 'neck', 'crest1', 'crest2'], ['chest', 'neck'], ['head'],
         ['head', 'ear'], ['head'], ['jaw']]

EYE = dict(centre=(.118, -.545, .762), out=(.42, -.90, .06), wide=.064, tall=.056, lift=.0014, lid='body', pupil=.62,
           iris=((.10, .30, .27), (.50, .93, .66), (.07, .50, .42)), glint=(.80, 1., .80))

# Stripes traced from the sheet as (px, py, half width in px).
SIDE = [[(712, 350, 10), (712, 395, 10), (692, 442, 1)], [(746, 350, 10), (751, 390, 9), (737, 426, 1)], [(780, 355, 9), (793, 392, 8), (787, 423, 1)],
        [(684, 335, 8), (670, 372, 8), (646, 400, 1)], [(628, 414, 1), (605, 440, 8), (574, 476, 1)]]
FRONT_LEG = [[(632, 492, 1), (602, 508, 9), (568, 530, 1)], [(630, 536, 1), (602, 545, 7), (572, 556, 1)]]
HIND_LEG = [[(792, 448, 1), (764, 482, 10), (728, 497, 1)], [(822, 474, 1), (794, 508, 9), (752, 530, 1)], [(838, 520, 1), (818, 542, 7), (790, 552, 1)]]
CHEEK = [[(498, 336, 1), (521, 331, 6), (537, 303, 1)], [(518, 355, 1), (550, 354, 8), (566, 328, 8), (552, 292, 1)]]
BROW = [[(220, 210, 10), (220, 240, 8), (220, 264, 1)], [(220, 240, 7), (248, 233, 8), (280, 246, 1)], [(246, 212, 6), (274, 216, 8), (300, 238, 1)],
        [(236, 281, 1), (238, 269, 4), (235, 257, 1)]]
NAPE = [[(1126, 226, 6), (1160, 232, 6), (1184, 246, 1)], [(1126, 272, 8), (1165, 277, 8), (1200, 298, 1)], [(1126, 319, 8), (1168, 315, 8), (1202, 334, 1)]]


def drawn(a, z, lines, origin):
    """Distance to the nearest traced stripe."""
    return np.min([stroke(a, z, [((u - origin) / 400, (608 - v) / 400, r / 400) for u, v, r in line]) for line in lines], 0)


def mix(c, name, amount):
    return c + (COLORS[name] - c) * np.clip(amount, 0, 1)[:, None]


def along(P, line):
    """Share of the way along a centre line, 0 at its start."""
    q = curve(line, 40)[:, :3]
    walk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    best, at = np.full(len(P), 9., np.float32), np.zeros(len(P), np.float32)
    for p, w in zip(q[::2], walk[::2] / walk[-1]):
        d = ((P - p)**2).sum(1)
        near = d < best
        best[near], at[near] = d[near], w
    return at


def paint(P):
    """Flat colours with crisp edges, evaluated at any surface point."""
    P = mirror(P)
    x, y, z = P.T
    o = owners(P)
    c = np.repeat(COLORS['body'][None], len(P), 0)
    # Belly, then the stripes of each body part.
    c = mix(c, 'cream', step(0, .262 + .03 * np.cos(y * 9) - z, .002) * (o == 0))
    c = mix(c, 'dark', step(0, -drawn(y, z, SIDE, 690)) * (((o == 0) & (y > -.12)) | ((o == 1) & (x > .12))))
    c = mix(c, 'dark', step(0, -drawn(y, z, FRONT_LEG, 690)) * (o == 1) * (x > LEG_X - .02))
    c = mix(c, 'dark', step(0, -drawn(y, z, HIND_LEG, 690)) * ((o == 2) | ((o == 0) & (y > .1))) * (x > .10))
    bib = step(0, .125 - x) * (y < -.24) * step(.30, z)
    c = mix(c, 'cream', np.maximum(o == 5, bib * ((o == 0) | (o == 1))))
    # Tail rings, a dark cuff, then the jade flame.
    t = along(P, ROPE)
    ring = np.abs((t * 5.2 + .32) % 1 - .5) - .30
    c = mix(c, 'dark', step(0, ring, .02) * (o == 3) * (t > .10) * (t < .80))
    flame = (y - .60) * .75 + (z - .265) * .66
    wave = np.abs(((x * np.sign(.5) * 14 + z * 6) % 1) * 2 - 1)
    tip = (o == 3) & (y > .53)
    c = mix(c, 'dark', step(0, flame + .055 + .030 * wave) * tip)
    c = mix(c, 'jade', step(0, flame - .008 + .034 * wave) * tip)
    c = mix(c, 'glow', step(0, z - .425 + .05 * wave) * tip)
    # Crest: lighter towards every point.
    c = mix(c, 'jade', (o == 4) * 1.)
    if (o == 4).any():
        m = o == 4
        share = np.zeros(len(P), np.float32)
        near = np.stack([tube(P[m], line, flat) for line, flat in CREST])
        share[m] = np.stack([along(P[m], line) for line, _ in CREST])[near.argmin(0), np.arange(m.sum())]
        c = mix(c, 'glow', step(.60, share, .02) * m)
    # Face.
    skull, front = (o == 6) | (o == 8), y < -.36
    c = mix(c, 'cream', step(0, .672 - 4. * (x - .055)**2 - z) * (o == 6) * (y < -.30))
    c = mix(c, 'cream', step(0, 1 - np.hypot((x - .127) / .086, (z - .757) / .071), .03) * (o == 6) * front)
    a, b = x - .094, z - .856
    c = mix(c, 'cream', step(0, 1 - np.hypot((.94 * a + .34 * b) / .033, (.94 * b - .34 * a) / .021), .05) * (o == 6) * front)
    c = mix(c, 'cream', np.maximum(step(.228, x + .25 * np.abs(((z * 16) % 1) - .5)), step(0, .640 - z)) * (o == 8))
    c = mix(c, 'dark', step(0, -drawn(y, z, CHEEK, 690)) * skull * (x > .13))
    c = mix(c, 'dark', step(0, -drawn(x, z, BROW, 220)) * (o == 6) * (y < -.37))
    c = mix(c, 'dark', step(0, -drawn(x, z, NAPE, 1124)) * ((o == 6) | (o == 0)) * (y > -.33) * (z > .60))
    c = mix(c, 'cream', (o == 9) * 1.)
    # Ears: dark shell, cream bowl.
    c = mix(c, 'dark', (o == 7) * step(.885 - .10 * (x - .22), z))
    c = mix(c, 'cream', step(0, .003 - tube(P, INNER, 1.3, FACING)) * (o == 7))
    # Mouth inside, tongue, lip line, whisker dots.
    q = turn_x(P, JAW, -JAW_OPEN)
    c = mix(c, 'mouth', ((o == 6) & (tube(P, GUM) < -.008) & (z < LIP + .004)) * 1.)
    c = mix(c, 'mouth', ((o == 9) & (q[:, 2] > LIP - .0065)) * 1.)
    c = mix(c, 'tongue', step(0, .001 - tongue(P)))
    c = mix(c, 'line', step(0, .0020 - x) * (y < -.55) * (z < .655) * (z > LIP - .01) * (o == 6))
    for u, v in ((.062, .634), (.084, .626), (.074, .611)):
        c = mix(c, 'line', step(0, .0036 - np.hypot(x - u, z - v)) * (o == 6) * (y < -.5))
    # Cream toes with dark gaps.
    for cy, cx, own in ((-.222, .168, 1), (.232, .158, 2)):
        cap = step(0, cy - .030 + .25 * (z - .05) - y, .002) * step(0, .094 - z, .002)
        c = mix(c, 'cream', cap * (o == own))
        gap = np.minimum(np.abs(x - cx), np.abs(np.abs(x - cx) - .0465))
        c = mix(c, 'line', step(0, .0022 - gap) * (y < cy - .062) * (z < .074) * (o == own))
    return c


# Bones: name, parent, head, tail. Rows ending in .L are mirrored to .R.
BONES = [
    ('root', None, (0, 0, 0), (0, -.15, 0)),
    ('hips', 'root', (0, .18, .42), (0, .02, .42)),
    ('chest', 'hips', (0, .02, .42), (0, -.17, .45)),
    ('neck', 'chest', (0, -.17, .48), (0, -.26, .62)),
    ('head', 'neck', (0, -.26, .64), (0, -.42, .76)),
    ('jaw', 'head', JAW, (0, -.56, .52)),
    ('ear.L', 'head', (.185, -.30, .86), (.235, -.288, .99)),
    ('crest1', 'head', (0, -.40, .95), (0, -.22, 1.07)),
    ('crest2', 'neck', (0, -.22, .86), (0, -.02, .80)),
    ('tail1', 'hips', (0, .30, .50), (0, .385, .385)),
    ('tail2', 'tail1', (0, .385, .385), (0, .445, .275)),
    ('tail3', 'tail2', (0, .445, .275), (0, .56, .235)),
    ('tail4', 'tail3', (0, .56, .235), (0, .68, .42)),
    ('arm.L', 'chest', (.130, -.190, .40), (.160, -.176, .235)),
    ('fore.L', 'arm.L', (.160, -.176, .235), (.166, -.194, .085)),
    ('hand.L', 'fore.L', (.166, -.194, .085), (.168, -.30, .04)),
    ('thigh.L', 'hips', (.110, .205, .39), (.144, .155, .265)),
    ('shin.L', 'thigh.L', (.144, .155, .265), (.154, .256, .165)),
    ('hock.L', 'shin.L', (.154, .256, .165), (.156, .248, .080)),
    ('foot.L', 'hock.L', (.156, .248, .080), (.158, .155, .04)),
]

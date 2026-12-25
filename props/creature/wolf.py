"""Dusk wolf: an original monster-RPG style creature. Shape, colours and bones from one set of numbers."""
import numpy as np
from field import tube, ball, blend, carve, mirror, turn_x, step

NAME = 'dusk_wolf'
BOUNDS = ((0, -.70, -.01), (.33, .80, 1.22))
JAW_OPEN = 20.
JAW = (0, -.355, .700)
LIP = .690

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    body='5c80ae', dark='324a76', cream='f7f0e0', coral='f26d5b', glow='ff9d7d', nose='20232f',
    mouth='8e2f42', tongue='f0808a', tooth='fffaf0', line='22314f', blush='d9e0ea').items()}

GUM = [(0, -.37, .664, .074), (0, -.46, .664, .057), (0, -.538, .670, .040)]
INNER = [(.128, -.372, .985, .066), (.160, -.352, 1.06, .044), (.183, -.330, 1.125, .007)]


def upper(P):
    d = ball(P, (0, -.32, .835), (.200, .180, .180))
    d = blend(d, ball(P, (.095, -.345, .762), (.108, .112, .080)), .06)
    snout = tube(P, [(0, -.40, .752, .094), (0, -.49, .738, .076), (0, -.553, .734, .058)])
    snout = carve(snout, P[:, 2] - LIP, .012)
    return blend(d, snout, .065)


def jaw_rest(P):
    return carve(tube(P, GUM), LIP - .002 - P[:, 2], .010)


def jaw(P):
    return jaw_rest(turn_x(P, JAW, -JAW_OPEN))


def ears(P):
    d = tube(P, [(.122, -.31, .955, .108), (.160, -.30, 1.06, .072), (.196, -.28, 1.185, .005)], 2.1, (.22, -1, .1))
    return carve(d, tube(P, INNER, 1.6, (.22, -1, .1)), .012)


def cheeks(P):
    """Three layered points on each side of the face."""
    rows = [[(.13, -.30, .835, .085), (.215, -.255, .815, .050), (.288, -.205, .835, .003)],
            [(.13, -.31, .775, .080), (.215, -.265, .750, .046), (.290, -.215, .745, .003)],
            [(.11, -.31, .715, .072), (.180, -.270, .685, .040), (.242, -.225, .660, .003)]]
    d = np.full(len(P), 9., np.float32)
    for r in rows:
        d = blend(d, tube(P, r, 1.45, (.45, -1, 0)), .008)
    return d


def ruff(P):
    """Chest: one soft mass with two layers of points."""
    rows = [[(0, -.24, .60, .085), (0, -.330, .46, .070), (0, -.335, .325, .004)],
            [(.075, -.22, .61, .080), (.105, -.300, .49, .060), (.112, -.318, .370, .004)],
            [(.11, -.17, .63, .080), (.178, -.205, .54, .054), (.205, -.220, .435, .004)],
            [(0, -.28, .66, .070), (.048, -.355, .575, .050), (.050, -.378, .490, .004)],
            [(.09, -.25, .66, .070), (.138, -.310, .595, .046), (.158, -.330, .515, .004)]]
    d = ball(P, (0, -.215, .53), (.135, .115, .165))
    for r in rows:
        d = blend(d, tube(P, r, 1.2, (0, 1, .3)), .008)
    return d


def mane(P):
    rows = [([(0, -.24, .88, .125), (0, -.09, .80, .092), (0, .035, .805, .004)], (0, .3, 1)),
            ([(0, -.18, .66, .135), (0, -.02, .615, .098), (0, .125, .625, .004)], (0, .2, 1)),
            ([(.08, -.24, .74, .110), (.165, -.12, .675, .072), (.222, -.025, .670, .004)], (1, .3, .8)),
            ([(.09, -.17, .62, .110), (.160, -.03, .565, .076), (.195, .085, .550, .004)], (1, .2, .6))]
    d = np.full(len(P), 9., np.float32)
    for line, face in rows:
        d = blend(d, tube(P, line, 1.45, face), .012)
    return d


def torso(P):
    d = tube(P, [(0, -.15, .465, .165), (0, .02, .460, .146), (0, .16, .462, .146), (0, .235, .465, .124)])
    return blend(d, tube(P, [(0, -.15, .54, .145), (0, -.24, .72, .140)]), .06)


def foot(P, x, y):
    d = ball(P, (x, y, .052), (.073, .082, .054))
    for k, out in ((-1, 0), (0, -.014), (1, 0)):
        d = blend(d, ball(P, (x + k * .041, y - .058 + out, .039), (.0285, .042, .038)), .008)
    return np.maximum(d, -P[:, 2])


def front_leg(P):
    d = tube(P, [(.10, -.155, .43, .098), (.112, -.155, .28, .077), (.114, -.15, .16, .063), (.114, -.158, .06, .063)])
    return blend(d, foot(P, .114, -.185), .035)


def hind_leg(P):
    d = tube(P, [(.082, .185, .43, .126), (.116, .150, .30, .100), (.120, .218, .185, .066), (.118, .215, .06, .061)])
    return blend(d, foot(P, .118, .190), .035)


def tail(P):
    d = tube(P, [(0, .25, .50, .052), (0, .36, .465, .085), (0, .50, .515, .122), (0, .555, .655, .126),
                 (0, .505, .800, .095), (0, .520, .925, .050), (0, .600, 1.005, .003)], 1.1)
    d = blend(d, tube(P, [(0, .55, .60, .095), (0, .675, .665, .055), (0, .735, .790, .003)], 1.15), .010)
    return blend(d, tube(P, [(0, .47, .73, .080), (0, .405, .835, .046), (0, .405, .950, .003)], 1.15), .010)


NOSE = ((0, -.603, .762), (.032, .021, .021))      # A separate smooth piece: centre, radii.


def nose(P):
    return ball(P, *NOSE)


def tongue(P):
    return tube(turn_x(P, JAW, -JAW_OPEN), [(0, -.40, .684, .027), (0, -.47, .686, .027), (0, -.518, .684, .018)], 2.2, (0, 0, 1))


# Upper pair in the bind pose, lower pair on the closed jaw: base, tip, radius.
FANGS = [((.030, -.545, .702), (.031, -.550, .660), .0115, 'head'), ((.020, -.530, .672), (.020, -.534, .706), .0085, 'jaw')]


def shape(P):
    """Everything as one skin; P must already be mirrored."""
    d = blend(torso(P), front_leg(P), .05)
    d = blend(d, hind_leg(P), .05)
    d = blend(d, tail(P), .035)
    d = blend(d, mane(P), .014)
    d = blend(d, ruff(P), .012)
    head = blend(upper(P), ears(P), .022)
    head = blend(head, cheeks(P), .012)
    d = blend(d, head, .016)
    d = blend(d, jaw(P), .010)
    return np.maximum(blend(d, tongue(P), .004), -P[:, 2])      # Legs end flat on the ground.


def owners(P):
    """Index of the body part nearest to each point; P must already be mirrored."""
    return np.stack([torso(P), front_leg(P), hind_leg(P), tail(P), mane(P), ruff(P), upper(P), ears(P), cheeks(P), jaw(P)]).argmin(0)


# Eye: a slightly raised patch over the socket with its own picture; the lid is a second patch.
EYE = dict(centre=(.103, -.47, .806), out=(.52, -.85, .08), wide=.060, tall=.057, lift=.0014)


def mix(c, name, amount):
    return c + (COLORS[name] - c) * np.clip(amount, 0, 1)[:, None]


def paint(P):
    """Flat colours with crisp edges, evaluated at any surface point."""
    P = mirror(P)
    x, y, z = P.T
    owner = owners(P)
    c = np.repeat(COLORS['body'][None], len(P), 0)
    c = mix(c, 'cream', step(0, .338 + .05 * (y - .03) - z, .002) * (owner == 0))
    c = mix(c, 'cream', (owner == 0) * (y < -.18) * (z > .50) * (z < .76))
    # Socks end in five points instead of a ring.
    legs = (owner == 1) | (owner == 2)
    cx = np.where(owner == 1, -.152, .205)
    turn = np.arctan2(y - cx, x - .116)
    edge = np.where(owner == 1, .185, .175) + .030 * np.abs(((turn * 5 / (2 * np.pi)) % 1) * 2 - 1)
    c = mix(c, 'dark', step(0, edge - z) * legs)
    # Tail: flame tongues climbing out of the blue.
    wave = np.abs(((y * 11 + 1.2 * x * np.sign(y - .5) * 8) % 1) * 2 - 1)
    t = z + .16 * (y - .55)
    c = mix(c, 'coral', step(0, t - .700 + .095 * wave) * (owner == 3))
    c = mix(c, 'glow', step(0, t - .885 + .085 * wave) * (owner == 3))
    c = mix(c, 'cream', (owner == 5) * 1.)
    # Face: round cream sockets joined to a cream muzzle, blue bridge between.
    ring = np.hypot((x - .108) / .080, (z - .812) / .076)
    low = step(0, 1 - np.hypot(x / .182, (z - .682) / .082), .03)
    face = np.maximum(step(0, 1 - ring, .03), low)
    face = np.maximum(face, step(0, .026 - x) * step(0, .752 - z))
    c = mix(c, 'cream', face * (y < -.33) * (owner == 6))
    c = mix(c, 'cream', step(0, .150 - x - .9 * np.abs(z - .705)) * (owner == 8) * (y < -.33))
    inner = tube(P, [(a, b + .006, h, r + .002) for a, b, h, r in INNER], 1.6, (.22, -1, .1))
    c = mix(c, 'coral', step(0, -inner) * (owner == 7) * (y < -.302))
    c = mix(c, 'cream', (owner == 9) * 1.)
    # Crescent on the forehead.
    a, b = np.hypot(x, z - .922), np.hypot(x, z - .940)
    c = mix(c, 'coral', step(0, .034 - a) * step(0, b - .029) * (y < -.36) * (owner == 6))
    # Mouth inside, tongue, nose.
    q = turn_x(P, JAW, -JAW_OPEN)
    c = mix(c, 'mouth', ((owner == 6) & (tube(P, GUM) < -.006) & (z < LIP + .006)) * 1.)
    c = mix(c, 'mouth', ((owner == 9) & (q[:, 2] > LIP - .0065)) * 1.)
    c = mix(c, 'tongue', step(0, .001 - tongue(P)))
    c = mix(c, 'line', step(0, .0016 - x) * (y < -.56) * (z < .752) * (z > LIP) * (owner == 6))
    c = mix(c, 'nose', step(0, .0015 - nose(P)))
    # Toe lines.
    for cy, cx, own in ((-.185, .114, 1), (.190, .118, 2)):
        gap = np.abs(np.abs(x - cx) - .0205)
        c = mix(c, 'line', step(0, .0020 - gap) * (y < cy - .054) * (z < .062) * (owner == own))
    return c


# Bones: name, parent, head, tail. Rows ending in .L are mirrored to .R.
BONES = [
    ('root', None, (0, 0, 0), (0, -.15, 0)),
    ('hips', 'root', (0, .19, .47), (0, .03, .47)),
    ('chest', 'hips', (0, .03, .47), (0, -.15, .50)),
    ('neck', 'chest', (0, -.15, .53), (0, -.24, .68)),
    ('head', 'neck', (0, -.24, .70), (0, -.42, .80)),
    ('jaw', 'head', JAW, (0, -.53, .61)),
    ('ear.L', 'head', (.125, -.31, .965), (.194, -.28, 1.18)),
    ('tail1', 'hips', (0, .25, .49), (0, .38, .47)),
    ('tail2', 'tail1', (0, .38, .47), (0, .51, .53)),
    ('tail3', 'tail2', (0, .51, .53), (0, .55, .68)),
    ('tail4', 'tail3', (0, .55, .68), (0, .51, .90)),
    ('arm.L', 'chest', (.10, -.155, .43), (.113, -.152, .25)),
    ('fore.L', 'arm.L', (.113, -.152, .25), (.114, -.154, .085)),
    ('hand.L', 'fore.L', (.114, -.154, .085), (.114, -.25, .035)),
    ('thigh.L', 'hips', (.088, .19, .43), (.117, .140, .29)),
    ('shin.L', 'thigh.L', (.117, .140, .29), (.120, .226, .18)),
    ('hock.L', 'shin.L', (.120, .226, .18), (.118, .218, .075)),
    ('foot.L', 'hock.L', (.118, .218, .075), (.118, .125, .035)),
]

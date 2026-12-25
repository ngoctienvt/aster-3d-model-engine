"""Azure dragon: an original young eastern dragon. All places are read off the design sheet, in its pixels."""
import numpy as np
from scipy.spatial import cKDTree
from field import tube, ball, blend, carve, mirror, turn_x, step, curve

NAME = 'azure_dragon'
TRIANGLES = 20000
PX = 430.                                      # Sheet pixels per metre; side view centre 672, floor 656.


def at(dx, px, py, *r):
    """Sheet pixels -> metres: sideways from the front view, along and up from the side view, then radii."""
    return (dx / PX, (px - 672) / PX, (656 - py) / PX, *(v / PX for v in r))


def row(*points):
    return [at(*p) for p in points]


BOUNDS = ((0, -.70, -.01), (.36, .72, 1.18))
JAW_OPEN = 18.
JAW = at(0, 512, 304)
LIP = at(0, 0, 304)[2]
LEG_X = 54 / PX
CLIPS = ('Idle', 'Walk', 'Run', 'Bite', 'Swipe', 'Roar', 'Hurt')
SPRINGS = ('ear.L', 'ear.R', 'plume', 'whisk1.L', 'whisk2.L', 'whisk1.R', 'whisk2.R')
ROUGH = {'body': .65, 'scale': .65, 'gold': .64, 'crease': .60, 'snout': .62}

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    body='2b8095', scale='174c5e', gold='eccb6c', crease='b98f45', mane='ec5b5c', ember='c43d4d', cream='f1e6c0', horn='e6bd62', horn_dark='b07f33',
    nose='1d2433', snout='2b8095', mouth='7d2a40', tongue='ef7f8c', tooth='fffaf0').items()}

TRUNK = row((0, 562, 285, 38), (0, 566, 330, 38), (0, 539, 375, 44), (0, 517, 425, 50), (0, 512, 475, 53), (0, 545, 508, 53), (0, 600, 497, 56),
            (0, 655, 472, 54), (0, 710, 447, 50), (0, 760, 464, 50), (0, 800, 497, 47), (0, 835, 523, 43))
TAIL = row((0, 800, 497, 44), (0, 850, 528, 37), (0, 896, 512, 29), (0, 927, 470, 20), (0, 921, 435, 16.5), (0, 900, 400, 15), (0, 886, 370, 10.5), (0, 880, 335, 8))
GUM = row((0, 512, 306, 21), (0, 476, 307, 15), (0, 447, 309, 13))
INNER = row((50, 536, 212, 9), (67, 553, 202, 8), (80, 570, 190, 2.7))
FACING = (.35, -1, .15)


def trunk(P):
    return tube(P, TRUNK)


def tail(P):
    return tube(P, TAIL)


def upper(P):
    d = ball(P, at(0, 525, 245), (56 / PX, 49 / PX, 50 / PX))
    snout = tube(P, row((0, 486, 262, 34), (0, 458, 275, 28), (0, 436, 284, 24)), 1.1)
    snout = blend(snout, ball(P, at(0, 440, 285), (33 / PX, 31 / PX, 24 / PX)), .030)
    d = blend(d, ball(P, at(0, 474, 243), (19 / PX, 22 / PX, 25 / PX)), .020)
    return blend(d, carve(snout, P[:, 2] - LIP, .010), .055)


def jaw_rest(P):
    """Lower jaw with the chin beard. Beard ends stay a little blunt because the jaw is built open."""
    d = carve(tube(P, GUM, .66), LIP - .002 - P[:, 2], .008)
    for r in (((0, 452, 320, 13), (0, 449, 336, 10), (0, 452, 352, 3)), ((9, 462, 319, 10), (11, 463, 331, 7), (11, 467, 342, 3)), ((7, 444, 318, 8), (9, 437, 325, 6), (10, 432, 331, 3))):
        d = blend(d, tube(P, row(*r), 1.1), .008)
    return d


def jaw(P):
    return jaw_rest(turn_x(P, JAW, -JAW_OPEN))


def ears(P):
    d = tube(P, row((42, 546, 216, 18), (65, 564, 204, 16), (87, 586, 184, 1)), 1.35, FACING)
    return carve(d, tube(P, INNER, 1.5, FACING), .008)


def leaves(P, rows, flat, face, k):
    d = np.full(len(P), 9., np.float32)
    for r in rows:
        d = blend(d, tube(P, row(*r), flat, face), k)
    return d


def cheeks(P):
    return leaves(P, [((46, 545, 245, 16), (66, 568, 240, 11), (83, 588, 233, 1)), ((46, 545, 262, 17), (68, 570, 262, 12), (89, 592, 261, 1)),
                      ((46, 542, 278, 16), (64, 562, 283, 11), (82, 582, 286, 1)), ((36, 528, 289, 20), (55, 545, 300, 11), (69, 556, 312, 1)), ((20, 530, 288, 24), (34, 532, 290, 20))], 1.2, (.5, -1, 0), .007)


def brows(P):
    return leaves(P, [((13, 468, 243, 6), (30, 480, 231, 10), (50, 503, 216, 1)), ((22, 476, 232, 9), (34, 489, 221, 9), (43, 501, 204, 1))], 1., (1, 0, 0), .006)


def forelock(P):
    return leaves(P, [((0, 503, 205, 20), (0, 494, 186, 14), (0, 505, 164, 1)), ((0, 497, 208, 16), (0, 487, 202, 11), (0, 483, 197, 6)),
                      ((0, 530, 196, 20), (0, 556, 184, 14), (0, 586, 173, 1)), ((9, 505, 204, 14), (16, 498, 191, 9), (19, 502, 176, 1))], 1.15, (1, 0, 0), .008)


def mane(P):
    """A low ridge along the whole spine with flame points leaning towards the tail."""
    d = tube(P, row((0, 548, 196, 17), (0, 582, 218, 17), (0, 598, 255, 16), (0, 604, 300, 15), (0, 596, 345, 14), (0, 580, 385, 13), (0, 571, 425, 14), (0, 582, 446, 16)), 1.25)
    d = blend(d, tube(P, row((0, 575, 440, 12), (0, 620, 436, 13), (0, 660, 416, 14), (0, 710, 397, 14), (0, 757, 413, 14), (0, 795, 449, 13), (0, 830, 480, 11), (0, 862, 490, 8)), 1.25), .008)
    rows = [((0, 575, 206, 20), (0, 603, 201, 14), (0, 626, 195, 1)), ((0, 594, 230, 21), (0, 628, 227, 14), (0, 650, 236, 1)), ((0, 602, 268, 20), (0, 631, 271, 15), (0, 651, 288, 1)),
            ((0, 602, 312, 19), (0, 624, 319, 13), (0, 637, 340, 1)), ((0, 591, 350, 17), (0, 605, 360, 11), (0, 610, 381, 1)), ((0, 577, 390, 14), (0, 588, 397, 9), (0, 591, 411, 1)),
            ((0, 618, 438, 13), (0, 628, 415, 10), (0, 637, 400, 1)), ((0, 655, 420, 18), (0, 667, 393, 13), (0, 684, 374, 1)), ((0, 700, 401, 20), (0, 722, 381, 13), (0, 741, 369, 1)),
            ((0, 750, 409, 18), (0, 768, 394, 11), (0, 785, 390, 1)), ((0, 782, 437, 16), (0, 803, 421, 10), (0, 818, 422, 1)), ((0, 808, 463, 13), (0, 826, 450, 9), (0, 838, 452, 1)),
            ((0, 830, 481, 11), (0, 845, 472, 7), (0, 856, 474, 1))]
    return blend(d, leaves(P, rows, 1.35, (1, 0, 0), .008), .008)


def flame(P):
    """The tuft at the tail end and three small points below it."""
    d = leaves(P, [((0, 881, 338, 13), (0, 903, 297, 25), (0, 925, 268, 15), (0, 933, 239, 1)), ((0, 880, 335, 13), (0, 874, 303, 14), (0, 884, 268, 1)),
                   ((0, 890, 328, 14), (0, 918, 308, 13), (0, 943, 291, 1)), ((7, 888, 325, 14), (17, 896, 300, 11), (25, 905, 275, 1))], 1., (1, 0, 0), .008)
    small = [((0, 879, 362, 10), (0, 867, 358, 7), (0, 861, 340, 1)), ((0, 888, 399, 11), (0, 872, 393, 7), (0, 860, 381, 1)), ((0, 903, 430, 11), (0, 889, 422, 7), (0, 877, 414, 1)),
             ((0, 910, 456, 11), (0, 901, 448, 7), (0, 893, 440, 1)),
             ((0, 858, 494, 9), (0, 870, 485, 7), (0, 880, 477, 1))]
    return blend(d, leaves(P, small, 1.3, (1, 0, 0), .006), .006)


def foot(P, dx, px):
    d = ball(P, at(dx, px, 643), (23 / PX, 30 / PX, 15 / PX))
    for k, out in ((-1, 3), (0, -3), (1, 3)):
        d = blend(d, ball(P, at(dx + k * 17, px - 24 + out, 646), (10 / PX, 16 / PX, 11 / PX)), .008)
    return np.maximum(d, -P[:, 2])


def front_leg(P):
    d = tube(P, row((30, 548, 446, 34), (42, 556, 490, 38), (54, 573, 545, 25), (54, 557, 595, 19), (54, 546, 632, 17)))
    return blend(d, foot(P, 54, 531), .030)


def hind_leg(P):
    d = tube(P, row((52, 782, 500, 42), (68, 777, 537, 38), (76, 803, 580, 23), (81, 814, 603, 17), (85, 796, 632, 16)))
    return blend(d, foot(P, 88, 772), .030)


NOSE = (at(0, 420, 277), (21 / PX, 10 / PX, 10 / PX))
FANGS = [(at(15, 450, 303), at(15.5, 449, 313), 3.6 / PX, 'head'), (at(11, 456, 310), at(11, 456, 299), 3 / PX, 'jaw')]


def nose(P):
    return ball(P, *NOSE)


def tongue(P):
    return tube(turn_x(P, JAW, -JAW_OPEN), row((0, 504, 310, 10), (0, 478, 308, 10), (0, 459, 308, 7)), 2.0, (0, 0, 1))


PARTS = [dict(line=row((40, 528, 200, 10), (50, 550, 172, 10), (60, 582, 148, 8), (66, 604, 111, 3.5)), colours=('horn_dark', 'horn'), bones=('head',), rings=5, steps=5),
         dict(line=row((54, 560, 164, 7), (67, 584, 161, 6), (78, 603, 153, 3)), colours=('horn_dark', 'horn'), bones=('head',), rings=5),
         dict(line=row((49, 552, 170, 7), (53, 550, 153, 5.5), (54, 553, 139, 3)), colours=('horn_dark', 'horn'), bones=('head',), rings=5),
         dict(line=row((14, 446, 285, 4), (47, 478, 312, 4), (74, 512, 331, 3.6), (105, 556, 326, 3.2), (127, 600, 298, 2.6), (152, 645, 304, 1.2)),
              colours=('horn', 'horn'), bones=('head', 'whisk1', 'whisk2'), steps=5, around=6)]
for own, leg, end in (('hand', 54, 531), ('foot', 88, 772)):
    PARTS += [dict(line=row((leg + k * 18, end - 34 + out, 643, 6), (leg + k * 20, end - 44 + out, 646, 5), (leg + k * 21, end - 52 + out, 653, 1.2)),
                   colours=('horn_dark', 'horn'), bones=(own,), rings=0) for k, out in ((-1, 3), (0, -3), (1, 3))]


def shape(P):
    """Everything as one skin; P must already be mirrored."""
    d = blend(blend(trunk(P), tail(P), .02), front_leg(P), .040)
    d = blend(d, hind_leg(P), .040)
    d = blend(d, mane(P), .008)
    d = blend(d, flame(P), .008)
    head = blend(upper(P), ears(P), .016)
    head = blend(head, cheeks(P), .010)
    head = blend(blend(head, brows(P), .006), forelock(P), .010)
    d = blend(d, head, .020)
    d = blend(d, jaw(P), .010)
    return np.maximum(blend(d, tongue(P), .004), -P[:, 2])


def owners(P):
    """Index of the body part nearest to each point; P must already be mirrored."""
    return np.stack([trunk(P), front_leg(P), hind_leg(P), tail(P), mane(P), flame(P), upper(P), ears(P), cheeks(P), jaw(P), brows(P), forelock(P)]).argmin(0)


REACH = [['hips', 'chest', 'neck', 'neck2'], ['chest', 'arm', 'fore', 'hand'], ['hips', 'thigh', 'shin', 'hock', 'foot'], ['hips', 'tail1', 'tail2', 'tail3', 'tail4'],
         ['hips', 'chest', 'neck', 'neck2', 'head', 'tail1'], ['tail2', 'tail3', 'tail4', 'plume'], ['head'], ['head', 'ear'], ['head'], ['jaw'], ['head'], ['head']]
EYE = dict(centre=at(33.5, 478.5, 247), out=(.68, -.73, .05), wide=.043, tall=.037, lift=.0026, lid='body', pupil=.70,
           iris=((.24, .13, .42), (.70, .50, .95), (.42, .26, .72)), glint=(.88, .76, 1.))


def spine():
    """Middle line of trunk and tail in sheet pixels: place, direction towards the belly, radius, travelled length."""
    line = np.concatenate([curve(TRUNK[:-1]), curve(TAIL[1:])])
    p = np.stack([line[:, 1] * PX + 672, 656 - line[:, 2] * PX], 1)
    way = np.gradient(p, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True) + 1e-9
    return p, np.stack([-way[:, 1], way[:, 0]], 1), line[:, 3] * PX, np.concatenate([[0], np.linalg.norm(np.diff(p, axis=0), axis=1).cumsum()])


CLUSTERS = np.array([(580, 345), (541, 428), (548, 508), (612, 472), (697, 420), (768, 446), (775, 522), (862, 516)], float)


def mix(c, name, amount):
    return c + (COLORS[name] - c) * np.clip(amount, 0, 1)[:, None]


def scales(px, py):
    """Small groups of U-shaped scale marks, three rows each, as drawn."""
    out = np.zeros(len(px))
    for cx, cy in CLUSTERS:
        for u, v in ((-13, -9), (0, -9), (13, -9), (-6.5, 1), (6.5, 1), (0, 11)):
            a, b = px - cx - u, py - cy - v
            out = np.maximum(out, step(0, .95 - np.abs(np.hypot(a / 1.0, b / 1.25) - 6.3), .5) * (b > -1))
    return out


def paint(P):
    """Flat colours with crisp edges, evaluated at any surface point."""
    P = mirror(P)
    dx, px, py = P[:, 0] * PX, P[:, 1] * PX + 672, 656 - P[:, 2] * PX
    o = owners(P)
    c = np.repeat(COLORS['body'][None], len(P), 0)
    body = (o == 0) | (o == 3)
    # Belly plates follow the spine and fade out where the tail turns up.
    p, n, r, s = spine()
    k = cKDTree(p).query(np.stack([px, py], 1))[1]
    low = ((px - p[k, 0]) * n[k, 0] + (py - p[k, 1]) * n[k, 1]) / r[k]
    end = s[np.linalg.norm(p - [928, 455], axis=1).argmin()]
    edge = .42 + .62 * np.clip((s[k] - end + 110) / 110, 0, 1)
    belly = step(0, low - edge, .03) * body
    c = mix(c, 'scale', scales(px, py) * (dx > 12) * (body | (o == 1) | (o == 2)) * (belly < .5))
    c = mix(c, 'gold', belly)
    past = (px - p[k, 0]) * n[k, 1] - (py - p[k, 1]) * n[k, 0]      # From the nearest sample along the line: no steps.
    along = (s[k] + past + .30 * dx) / 27.
    c = mix(c, 'crease', step(0, .85 - np.abs((along + .5) % 1 - .5) * 27, .5) * belly)
    c = mix(c, 'crease', step(0, .035 - np.abs(low - edge), .02) * body * (edge < .85))
    fire = (o == 4) | (o == 5) | (o == 11)
    c = mix(c, 'mane', fire * 1.)
    core = np.minimum(np.minimum(trunk(P), tail(P)), upper(P)) * PX
    c = mix(c, 'ember', step(0, 9 + 4 * np.sin(px * .45) - core, 1.) * fire * (o != 5))
    # Head: cream lips, tufts, beard and brows; dark nostrils.
    c = mix(c, 'cream', step(0, py - 301 + .40 * (px - 456), .8) * (px > 456) * (o == 6))
    c = mix(c, 'cream', ((o == 8) | (o == 9) | (o == 10)) * 1.)
    c = mix(c, 'nose', step(0, 1 - np.hypot((dx - 13) / 5.0, (py - 285 + .25 * (dx - 13)) / 3.4), .08) * (px < 440) * (o == 6))
    inner = tube(P, [(a, b + .004, h, q + .0015) for a, b, h, q in INNER], 1.5, FACING)
    c = mix(c, 'scale', step(0, -inner) * (o == 7))
    q = turn_x(P, JAW, -JAW_OPEN)
    c = mix(c, 'mouth', ((o == 6) & (tube(P, GUM, .66) < -.005) & (P[:, 2] < LIP + .005)) * 1.)
    c = mix(c, 'mouth', ((o == 9) & (q[:, 2] > LIP - .0055)) * 1.)
    c = mix(c, 'tongue', step(0, .001 - tongue(P)))
    c = mix(c, 'snout', step(0, .0015 - nose(P)))
    for cx, mid, own in ((531, 54, 1), (772, 88, 2)):         # Toe lines.
        c = mix(c, 'scale', step(0, 1. - np.abs(np.abs(dx - mid) - 8.5), .4) * (px < cx - 21) * (py > 632) * (o == own))
    return c


# Bones: name, parent, head, tail. Rows ending in .L are mirrored to .R.
BONES = [
    ('root', None, (0, 0, 0), (0, -.15, 0)),
    ('hips', 'root', at(0, 790, 490), at(0, 690, 455)),
    ('chest', 'hips', at(0, 690, 455), at(0, 555, 495)),
    ('neck', 'chest', at(0, 520, 480), at(0, 522, 405)),
    ('neck2', 'neck', at(0, 522, 405), at(0, 564, 315)),
    ('head', 'neck2', at(0, 558, 290), at(0, 480, 255)),
    ('jaw', 'head', JAW, at(0, 450, 330)),
    ('ear.L', 'head', at(46, 550, 212), at(85, 584, 186)),
    ('whisk1.L', 'head', at(47, 478, 312), at(100, 550, 328)),
    ('whisk2.L', 'whisk1.L', at(100, 550, 328), at(150, 640, 301)),
    ('tail1', 'hips', at(0, 815, 508), at(0, 865, 526)),
    ('tail2', 'tail1', at(0, 865, 526), at(0, 916, 492)),
    ('tail3', 'tail2', at(0, 916, 492), at(0, 924, 435)),
    ('tail4', 'tail3', at(0, 924, 435), at(0, 884, 345)),
    ('plume', 'tail4', at(0, 884, 342), at(0, 920, 272)),
    ('arm.L', 'chest', at(44, 558, 495), at(54, 574, 548)),
    ('fore.L', 'arm.L', at(54, 574, 548), at(54, 548, 622)),
    ('hand.L', 'fore.L', at(54, 548, 622), at(54, 505, 644)),
    ('thigh.L', 'hips', at(56, 780, 505), at(74, 782, 556)),
    ('shin.L', 'thigh.L', at(74, 782, 556), at(81, 815, 602)),
    ('hock.L', 'shin.L', at(81, 815, 602), at(86, 795, 630)),
    ('foot.L', 'hock.L', at(86, 795, 630), at(88, 748, 645)),
]

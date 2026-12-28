"""Three-Tailed Spirit Fox Mount (Tam Vi Ho, mount_7000005).

Sturdy, broad-backed wolf-sized riding spirit fox with warm ivory-cream winter coat,
ink-charcoal lower legs/paws/shoulder mantle, dark forest-teal & antique-gold brocade
riding saddlecloth, bronze chest collar & spirit bell, and EXACTLY THREE huge plush
sweeping rearward tails with graceful celadon-jade & pale-gold cloud-swirl tips.
Numbers read off design.jpg (567 px = 1 m, total height ~1.20 m, saddle back at z = 0.69 m).
"""
import numpy as np
from field import tube, ball, blend, carve, mirror, turn_x, step, stroke

NAME = 'ink_mount_three_tail_fox'
TRIANGLES = 10000
TEX_SIZE = 1024

BOUNDS = ((0, -.82, -.01), (.62, 1.22, 1.26))
JAW_OPEN = 7.
JAW = (0, -.52, .88)
LIP = .885
LEG_X = .112

CLIPS = ('Idle', 'Walk', 'Run')
GAME_CLIPS = {'stand': 'Idle', 'walk': 'Walk'}
SPRINGS = ('ear.L', 'ear.R')
EMIT = ('jade_glow',)
ROUGH = {
    'ivory': .88, 'cream': .88, 'ink': .86, 'saddle': .72,
    'gold': .34, 'gold_dark': .42, 'jade': .60, 'jade_glow': .28,
    'nose': .30, 'mouth': .44, 'tongue': .34, 'tooth': .24,
}

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    ivory='efe7d7', cream='dfd4be', ink='383b42', saddle='264b48',
    gold='cba454', gold_dark='7c6028', jade='9cc49e', jade_glow='c2e4b8',
    nose='1f2228', mouth='642e3c', tongue='c46c7c', tooth='f6f2e8', line='1c1e24',
).items()}

GUM = [(0, -.53, .872, .042), (0, -.62, .874, .032), (0, -.70, .878, .022)]
INNER = [(.075, -.46, 1.03, .024), (.098, -.44, 1.10, .016), (.115, -.43, 1.16, .005)]


def torso(P):
    """Broad, sturdy riding-fox torso with long level back, deep chest, and embroidered saddle."""
    body = tube(P, [
        (0, -.34, .56, .168),
        (0, -.14, .55, .165),
        (0,  .06, .56, .162),
        (0,  .26, .56, .165),
        (0,  .40, .54, .150),
    ], 1.10, (0, 0, 1))
    neck = tube(P, [
        (0, -.32, .59, .148),
        (0, -.40, .73, .128),
        (0, -.46, .88, .108),
    ], 1.10, (1, 0, 0))
    # Ornate riding saddlecloth draped smoothly over the level back.
    saddle = tube(P, [
        (0, -.14, .58, .178),
        (0,  .04, .58, .176),
        (0,  .22, .58, .176),
    ], 1.04, (0, 0, 1))
    saddle = carve(saddle, .39 - P[:, 2], .012)
    # Antique-gold chest harness & hanging bronze spirit bell sculpted cleanly onto chest!
    collar = tube(P, [
        (.13, -.26, .62, .034),
        (.09, -.42, .50, .036),
        (0.0, -.51, .43, .038),
    ])
    bell = ball(P, (0, -.525, .38), (.042, .038, .046))
    d = blend(body, neck, .055)
    d = blend(d, saddle, .016)
    return blend(d, blend(collar, bell, .012), .016)


def ruff(P):
    """Lush thick winter-fox chest ruff & swept shoulder-nape hackles."""
    chest_fur = tube(P, [
        (0, -.44, .82, .118),
        (0, -.48, .64, .136),
        (0, -.44, .44, .112),
        (0, -.36, .30, .044),
    ], 1.20, (0, -1, .15))
    nape = tube(P, [
        (0, -.41, .95, .092),
        (0, -.30, .84, .112),
        (0, -.18, .73, .096),
        (0, -.08, .66, .042),
    ], 1.25, (0, 1, .2))
    return blend(chest_fur, nape, .022)


def upper(P):
    """Regal broad-cheeked spirit fox head with sleek pointed muzzle."""
    d = ball(P, (0, -.50, .93), (.118, .138, .112))
    d = blend(d, ball(P, (.075, -.52, .895), (.072, .082, .058)), .032)
    snout = tube(P, [
        (0, -.56, .902, .068),
        (0, -.67, .895, .046),
        (0, -.76, .892, .026),
    ], 1.05)
    snout = carve(snout, P[:, 2] - LIP, .008)
    return blend(d, snout, .036)


def jaw_rest(P):
    return carve(tube(P, GUM), LIP - .002 - P[:, 2], .007)


def jaw(P):
    return jaw_rest(turn_x(P, JAW, -JAW_OPEN))


def ears(P):
    """Tall dark-tipped spirit fox ears angled slightly outward."""
    d = tube(P, [
        (.068, -.46, 1.00, .062),
        (.095, -.44, 1.10, .042),
        (.118, -.42, 1.21, .007),
    ], 1.50, (.22, -1, .08))
    return carve(d, tube(P, INNER, 1.35, (.22, -1, .08)), .005)


def foot(P, x, y):
    d = ball(P, (x, y, .046), (.056, .070, .046))
    for k, out in ((-1, .006), (0, -.012), (1, .006)):
        d = blend(d, ball(P, (x + k * .028, y - .048 + out, .034), (.023, .035, .029)), .007)
    return np.maximum(d, -P[:, 2])


def front_leg(P):
    d = tube(P, [
        (.110, -.32, .52, .088),
        (.112, -.32, .32, .068),
        (.112, -.33, .16, .052),
        (.112, -.34, .05, .048),
    ])
    return blend(d, foot(P, .112, -.36), .026)


def hind_leg(P):
    d = tube(P, [
        (.106, .34, .52, .104),
        (.114, .29, .33, .076),
        (.118, .40, .18, .054),
        (.114, .38, .05, .048),
    ])
    return blend(d, foot(P, .114, .36), .026)


def tail(P):
    """EXACTLY THREE lush sweeping rearward tails with gracefully tapered fox-plume tips.

    Center tail sweeps up and back; twin side tails sweep wide & lower behind the haunches,
    matching both the side fan and back silhouette while keeping the saddle completely open!
    """
    t_center = tube(P, [
        (0.0, .42, .57, .078),
        (0.0, .59, .73, .128),
        (0.0, .76, .93, .142),
        (0.0, .90, 1.09, .092),
        (0.0, .94, 1.19, .016),
    ], 1.20, (0, 1, .2))
    t_side = tube(P, [
        (.06, .42, .52, .074),
        (.21, .60, .48, .122),
        (.35, .80, .50, .132),
        (.42, .98, .58, .088),
        (.41, 1.10, .68, .015),
    ], 1.20, (.35, 1, 0))
    return blend(t_center, t_side, .028)


NOSE = ((0, -.762, .896), (.020, .014, .014))


def nose(P):
    return ball(P, *NOSE)


def tongue(P):
    return tube(turn_x(P, JAW, -JAW_OPEN), [(0, -.54, .880, .016), (0, -.61, .882, .014), (0, -.67, .880, .010)], 2.0, (0, 0, 1))


FANGS = []
PARTS = []


def shape(P):
    d = blend(torso(P), front_leg(P), .042)
    d = blend(d, hind_leg(P), .042)
    d = blend(d, tail(P), .030)
    d = blend(d, ruff(P), .020)
    head = blend(upper(P), ears(P), .016)
    d = blend(d, head, .020)
    d = blend(d, jaw(P), .010)
    return np.maximum(blend(d, tongue(P), .004), -P[:, 2])


def owners(P):
    return np.stack([torso(P), front_leg(P), hind_leg(P), tail(P), ruff(P), ruff(P), upper(P), ears(P), upper(P), jaw(P)]).argmin(0)


REACH = [
    ['hips', 'chest', 'neck'],
    ['chest', 'arm', 'fore', 'hand'],
    ['hips', 'thigh', 'shin', 'hock', 'foot'],
    ['hips', 'tail1', 'tail2', 'tail3', 'tail4', 'tail_a1', 'tail_a2', 'tail_a3'],
    ['chest', 'neck'],
    ['chest', 'neck'],
    ['head'],
    ['head', 'ear'],
    ['head'],
    ['jaw'],
]

EYE = dict(
    centre=(.074, -.615, .938), out=(.52, -.85, .06), wide=.034, tall=.020, lift=.0016,
    lid='ivory', pupil=.46, emit=True,
    iris=((.12, .40, .28), (.50, .92, .68), (.26, .68, .48)),
    glint=(.95, 1.0, .94),
)


def mix(c, name, amount):
    return c + (COLORS[name] - c) * np.clip(amount, 0, 1)[:, None]


def paint(P):
    P = mirror(P)
    x, y, z = P.T
    o = owners(P)
    c = np.repeat(COLORS['ivory'][None], len(P), 0)

    # Rich warm parchment-cream shading across flanks, belly, thighs, and lower ruff.
    c = mix(c, 'cream', step(0, .58 - z, .075) * ((o == 0) | (o == 1) | (o == 2) | (o == 4)))

    # Soft charcoal-ink shoulder mantle, lower paws/wrists, and ear tips!
    mantle = step(0, -.14 - y, .035) * step(0, y + .34, .035) * step(0, z - .50, .035) * (o == 0)
    c = mix(c, 'ink', mantle * .82)
    c = mix(c, 'ink', step(0, .21 - z, .028) * ((o == 1) | (o == 2)))
    c = mix(c, 'ink', step(0, z - 1.09, .018) * (o == 7))

    # Ornate dark forest-teal & antique-gold brocade riding saddlecloth (-0.17 < y < 0.25, z > 0.40)!
    in_saddle = (o == 0) & (y > -.17) & (y < .25) & (z > .40)
    outer_border = in_saddle & ((np.abs(y - .04) > .178) | (z < .432))
    mountain_gold = in_saddle & (np.abs((z - .53) - .042 * np.sin((y - .04) * 20)) < .012) & (np.abs(y - .04) < .16)
    c = mix(c, 'saddle', in_saddle * 1.0)
    c = mix(c, 'gold', np.maximum(outer_border, mountain_gold * .90))

    # Continuous antique-gold chest harness & hanging bronze spirit bell across BOTH torso & chest ruff!
    bell_d = np.hypot(x, np.hypot(y + .525, z - .38))
    col_d = np.abs(z - (.385 + .65 * np.maximum(0.0, y + .52)))
    on_chest = (o == 0) | (o == 4)
    c = mix(c, 'gold', step(0, .028 - col_d, .005) * on_chest * (y < -.16) * (y > -.56) * (z > .35) * (z < .68))
    c = mix(c, 'gold', step(0, .050 - bell_d, .004) * on_chest)

    # Three plush tails: charcoal ink root -> warm ivory-cream body -> delicate celadon-jade & thin gold tips!
    t_root = step(0, .58 - y, .050) * (o == 3)
    # Use distance along each tail cleanly so only the outer ~25% of each plume turns celadon-jade!
    dist_tip = (y - .86) + np.maximum(0, z - .96) * .75 + np.maximum(0, x - .32) * .60
    t_tip = step(0, dist_tip, .040) * (o == 3)
    t_gold_edge = step(0, .014 - np.abs(dist_tip + .010), .006) * (o == 3)
    c = mix(c, 'cream', (o == 3) * .35)
    c = mix(c, 'ink', t_root * .85)
    c = mix(c, 'jade', t_tip * .85)
    c = mix(c, 'jade_glow', step(0, dist_tip - .09, .035) * (o == 3) * .45)
    c = mix(c, 'gold', t_gold_edge * .90)

    # Delicate upward-flicked ink eyelash accent behind eye + pale-gold forehead spirit rune!
    streak = stroke(y, z, [(-.59, .936, .0035), (-.55, .942, .0040), (-.52, .948, .0020)])
    c = mix(c, 'ink', step(0, .0018 - streak, .0012) * (o == 6) * (x > .078))
    rune = stroke(x, z - .995, [(0, -.024, .006), (.014, .002, .006), (0, .028, .006)])
    c = mix(c, 'gold', step(0, .002 - rune, .0015) * (o == 6) * (y < -.52))

    # Mouth, tongue, nose
    q = turn_x(P, JAW, -JAW_OPEN)
    c = mix(c, 'mouth', ((o == 6) & (tube(P, GUM) < -.004) & (z < LIP + .004)) * 1.)
    c = mix(c, 'mouth', ((o == 9) & (q[:, 2] > LIP - .0045)) * 1.)
    c = mix(c, 'tongue', step(0, .001 - tongue(P)))
    c = mix(c, 'nose', step(0, .0015 - nose(P)))
    return c


BONES = [
    ('root', None, (0, 0, 0), (0, -.15, 0)),
    ('hips', 'root', (0, .34, .55), (0, .04, .56)),
    ('chest', 'hips', (0, .04, .56), (0, -.32, .57)),
    ('neck', 'chest', (0, -.32, .57), (0, -.46, .88)),
    ('head', 'neck', (0, -.46, .88), (0, -.70, .90)),
    ('jaw', 'head', JAW, (0, -.70, .84)),
    ('ear.L', 'head', (.072, -.46, 1.01), (.116, -.42, 1.20)),
    ('tail1', 'hips', (0, .42, .57), (0, .59, .73)),
    ('tail2', 'tail1', (0, .59, .73), (0, .76, .93)),
    ('tail3', 'tail2', (0, .76, .93), (0, .90, 1.09)),
    ('tail4', 'tail3', (0, .90, 1.09), (0, .94, 1.19)),
    ('tail_a1.L', 'hips', (.06, .42, .52), (.21, .60, .48)),
    ('tail_a2.L', 'tail_a1.L', (.21, .60, .48), (.36, .82, .52)),
    ('tail_a3.L', 'tail_a2.L', (.36, .82, .52), (.41, 1.09, .67)),
    ('arm.L', 'chest', (.110, -.32, .52), (.112, -.32, .30)),
    ('fore.L', 'arm.L', (.112, -.32, .30), (.112, -.34, .11)),
    ('hand.L', 'fore.L', (.112, -.34, .11), (.112, -.42, .03)),
    ('thigh.L', 'hips', (.106, .34, .52), (.114, .29, .32)),
    ('shin.L', 'thigh.L', (.114, .29, .32), (.118, .40, .18)),
    ('hock.L', 'shin.L', (.118, .40, .18), (.114, .38, .08)),
    ('foot.L', 'hock.L', (.114, .38, .08), (.114, .30, .03)),
]

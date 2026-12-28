"""Nine-Tail Wood Spirit Fox (Ho Ly, id 501, Elite). Full seamless organic SDF following fox-spirit.png."""
import numpy as np
from field import tube, ball, blend, carve, mirror, turn_x, step, stroke

NAME = 'ink_fox_spirit'
TRIANGLES = 12000
TEX_SIZE = 2048

# Normalized ~1.35m height (standard quadruped hip at 0.50m for tight foot-plant IK),
# scaled to 2.50m by models.json.
BOUNDS = ((0, -.66, -.01), (.76, .88, 1.46))
JAW_OPEN = 15.
JAW = (0, -.36, .79)
LIP = .795
LEG_X = .095

CLIPS = ('Idle', 'Walk', 'Run', 'Bite', 'Howl', 'Death')
GAME_CLIPS = {'stand': 'Idle', 'walk': 'Walk', 'attack': 'Bite', 'spell': 'Howl', 'death': 'Death'}
SPRINGS = ('ear.L', 'ear.R')
EMIT = ('jade_glow',)
ROUGH = {'white': .86, 'ink': .86, 'gold': .34, 'gold_dark': .40, 'jade': .68, 'jade_glow': .26,
         'vine': .66, 'nose': .30, 'mouth': .42, 'tongue': .30, 'tooth': .22}

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    white='f0f0ec', shade='c3c5cd', ink='242730', gold='d4b05c', gold_dark='8c6a2b',
    jade='a2ecd0', jade_glow='7df5cc', vine='5e8c68',
    nose='1a1c22', mouth='6e2c3e', tongue='cf6d7e', tooth='f8f6ef', line='181a22',
).items()}

GUM = [(0, -.37, .778, .042), (0, -.44, .780, .030), (0, -.50, .784, .020)]
INNER = [(.062, -.362, .94, .024), (.084, -.338, 1.03, .018), (.096, -.308, 1.10, .008)]


def torso(P):
    """Slender agile fox torso with elegant S-curve high arched neck."""
    d = tube(P, [(0, -.20, .53, .122), (0, -.04, .515, .098), (0, .13, .530, .074), (0, .27, .51, .100)])
    neck = tube(P, [(0, -.18, .55, .108), (0, -.27, .67, .076), (0, -.29, .81, .068)])
    # Sculpted antique-gold collar & hanging bell seamlessly built into neck silhouette!
    collar = tube(P, [(.09, -.24, .65, .026), (.07, -.32, .61, .028), (0, -.36, .58, .030)])
    bell = ball(P, (0, -.375, .51), (.042, .042, .048))
    return blend(blend(d, neck, .045), blend(collar, bell, .015), .015)


def ruff(P):
    """Swept moon-white fox chest ruff & ink nape sweep."""
    d = tube(P, [(0, -.32, .56, .070), (0, -.34, .47, .070), (0, -.29, .36, .012)], 1.2, (0, -1, .2))
    d = blend(d, tube(P, [(.05, -.30, .54, .050), (.09, -.30, .45, .042), (.10, -.25, .37, .010)], 1.2, (.4, -1, .2)), .008)
    for lock in ([(0, -.24, .92, .050), (0, -.14, .84, .052), (0, -.05, .79, .010)], [(0, -.22, .80, .055), (0, -.10, .70, .056), (0, .02, .64, .010)],
                 [(.05, -.24, .86, .042), (.07, -.15, .77, .044), (.09, -.06, .71, .009)]):
        d = blend(d, tube(P, lock), .010)
    return d


def upper(P):
    d = ball(P, (0, -.33, .845), (.105, .125, .105))
    d = blend(d, ball(P, (.062, -.36, .815), (.062, .075, .052)), .030)
    for z, far in ((.815, .185), (.775, .165)):                 # Cheek tufts give the narrow fox mask.
        d = blend(d, tube(P, [(.060, -.36, z, .048), (.125, -.30, z - .005, .028), (far, -.25, z + .012, .007)], 1.3, (.3, -1, 0)), .012)
    snout = tube(P, [(0, -.38, .815, .054), (0, -.47, .806, .037), (0, -.540, .802, .026)], 1.0)
    snout = carve(snout, P[:, 2] - LIP, .008)
    return blend(d, snout, .035)


def jaw_rest(P):
    return carve(tube(P, GUM), LIP - .002 - P[:, 2], .007)


def jaw(P):
    return jaw_rest(turn_x(P, JAW, -JAW_OPEN))


def ears(P):
    """Tall pointed xianxia spirit-fox ears."""
    d = tube(P, [(.058, -.31, .91, .060), (.082, -.29, 1.03, .044), (.098, -.27, 1.13, .034), (.104, -.255, 1.20, .021)], 1.15, (.25, -1, .08))
    return carve(d, tube(P, INNER, 1.35, (.25, -1, .08)), .005)


def foot(P, x, y):
    d = ball(P, (x, y, .036), (.042, .056, .036))
    for k, out in ((-1, .004), (0, -.010), (1, .004)):
        d = blend(d, ball(P, (x + k * .022, y - .040 + out, .026), (.017, .028, .024)), .006)
    return np.maximum(d, -P[:, 2])


def front_leg(P):
    d = tube(P, [(.082, -.19, .49, .064), (.090, -.18, .31, .038), (.094, -.18, .15, .028), (.094, -.18, .05, .029)])
    return blend(d, foot(P, .094, -.20), .022)


def hind_leg(P):
    d = tube(P, [(.080, .24, .48, .084), (.094, .19, .33, .052), (.100, .29, .19, .030), (.096, .26, .05, .029)])
    return blend(d, foot(P, .096, .24), .022)


def tail(P):
    """Five lush cloud-fan tails sweeping skyward (center + 2 mirrored pairs -> 5 distinct plumes!)."""
    # Each plume starts thin, swells into a cloud and ends in a hooked flame.
    t0 = tube(P, [(0, .29, .50, .045), (0, .46, .66, .085), (0, .61, .92, .160), (0, .63, 1.15, .130), (0, .54, 1.33, .050), (0, .42, 1.39, .008)], 1.15, (0, 1, 0))
    t1 = tube(P, [(.04, .30, .49, .042), (.16, .46, .63, .082), (.31, .59, .84, .145), (.41, .61, 1.03, .115), (.50, .53, 1.17, .045), (.60, .45, 1.19, .008)], 1.15, (.2, 1, 0))
    t2 = tube(P, [(.06, .30, .47, .038), (.24, .43, .53, .075), (.42, .52, .65, .125), (.54, .53, .78, .098), (.63, .47, .89, .040), (.70, .40, .89, .008)], 1.15, (.35, 1, 0))
    web = ball(P, (.10, .43, .62), (.20, .075, .13))
    return blend(blend(blend(t0, web, .02), t1, .012), t2, .012)

NOSE = ((0, -.560, .810), (.017, .014, .013))


def nose(P):
    return ball(P, *NOSE)


def tongue(P):
    return tube(turn_x(P, JAW, -JAW_OPEN), [(0, -.38, .788, .016), (0, -.44, .790, .014), (0, -.48, .788, .010)], 2.0, (0, 0, 1))


FANGS = [
    ((.018, -.49, .795), (.018, -.492, .774), .006, 'head'),
    ((.012, -.48, .782), (.012, -.482, .798), .005, 'jaw'),
]

# Gold cheek filigree & living jade vine anklets on all 4 legs!
PARTS = [
    dict(line=[(.075, -.34, .88, .010), (.115, -.32, .95, .009), (.105, -.30, 1.02, .004)],
         colours=('gold_dark', 'gold'), bones=('head',), rough=.32, rings=0, steps=4),
    dict(line=[(.094, -.22, .11, .010), (.135, -.18, .15, .009), (.094, -.14, .19, .008), (.058, -.18, .22, .005)],
         colours=('vine', 'jade'), bones=('fore',), rough=.62, rings=0, steps=5),
    dict(line=[(.096, .22, .11, .010), (.135, .26, .15, .009), (.096, .30, .19, .008), (.060, .26, .22, .005)],
         colours=('vine', 'jade'), bones=('hock',), rough=.62, rings=0, steps=5),
]


def shape(P):
    d = blend(torso(P), front_leg(P), .035)
    d = blend(d, hind_leg(P), .035)
    d = blend(d, tail(P), .028)
    d = blend(d, ruff(P), .016)
    head = blend(upper(P), ears(P), .016)
    d = blend(d, head, .018)
    d = blend(d, jaw(P), .010)
    return np.maximum(blend(d, tongue(P), .004), -P[:, 2])


def owners(P):
    return np.stack([torso(P), front_leg(P), hind_leg(P), tail(P), ruff(P), ruff(P), upper(P), ears(P), upper(P), jaw(P)]).argmin(0)


REACH = [
    ['hips', 'chest', 'neck'],
    ['chest', 'arm', 'fore', 'hand'],
    ['hips', 'thigh', 'shin', 'hock', 'foot'],
    ['hips', 'tail1', 'tail2', 'tail3', 'tail4', 'tail_a1', 'tail_a2', 'tail_a3', 'tail_b1', 'tail_b2', 'tail_b3'],
    ['chest', 'neck'],
    ['chest', 'neck'],
    ['head'],
    ['head', 'ear'],
    ['head'],
    ['jaw'],
]

EYE = dict(
    centre=(.067, -.430, .851), out=(.52, -.85, .06), wide=.033, tall=.016, lift=.0016, slant=.40,
    lid='white', pupil=.45, emit=True,
    iris=((.14, .44, .34), (.54, .98, .82), (.30, .78, .64)),
    glint=(.92, 1.0, .96),
)


def mix(c, name, amount):
    return c + (COLORS[name] - c) * np.clip(amount, 0, 1)[:, None]


def paint(P):
    P = mirror(P)
    x, y, z = P.T
    o = owners(P)
    c = np.repeat(COLORS['white'][None], len(P), 0)

    # Ink-black dorsal saddle on back & nape + glowing jade meridian on each flank!
    c = mix(c, 'ink', step(0, z - (.515 - .08 * np.abs(y)), .010) * (o == 0) * (y > -.16))
    c = mix(c, 'ink', ((o == 4) & (y > -.24)) * 1.)
    # Antique gold collar & hanging bell on chest/neck
    bell_d = np.hypot(x, np.hypot(y + .375, z - .51))
    collar_d = np.abs(z - (.62 - .12 * (y + .30)))
    c = mix(c, 'gold', step(0, .052 - bell_d, .004) * (o == 0))
    c = mix(c, 'gold', step(0, .030 - collar_d, .004) * (o == 0) * (y < -.20) * (y > -.39))

    # Glowing jade flank meridian line
    merid = stroke(y, z, [(-.08, .52, .007), (.02, .50, .009), (.14, .53, .009), (.25, .49, .006)])
    c = mix(c, 'jade_glow', step(0, .002 - merid, .0015) * (o == 0) * (x > .055))

    # The saddle runs down over the hips and shoulders in brush waves
    drip = .425 + .030 * np.sin(38 * y) + .55 * np.maximum(x - .10, 0)
    c = mix(c, 'ink', step(0, z - drip, .014) * (o == 2))
    # Ink-black paws & tall ear tips
    c = mix(c, 'ink', step(0, .14 - z, .012) * ((o == 1) | (o == 2)))
    c = mix(c, 'ink', step(0, z - 1.03, .014) * (o == 7))

    # Five cloud-fan tails: ink-black root -> moon-white body -> luminous pale jade glow tips!
    far = np.sqrt(x ** 2 + (y - .30) ** 2 + (z - .50) ** 2)
    curls = [[(-.05, .70, .010), (-.09, .86, .022), (-.03, 1.00, .026), (.05, .95, .020), (.03, .87, .010)],
             [(.20, .66, .010), (.24, .80, .020), (.33, .90, .024), (.40, .84, .018), (.36, .77, .009)],
             [(.28, .52, .009), (.37, .60, .017), (.47, .68, .020), (.53, .62, .014), (.48, .57, .007)]]
    for curl in curls:
        c = mix(c, 'shade', step(0, -stroke(x, z, curl), .004) * (o == 3))
    t_root = step(0, .27 + .035 * np.sin(26 * x + 14 * z) - far, .030) * (o == 3)
    t_tip = step(0, far + .20 * x - .74, .060) * (o == 3)
    c = mix(c, 'ink', t_root)
    c = mix(c, 'jade', t_tip)
    c = mix(c, 'jade_glow', step(0, far + .20 * x - .86, .035) * (o == 3) * .55)

    # Glowing jade lotus-flower forehead rune
    rune = stroke(x, z - .900, [(0, -.020, .006), (.012, 0, .007), (0, .022, .006)])
    c = mix(c, 'jade_glow', step(0, .002 - rune, .0015) * (o == 6) * (y < -.38))

    # Mouth, tongue, nose
    q = turn_x(P, JAW, -JAW_OPEN)
    c = mix(c, 'mouth', ((o == 6) & (tube(P, GUM) < -.004) & (z < LIP + .004)) * 1.)
    c = mix(c, 'mouth', ((o == 9) & (q[:, 2] > LIP - .0045)) * 1.)
    c = mix(c, 'tongue', step(0, .001 - tongue(P)))
    c = mix(c, 'nose', step(0, .0015 - nose(P)))
    return c


BONES = [
    ('root', None, (0, 0, 0), (0, -.15, 0)),
    ('hips', 'root', (0, .24, .50), (0, .02, .50)),
    ('chest', 'hips', (0, .02, .50), (0, -.18, .54)),
    ('neck', 'chest', (0, -.18, .54), (0, -.28, .78)),
    ('head', 'neck', (0, -.28, .78), (0, -.46, .82)),
    ('jaw', 'head', JAW, (0, -.50, .74)),
    ('ear.L', 'head', (.060, -.31, .93), (.096, -.27, 1.18)),
    ('tail1', 'hips', (0, .30, .50), (0, .44, .62)),
    ('tail2', 'tail1', (0, .44, .62), (0, .58, .88)),
    ('tail3', 'tail2', (0, .58, .88), (0, .62, 1.14)),
    ('tail4', 'tail3', (0, .62, 1.14), (0, .56, 1.34)),
    ('tail_a1.L', 'hips', (.04, .30, .49), (.16, .45, .60)),
    ('tail_a2.L', 'tail_a1.L', (.16, .45, .60), (.29, .58, .84)),
    ('tail_a3.L', 'tail_a2.L', (.29, .58, .84), (.36, .58, 1.20)),
    ('tail_b1.L', 'hips', (.06, .30, .48), (.24, .42, .54)),
    ('tail_b2.L', 'tail_b1.L', (.24, .42, .54), (.40, .50, .70)),
    ('tail_b3.L', 'tail_b2.L', (.40, .50, .70), (.50, .48, .98)),
    ('arm.L', 'chest', (.090, -.18, .49), (.094, -.18, .28)),
    ('fore.L', 'arm.L', (.094, -.18, .28), (.094, -.18, .10)),
    ('hand.L', 'fore.L', (.094, -.18, .10), (.094, -.26, .03)),
    ('thigh.L', 'hips', (.086, .24, .48), (.096, .20, .31)),
    ('shin.L', 'thigh.L', (.096, .20, .31), (.100, .28, .18)),
    ('hock.L', 'shin.L', (.100, .28, .18), (.096, .26, .08)),
    ('foot.L', 'hock.L', (.096, .26, .08), (.096, .18, .03)),
]

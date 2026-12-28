"""Grove Guardian Demon Bear (Gau Ho Lam, id 101). Full seamless organic SDF following grove-guard.png."""
import numpy as np
from field import tube, ball, blend, carve, mirror, turn_x, step, stroke

NAME = 'ink_grove_guard'
TRIANGLES = 8200
TEX_SIZE = 1024

# Built in normalized ~1.12m bear scale so motion.py quadruped foot-plant IK hits <= 12mm error!
# models.json scales cleanly to 2.65m in-game.
BOUNDS = ((0, -.70, -.01), (.56, .68, 1.22))
JAW_OPEN = 16.
JAW = (0, -.42, .67)
LIP = .665
LEG_X = .23

CLIPS = ('Idle', 'Walk', 'RearSwipe', 'Roar', 'Death')
GAME_CLIPS = {'stand': 'Idle', 'walk': 'Walk', 'attack': 'RearSwipe', 'spell': 'Roar', 'death': 'Death'}
EMIT = ('jade_glow',)
ROUGH = {'cream': .88, 'ink': .86, 'moss': .90, 'moss_dark': .90, 'bark': .74, 'bark_dark': .78,
         'jade_glow': .28, 'horn': .36, 'horn_dark': .42, 'nose': .32, 'mouth': .42, 'tongue': .30, 'tooth': .22, 'claw': .34}

COLORS = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for k, v in dict(
    cream='ddddd6', ink='24272d', moss='3b4834', moss_dark='263022',
    bark='6e5b48', bark_dark='44382c', jade_glow='7df5cc',
    horn='8adcb8', horn_dark='447864',
    nose='1a1c22', mouth='6e2c3e', tongue='cf6d7e', tooth='f8f6ef', claw='1b1d22', line='16181e',
).items()}

GUM = [(0, -.43, .645, .062), (0, -.49, .645, .048), (0, -.54, .650, .036)]
INNER = [(.180, -.47, .915, .030), (.200, -.47, .945, .022)]


def torso(P):
    """Massive hulking bear barrel & mountain-high shoulders."""
    d = tube(P, [(0, -.26, .66, .275), (0, -.04, .65, .285), (0, .18, .58, .255), (0, .38, .52, .220)])
    hump = ball(P, (0, -.18, .82), (.26, .24, .20))
    return blend(d, hump, .08)


LOCKS = [
    [(0, -.40, .93, .065), (0, -.26, 1.03, .095), (0, -.06, 1.05, .090), (0, .12, .99, .062), (0, .24, 1.03, .012)],
    [(.10, -.38, .92, .060), (.16, -.22, 1.00, .090), (.19, -.02, 1.00, .085), (.19, .15, .93, .055), (.20, .25, .97, .012)],
    [(.19, -.36, .85, .060), (.29, -.22, .90, .088), (.34, -.04, .88, .080), (.36, .10, .81, .050), (.40, .18, .85, .012)],
    [(.20, -.38, .73, .058), (.31, -.27, .75, .082), (.38, -.12, .73, .072), (.41, .01, .66, .045), (.46, .07, .70, .012)],
    [(.16, -.41, .62, .050), (.26, -.35, .61, .068), (.34, -.27, .57, .052), (.40, -.25, .60, .012)],
]

def mane(P):
    """Moss mane: thick locks swept back from the cheeks and brow, each ending in a hooked curl. The face stays bare."""
    d = blend(ball(P, (0, -.10, .84), (.32, .27, .19)), ball(P, (0, -.28, .76), (.26, .16, .19)), .05)
    for r in LOCKS:
        d = blend(d, tube(P, r), .014)
    return d

def bark_armor(P):
    """Overlapping bark plates: chest shield, shoulder guards and three rows down the back."""
    d = ball(P, (0, -.42, .55), (.20, .095, .10))
    for centre, radii in (((0, -.40, .45), (.145, .085, .115)), ((.32, -.24, .55), (.085, .17, .115)), ((.345, -.24, .44), (.062, .135, .115)),
                          ((.13, .20, .80), (.20, .15, .075)), ((.17, .32, .72), (.19, .14, .085)), ((.18, .43, .61), (.16, .12, .10))):
        d = blend(d, ball(P, centre, radii), .004)
    return d

def upper(P):
    """Stern Chinese stone-guardian lion-bear head with thick furrowed brow & heavy cheeks."""
    d = ball(P, (0, -.42, .77), (.190, .175, .165))
    d = blend(d, ball(P, (.10, -.46, .74), (.095, .095, .080)), .045)
    brow = tube(P, [(0, -.555, .800, .040), (.075, -.555, .826, .052), (.150, -.490, .868, .046), (.200, -.42, .885, .014)], 1.05)
    snout = tube(P, [(0, -.46, .715, .105), (0, -.55, .708, .088), (0, -.605, .706, .070)], 1.0)
    snout = carve(snout, P[:, 2] - LIP, .010)
    return blend(blend(d, brow, .028), snout, .040)


def jaw_rest(P):
    return carve(tube(P, GUM), LIP - .002 - P[:, 2], .009)


def jaw(P):
    return jaw_rest(turn_x(P, JAW, -JAW_OPEN))


def ears(P):
    d = ball(P, (.185, -.43, .925), (.068, .042, .066))
    return carve(d, tube(P, INNER, 1.4, (.3, -1, 0)), .008)


def foot(P, x, y):
    d = ball(P, (x, y, .058), (.115, .125, .062))
    for k, out in ((-1, .01), (0, -.018), (1, .01)):
        d = blend(d, ball(P, (x + k * .058, y - .078 + out, .046), (.038, .052, .044)), .010)
    return np.maximum(d, -P[:, 2])


def front_leg(P):
    d = tube(P, [(.22, -.24, .62, .155), (.26, -.24, .40, .125), (.25, -.24, .20, .102), (.24, -.25, .07, .098)])
    return blend(d, foot(P, .24, -.28), .035)


def hind_leg(P):
    d = tube(P, [(.20, .28, .54, .158), (.23, .24, .36, .122), (.24, .32, .20, .094), (.22, .28, .07, .090)])
    return blend(d, foot(P, .22, .24), .035)


def tail(P):
    return tube(P, [(0, .42, .50, .085), (0, .52, .45, .068), (0, .57, .38, .038)])


NOSE = ((0, -.662, .742), (.046, .028, .030))


def nose(P):
    return ball(P, *NOSE)


def tongue(P):
    return tube(turn_x(P, JAW, -JAW_OPEN), [(0, -.44, .658, .026), (0, -.50, .660, .024), (0, -.54, .658, .018)], 2.0, (0, 0, 1))


FANGS = [
    ((.032, -.55, .676), (.033, -.555, .640), .012, 'head'),
    ((.022, -.535, .650), (.022, -.540, .682), .009, 'jaw'),
]

# Claws on all 4 heavy paws + ONE broken curved jade horn (asymmetric on left brow: x=0.065 -> note PARTS mirrors x>0;
# we place a single centered-slightly-angled broken crown horn at x=0 so it is truly ONE horn, matching grove-guard.png!).
PARTS = [
    dict(line=[(0, -.50, .87, .050), (0, -.56, .98, .045), (0, -.54, 1.09, .036), (0, -.47, 1.16, .022)],
         colours=('horn_dark', 'horn'), bones=('head',), rough=.36, rings=3, steps=5),
]
for own, lx, ly in (('hand', .24, -.28), ('foot', .22, .24)):
    PARTS += [dict(line=[(lx + k * .058, ly - .10 + out, .046, .016), (lx + k * .062, ly - .135 + out, .028, .012), (lx + k * .064, ly - .155 + out, .008, .004)],
                   colours=('claw', 'claw'), bones=(own,), rough=.32, rings=0) for k, out in ((-1, .01), (0, -.018), (1, .01))]


def shape(P):
    d = blend(torso(P), front_leg(P), .06)
    d = blend(d, hind_leg(P), .06)
    d = blend(d, tail(P), .03)
    d = blend(d, mane(P), .035)
    d = blend(d, bark_armor(P), .018)
    head = blend(upper(P), ears(P), .020)
    d = blend(d, head, .035)
    d = blend(d, jaw(P), .012)
    return np.maximum(blend(d, tongue(P), .004), -P[:, 2])


def owners(P):
    return np.stack([torso(P), front_leg(P), hind_leg(P), tail(P), mane(P), bark_armor(P), upper(P), ears(P), bark_armor(P), jaw(P)]).argmin(0)


REACH = [
    ['hips', 'chest', 'neck'],
    ['chest', 'arm', 'fore', 'hand'],
    ['hips', 'thigh', 'shin', 'hock', 'foot'],
    ['hips', 'tail1', 'tail2', 'tail3', 'tail4'],
    ['chest', 'neck', 'head'],
    ['hips', 'chest', 'arm'],
    ['head'],
    ['head', 'ear'],
    ['chest'],
    ['jaw'],
]

EYE = dict(
    centre=(.090, -.530, .772), out=(.42, -.90, .05), wide=.042, tall=.024, lift=.0020, slant=.42, ball='ink',
    lid='cream', pupil=.46, emit=True,
    iris=((.14, .44, .34), (.52, .98, .80), (.28, .76, .62)),
    glint=(.92, 1.0, .96),
)


def mix(c, name, amount):
    return c + (COLORS[name] - c) * np.clip(amount, 0, 1)[:, None]


def paint(P):
    P = mirror(P)
    x, y, z = P.T
    o = owners(P)
    c = np.repeat(COLORS['cream'][None], len(P), 0)

    # Moss-green cloud-curl mane (with darker recesses)
    c = mix(c, 'moss', (o == 4) * 1.)
    combed = np.sin(70 * z + 34 * x - 26 * y + 2.5 * np.sin(9 * y))
    c = mix(c, 'moss_dark', (o == 4) * (.35 * (z < .84) + .45 * step(.55, combed, .12)))
    # Bark armor plates with glowing jade qi swirl on shoulders!
    c = mix(c, 'bark', (o == 5) * 1.)
    plank = np.where(y > .05, x, y + x)
    grain = step(.72, np.sin(plank * 150. + 3 * np.sin(z * 22.)), .10)
    c = mix(c, 'bark_dark', (o == 5) * grain * .55)
    c = mix(c, 'moss', (o == 5) * step(.55, np.sin(x * 21 + 2) * np.sin(y * 19 + z * 16), .06) * .8)
    swirl = stroke(y + .25, z - .53, [(-.05, -.09, .006), (.01, -.05, .011), (.05, .01, .012), (.01, .05, .011), (-.03, .02, .008), (-.01, -.01, .005)])
    c = mix(c, 'jade_glow', step(0, .002 - swirl, .002) * (o == 5) * (x > .22))

    # Moon-white upper legs fading into ink-black lower legs & paws with flame-like ink wash!
    legs = (o == 1) | (o == 2)
    wave = .035 * np.sin((x + y) * 32.)
    c = mix(c, 'ink', step(0, (.29 + wave) - z, .012) * legs)
    c = mix(c, 'ink', (o == 3) * 1.)

    # Head: cream muzzle & brows, moss-dark crown & ears, glowing jade forehead rune!
    c = mix(c, 'bark', (o == 7) * .55)
    c = mix(c, 'moss_dark', step(0, z - .915 + .2 * (y + .42), .010) * (o == 6))
    socket = np.hypot((x - .092) / .070, (z - .772 - .30 * (x - .092)) / .044)
    c = mix(c, 'ink', step(0, .72 - socket, .08) * (o == 6) * (y < -.42) * .8)
    ridge = np.abs(z - (.806 + .42 * np.maximum(x - .02, 0))) < .030
    c = mix(c, 'bark', ridge * (o == 6) * (y < -.44) * (x > .012) * .38)
    rune = stroke(x, z - .835, [(0, -.028, .005), (.010, -.005, .008), (0, .020, .007), (0, .034, .004)])
    c = mix(c, 'jade_glow', step(0, .002 - rune, .002) * (o == 6) * (y < -.48))

    # Mouth, tongue, nose, paw lines
    q = turn_x(P, JAW, -JAW_OPEN)
    c = mix(c, 'mouth', ((o == 6) & (tube(P, GUM) < -.005) & (z < LIP + .005)) * 1.)
    c = mix(c, 'mouth', ((o == 9) & (q[:, 2] > LIP - .0055)) * 1.)
    c = mix(c, 'tongue', step(0, .001 - tongue(P)))
    c = mix(c, 'nose', step(0, .0015 - nose(P)))
    return c


BONES = [
    ('root', None, (0, 0, 0), (0, -.18, 0)),
    ('hips', 'root', (0, .28, .56), (0, .04, .62)),
    ('chest', 'hips', (0, .04, .62), (0, -.24, .68)),
    ('neck', 'chest', (0, -.24, .68), (0, -.36, .74)),
    ('head', 'neck', (0, -.36, .74), (0, -.54, .74)),
    ('jaw', 'head', JAW, (0, -.54, .63)),
    ('ear.L', 'head', (.14, -.38, .88), (.19, -.36, .95)),
    ('tail1', 'hips', (0, .40, .51), (0, .48, .47)),
    ('tail2', 'tail1', (0, .48, .47), (0, .54, .43)),
    ('tail3', 'tail2', (0, .54, .43), (0, .57, .39)),
    ('tail4', 'tail3', (0, .57, .39), (0, .59, .36)),
    ('arm.L', 'chest', (.22, -.24, .60), (.25, -.24, .38)),
    ('fore.L', 'arm.L', (.25, -.24, .38), (.24, -.24, .14)),
    ('hand.L', 'fore.L', (.24, -.24, .14), (.24, -.36, .04)),
    ('thigh.L', 'hips', (.20, .28, .54), (.23, .22, .36)),
    ('shin.L', 'thigh.L', (.23, .22, .36), (.24, .32, .22)),
    ('hock.L', 'shin.L', (.24, .32, .22), (.22, .30, .10)),
    ('foot.L', 'hock.L', (.22, .30, .10), (.22, .18, .04)),
]

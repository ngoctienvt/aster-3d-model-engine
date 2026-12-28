"""Humanoid martial-arts clips for bamboo yao and stone giants. Angles are degrees (X pitch, Y roll, Z yaw)."""
import numpy as np

FPS = 30
S = np.sin
C = np.cos
TAU = 2 * np.pi


def ease(t, a, b):
    k = np.clip((t - a) / max(b - a, 1e-6), 0, 1)
    return k * k * (3 - 2 * k)


def bump(t, a, b, c, d):
    return ease(t, a, b) * (1 - ease(t, c, d))


def _style(info):
    return info.get('motion_style', 'fist')


def idle(t, info=None):
    st = _style(info or {})
    b = S(TAU * t)
    b2 = S(TAU * t - .8)
    hunch = 24. if st == 'elder' else (10. if st == 'giant' else 4.)
    arm_out = 18. if st == 'giant' else 12.
    turn = {
        'hips': (hunch * .3, 0, 2.5 * b),
        'spine': (hunch * .5 + 1.8 * b, 0, -1.5 * b),
        'chest': (hunch * .4 + 2.0 * b, 0, -2.0 * b),
        'neck': (-hunch * .45 - 1.5 * b, 0, 2.0 * b2),
        'head': (-hunch * .35 + 1.8 * S(TAU * t - .5), 1.5 * b2, 2.5 * b),
        'arm.L': (8 + 3 * b, -arm_out - 2 * b, 6),
        'arm.R': (10 - 3 * b, arm_out + 2 * b, -6),
        'fore.L': (-26 - 4 * b, 0, 8),
        'fore.R': (-30 + 4 * b, 0, -8),
        'hand.L': (-6, 0, 0),
        'hand.R': (-6, 0, 0),
        'thigh.L': (-4, -3, 0), 'shin.L': (8, 0, 0), 'foot.L': (-4, 0, 0),
        'thigh.R': (-4, 3, 0), 'shin.R': (8, 0, 0), 'foot.R': (-4, 0, 0),
        'hair.L': (5 + 6 * b2, -4 - 3 * b, 4 * b),
        'hair.R': (5 + 6 * b2, 4 + 3 * b, -4 * b),
        'hair_c': (6 + 5 * b2, 0, 5 * b),
        'robe_f': (3 + 4 * b2, 0, 0),
        'robe_b': (-4 - 4 * b2, 0, 0),
    }
    if st == 'staff':
        turn['arm.R'] = (-10 + 2 * b, 12, -4)
        turn['fore.R'] = (-14 - 2 * b, 0, 6)
        turn['hand.R'] = (24, 0, 0)
    elif st == 'sword':
        turn['arm.R'] = (16 + 2 * b, 20, -12)
        turn['fore.R'] = (-20 - 3 * b, 0, -10)
    elif st == 'elder':
        turn['arm.R'] = (-22 + 2 * b, 10, -4)
        turn['fore.R'] = (-34, 0, 0)
        turn['arm.L'] = (14, -12, 8)
        turn['fore.L'] = (-38, 0, 12)
    elif st == 'giant':
        turn['arm.R'] = (10 + 3 * b, 24 + 2 * b, -6)
        turn['fore.R'] = (-22 - 4 * b, 0, -6)
    return dict(turn=turn, hips=(0, 0, -.015 + .012 * b))


def walk(t, info=None):
    st = _style(info or {})
    s = S(TAU * t)
    c = C(TAU * t)
    d = S(2 * TAU * t)
    stride = 24. if st == 'elder' else (28. if st == 'giant' else 36.)
    knee_lift = 32. if st == 'elder' else (36. if st == 'giant' else 48.)
    hunch = 26. if st == 'elder' else (12. if st == 'giant' else 8.)
    l_leg = stride * s
    r_leg = -stride * s
    l_knee = max(0., knee_lift * c) + 8.
    r_knee = max(0., -knee_lift * c) + 8.
    turn = {
        'hips': (hunch * .25, 3.5 * s, 9. * s),
        'spine': (hunch * .45 + 2. * d, -2. * s, -6. * s),
        'chest': (hunch * .45 + 2. * d, -2.5 * s, -10. * s),
        'neck': (-hunch * .5, 0, 4. * s),
        'head': (-hunch * .35 - 2. * d, 0, 4. * s),
        'thigh.L': (-l_leg, -2, 0),
        'shin.L': (l_knee, 0, 0),
        'foot.L': (-l_knee * .45 + l_leg * .35, 0, 0),
        'thigh.R': (-r_leg, 2, 0),
        'shin.R': (r_knee, 0, 0),
        'foot.R': (-r_knee * .45 + r_leg * .35, 0, 0),
        'arm.L': (r_leg * .85 + 8, -14, 6),
        'fore.L': (-28 - max(0, -s) * 18, 0, 8),
        'arm.R': (l_leg * .85 + 8, 14, -6),
        'fore.R': (-28 - max(0, s) * 18, 0, -8),
        'hair.L': (4 + 4 * d, -4, 5 * s),
        'hair.R': (4 + 4 * d, 4, -5 * s),
        'hair_c': (6 + 4 * d, 0, 5 * s),
        'robe_f': (10 + 12 * abs(s), 0, 0),
        'robe_b': (-12 - 12 * abs(s), 0, 0),
    }
    if st in ('staff', 'elder'):
        turn['arm.R'] = (-24 + 8 * s, 12, -4)
        turn['fore.R'] = (-36 - 6 * s, 0, 6)
    elif st == 'sword':
        turn['arm.R'] = (22 + 12 * s, 22, -14)
        turn['fore.R'] = (-18, 0, -10)
    elif st == 'giant':
        turn['arm.R'] = (14 + 22 * s, 24, -6)
        turn['fore.R'] = (-24, 0, -6)
    bob = -.030 + .024 * abs(c)
    return dict(turn=turn, hips=(.018 * s, 0, bob))


def attack(t, info=None):
    """Clear high-camera telegraph (windup 0..0.38), decisive strike (0.38..0.62), recovery."""
    st = _style(info or {})
    w = bump(t, 0, .30, .34, .46)
    hit = bump(t, .36, .50, .62, .94)
    if st == 'sword':
        turn = {
            'hips': (-6 * w + 12 * hit, 0, -34 * w + 38 * hit),
            'spine': (-8 * w + 16 * hit, 0, -24 * w + 30 * hit),
            'chest': (-10 * w + 18 * hit, 0, -26 * w + 34 * hit),
            'head': (8 * w - 12 * hit, 0, 32 * w - 34 * hit),
            'arm.R': (-125 * w + 35 * hit, 42 * w - 28 * hit, -35 * w + 55 * hit),
            'fore.R': (-55 * w - 12 * hit, 0, -25 * w + 35 * hit),
            'arm.L': (30 * w - 40 * hit, -32 * w - 20 * hit, 15),
            'fore.L': (-45 * w - 20 * hit, 0, 10),
            'thigh.L': (-22 * hit, -4, 0), 'shin.L': (28 * hit, 0, 0),
            'thigh.R': (20 * hit, 4, 0), 'shin.R': (18 * hit, 0, 0),
            'hair.L': (24 * (w + hit), -12, 18 * hit), 'hair.R': (24 * (w + hit), 12, 18 * hit), 'hair_c': (28 * hit, 0, 20 * hit),
        }
        hips = (0, .06 * w - .16 * hit, -.04 * w - .09 * hit)
    elif st in ('staff', 'elder'):
        turn = {
            'hips': (-8 * w + 14 * hit, 0, -16 * w + 18 * hit),
            'spine': (-10 * w + 18 * hit, 0, -14 * w + 16 * hit),
            'chest': (-12 * w + 20 * hit, 0, -14 * w + 18 * hit),
            'head': (6 * w - 10 * hit, 0, 12 * w - 12 * hit),
            'arm.R': (-128 * w - 58 * hit, 20 * w + 8 * hit, -10 * w + 14 * hit),
            'fore.R': (-40 * w - 10 * hit, 0, 12),
            'arm.L': (-48 * w + 18 * hit, -24 * w - 12 * hit, 12),
            'fore.L': (-45 * w - 20 * hit, 0, 10),
            'thigh.L': (-14 * hit, -3, 0), 'shin.L': (18 * hit, 0, 0),
            'thigh.R': (12 * hit, 3, 0), 'shin.R': (14 * hit, 0, 0),
            'hair_c': (20 * hit, 0, 0),
        }
        hips = (0, .05 * w - .10 * hit, -.03 * w - .06 * hit)
    elif st == 'giant':
        # Raise colossal right arm skyward, then smash straight into the ground!
        turn = {
            'hips': (-12 * w + 26 * hit, -6 * w + 8 * hit, -28 * w + 32 * hit),
            'spine': (-14 * w + 24 * hit, 0, -20 * w + 24 * hit),
            'chest': (-16 * w + 24 * hit, 0, -22 * w + 26 * hit),
            'head': (12 * w - 16 * hit, 0, 24 * w - 24 * hit),
            'arm.R': (-152 * w - 42 * hit, 28 * w + 10 * hit, -16 * w + 18 * hit),
            'fore.R': (-35 * w - 12 * hit, 0, 0),
            'arm.L': (24 * w + 28 * hit, -26, 12),
            'fore.L': (-40, 0, 14),
            'thigh.L': (-18 * hit, -6, 0), 'shin.L': (28 * hit, 0, 0),
            'thigh.R': (16 * hit, 6, 0), 'shin.R': (22 * hit, 0, 0),
        }
        hips = (0, .08 * w - .18 * hit, .04 * w - .16 * hit)
    else:
        # Fist / claw martial lunge: coil right arm back, snap forward with twin bamboo gauntlets.
        turn = {
            'hips': (-6 * w + 14 * hit, 0, -28 * w + 32 * hit),
            'spine': (-8 * w + 16 * hit, 0, -20 * w + 24 * hit),
            'chest': (-8 * w + 18 * hit, 0, -22 * w + 28 * hit),
            'head': (8 * w - 12 * hit, 0, 24 * w - 26 * hit),
            'arm.R': (-110 * w - 75 * hit, 32 * w + 10 * hit, -25 * w + 20 * hit),
            'fore.R': (-78 * w - 12 * hit, 0, -10),
            'arm.L': (-55 * w + 32 * hit, -24 * w - 16 * hit, 18),
            'fore.L': (-58 * w - 34 * hit, 0, 12),
            'thigh.L': (-22 * hit, -4, 0), 'shin.L': (28 * hit, 0, 0),
            'thigh.R': (18 * hit, 4, 0), 'shin.R': (16 * hit, 0, 0),
            'hair.L': (22 * hit, -12, 16 * hit), 'hair.R': (22 * hit, 12, 16 * hit), 'hair_c': (28 * hit, 0, 14 * hit),
        }
        hips = (0, .07 * w - .16 * hit, -.05 * w - .09 * hit)
    return dict(turn=turn, hips=hips)


def spell(t, info=None):
    """Distinct heavy cast: both arms spread & raised high, channel energy, burst outward."""
    st = _style(info or {})
    rise = bump(t, 0, .35, .60, .82)
    burst = bump(t, .55, .68, .78, .98)
    shake = S(TAU * 10 * t) * bump(t, .28, .38, .58, .66)
    turn = {
        'hips': (-12 * rise + 14 * burst, 0, 0),
        'spine': (-14 * rise + 16 * burst, 0, 0),
        'chest': (-16 * rise + 18 * burst, 0, 0),
        'neck': (-12 * rise + 10 * burst, 0, 0),
        'head': (-18 * rise + 14 * burst + 2 * shake, 0, 0),
        'arm.L': (-132 * rise - 62 * burst, -48 * rise - 22 * burst, 22 * rise),
        'arm.R': (-132 * rise - 62 * burst, 48 * rise + 22 * burst, -22 * rise),
        'fore.L': (-35 * rise - 10 * burst, 0, 20 * rise),
        'fore.R': (-35 * rise - 10 * burst, 0, -20 * rise),
        'thigh.L': (-10 * rise - 16 * burst, -6, 0), 'shin.L': (16 * rise + 24 * burst, 0, 0),
        'thigh.R': (-10 * rise - 16 * burst, 6, 0), 'shin.R': (16 * rise + 24 * burst, 0, 0),
        'hair.L': (4 * rise + 6 * burst, -6 * rise, 0),
        'hair.R': (4 * rise + 6 * burst, 6 * rise, 0),
        'hair_c': (4 * rise + 8 * burst, 0, 0),
        'robe_f': (-12 * rise + 24 * burst, 0, 0),
        'robe_b': (16 * rise - 26 * burst, 0, 0),
    }
    if st == 'giant':
        turn['arm.L'] = (-145 * rise - 48 * burst, -36 * rise, 0)
        turn['arm.R'] = (-145 * rise - 48 * burst, 36 * rise, 0)
    return dict(turn=turn, hips=(0, .05 * rise - .08 * burst, .04 * rise - .11 * burst))


def death(t, info=None):
    """Stagger back, drop to knees, then collapse flat forward/side. Non-looping."""
    k1 = ease(t, 0, .35)
    k2 = ease(t, .30, .86)
    turn = {                                                     # Hips, spine and chest add up to about 85 degrees: flat on the ground, never under it.
        'hips': (74 * k2 + 10 * k1, 14 * k2, 16 * k2),
        'spine': (18 * k1 - 17 * k2, 0, 0),
        'chest': (16 * k1 - 17 * k2, 0, 0),
        'head': (-18 * k1 + 4 * k2, 30 * k2, 12 * k2),
        'arm.L': (30 * k1 - 48 * k2, -32 * k2, 18 * k2),
        'arm.R': (28 * k1 - 38 * k2, 42 * k2, -16 * k2),
        'fore.L': (-42 * k1 - 15 * k2, 0, 0),
        'fore.R': (-38 * k1 - 22 * k2, 0, 0),
        'thigh.L': (-42 * k1 + 26 * k2, -8 * k2, 0),
        'shin.L': (78 * k1 - 48 * k2, 0, 0),
        'thigh.R': (-36 * k1 + 18 * k2, 10 * k2, 0),
        'shin.R': (68 * k1 - 38 * k2, 0, 0),
        'hair.L': (-18 * k2, -8 * k2, 0), 'hair.R': (-18 * k2, 8 * k2, 0), 'hair_c': (-22 * k2, 0, 0),
    }
    return dict(turn=turn, hips=(.06 * k2, .12 * k1 + .22 * k2, -.28 * k1 - .52 * k2))


LIBRARY = {
    'Idle': (idle, 72, True),
    'Walk': (walk, 28, True),
    'Attack': (attack, 30, False),
    'Spell': (spell, 42, False),
    'Death': (death, 38, False),
}
CLIPS = ('Idle', 'Walk', 'Attack', 'Spell', 'Death')

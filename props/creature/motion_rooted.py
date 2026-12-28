"""Clips for rooted bosses, multi-armed deities, serpent-tailed bosses, and rooted plant buds."""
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
    return info.get('motion_style', 'tree_king')


def idle(t, info=None):
    st = _style(info or {})
    b = S(TAU * t)
    b2 = S(TAU * t - .9)
    b3 = S(2 * TAU * t)
    if st == 'seed':
        pulse = S(2 * TAU * t)
        turn = {
            'hips': (3 * b, 2 * b2, 6 * b),
            'stem': (5 * b2, 3 * b, 0),
            'core': (0, 0, 20 * t * 18),
        }
        for i in range(1, 7):
            turn[f'petal{i}'] = (-6 + 8 * S(TAU * t + i * .6) + 3 * pulse, 0, 0)
        return dict(turn=turn, hips=(0, 0, .015 * b))

    if st == 'bone_matron':
        turn = {
            'hips': (2 * b, 3 * b2, 5 * b),
            'spine': (3 * b, -2 * b2, -4 * b),
            'chest': (4 * b, 0, -4 * b),
            'neck': (-2 * b, 2 * b2, 3 * b),
            'head': (3 * b2, 3 * b, 4 * b),
            'arm.L': (-18 + 4 * b, -14, 16),
            'fore.L': (-46 - 4 * b, 0, 22),
            'arm.R': (-18 + 4 * b, 14, -16),
            'fore.R': (-46 - 4 * b, 0, -22),
            'hair_c': (6 + 8 * b2, 0, 6 * b),
            'tail1': (0, 0, 10 * b), 'tail2': (0, 0, 14 * S(TAU * t - .6)),
            'tail3': (0, 0, 18 * S(TAU * t - 1.2)), 'tail4': (0, 0, 20 * S(TAU * t - 1.8)),
        }
        return dict(turn=turn, hips=(0, 0, .04 * b))

    # tree_king & wood_god: majestic sovereign breathing, living root arms & halo slowly pulsing.
    turn = {
        'hips': (1.5 * b, 0, 2.5 * b),
        'spine': (2.5 * b, 0, -1.5 * b),
        'chest': (3.0 * b, 0, -2.0 * b),
        'neck': (-2.0 * b, 0, 1.5 * b2),
        'head': (2.0 * b2, 1.5 * b, 2.0 * b),
        'arm.L': (8 + 4 * b, -22 - 3 * b, 8),
        'fore.L': (-26 - 4 * b, 0, 10),
        'arm.R': (8 + 4 * b, 22 + 3 * b, -8),
        'fore.R': (-26 - 4 * b, 0, -10),
        'root_arm.L': (-12 + 7 * b2, -16 - 5 * b, 6 * b),
        'root_fore.L': (-18 - 8 * b2, -6 * b, 0),
        'root_arm.R': (-12 + 7 * b2, 16 + 5 * b, -6 * b),
        'root_fore.R': (-18 - 8 * b2, 6 * b, 0),
        'arm2.L': (-28 + 6 * b2, -26 - 4 * b, 10),
        'fore2.L': (-34 - 5 * b2, 0, 12),
        'arm2.R': (-28 + 6 * b2, 26 + 4 * b, -10),
        'fore2.R': (-34 - 5 * b2, 0, -12),
        'arm3.L': (16 + 5 * b, -34 - 4 * b, 6),
        'arm3.R': (16 + 5 * b, 34 + 4 * b, -6),
        'halo': (2 * b, 4 * b2, 4 * b),
        'hair_c': (5 + 6 * b2, 0, 5 * b),
        'dragon': (4 * b2, 3 * b, 6 * b),
    }
    return dict(turn=turn, hips=(0, 0, .025 * b + .008 * b3))


def walk(t, info=None):
    st = _style(info or {})
    if st == 'bone_matron':
        s = S(TAU * t)
        turn = {
            'hips': (8, 4 * s, 14 * s),
            'spine': (6, -4 * s, -12 * s),
            'chest': (6, -3 * s, -10 * s),
            'head': (-10, 0, 8 * s),
            'arm.L': (-16 + 6 * s, -16, 16), 'fore.L': (-48, 0, 22),
            'arm.R': (-16 - 6 * s, 16, -16), 'fore.R': (-48, 0, -22),
            'hair_c': (5 + 4 * abs(s), 0, 8 * s),
            'tail1': (0, 0, 22 * s),
            'tail2': (0, 0, 28 * S(TAU * t - .7)),
            'tail3': (0, 0, 32 * S(TAU * t - 1.4)),
            'tail4': (0, 0, 34 * S(TAU * t - 2.1)),
        }
        return dict(turn=turn, hips=(.04 * s, 0, .05 + .03 * C(2 * TAU * t)))
    return idle(t, info)


def attack(t, info=None):
    st = _style(info or {})
    w = bump(t, 0, .34, .40, .52)
    hit = bump(t, .42, .56, .68, .96)
    if st == 'seed':
        turn = {
            'hips': (-12 * w + 18 * hit, 0, 0),
            'stem': (-16 * w + 24 * hit, 0, 0),
        }
        for i in range(1, 7):
            turn[f'petal{i}'] = (26 * w - 58 * hit, 0, 0)
        return dict(turn=turn, hips=(0, 0, -.06 * w + .10 * hit))

    if st == 'bone_matron':
        turn = {
            'hips': (-12 * w + 22 * hit, 0, -24 * w + 28 * hit),
            'spine': (-14 * w + 24 * hit, 0, -18 * w + 24 * hit),
            'chest': (-14 * w + 22 * hit, 0, -20 * w + 26 * hit),
            'head': (12 * w - 16 * hit, 0, 22 * w - 24 * hit),
            'arm.R': (-118 * w - 55 * hit, 40 * w - 22 * hit, -25 * w + 38 * hit),
            'fore.R': (-55 * w - 12 * hit, 0, 0),
            'arm.L': (-28 * w + 18 * hit, -24, 18), 'fore.L': (-55, 0, 20),
            'tail1': (12 * w - 18 * hit, 0, -18 * w + 22 * hit),
            'tail2': (10 * w - 16 * hit, 0, -22 * w + 26 * hit),
            'tail3': (0, 0, 18 * hit), 'tail4': (0, 0, 24 * hit),
            'hair_c': (30 * hit, 0, 16 * hit),
        }
        return dict(turn=turn, hips=(0, .14 * w - .26 * hit, .06 * w - .04 * hit))

    # Sovereign bosses: giant root arms / deity arms rear high above crown, then slam forward!
    turn = {
        'hips': (-10 * w + 16 * hit, 0, -12 * w + 14 * hit),
        'spine': (-12 * w + 18 * hit, 0, -10 * w + 12 * hit),
        'chest': (-14 * w + 22 * hit, 0, -10 * w + 14 * hit),
        'head': (-10 * w + 14 * hit, 0, 12 * w - 12 * hit),
        'arm.L': (-92 * w - 42 * hit, -38 * w - 16 * hit, 18 * w),
        'fore.L': (-42 * w - 10 * hit, 0, 12),
        'arm.R': (-92 * w - 42 * hit, 38 * w + 16 * hit, -18 * w),
        'fore.R': (-42 * w - 10 * hit, 0, -12),
        'root_arm.L': (-72 * w + 64 * hit, -30 * w + 18 * hit, 16 * w - 20 * hit),
        'root_fore.L': (-52 * w + 36 * hit, 0, 0),
        'root_arm.R': (-72 * w + 64 * hit, 30 * w - 18 * hit, -16 * w + 20 * hit),
        'root_fore.R': (-52 * w + 36 * hit, 0, 0),
        'arm2.L': (-120 * w - 30 * hit, -42 * w, 0), 'fore2.L': (-40 * w, 0, 0),
        'arm2.R': (-120 * w - 30 * hit, 42 * w, 0), 'fore2.R': (-40 * w, 0, 0),
        'arm3.L': (-60 * w + 30 * hit, -48 * w, 0),
        'arm3.R': (-60 * w + 30 * hit, 48 * w, 0),
        'halo': (-14 * w + 12 * hit, 0, 14 * hit),
        'dragon': (-16 * w + 24 * hit, 0, 18 * hit),
        'hair_c': (-18 * w + 28 * hit, 0, 0),
    }
    return dict(turn=turn, hips=(0, .12 * w - .20 * hit, .06 * w - .08 * hit))


def spell(t, info=None):
    st = _style(info or {})
    rise = bump(t, 0, .35, .62, .84)
    burst = bump(t, .56, .70, .80, .98)
    shake = S(TAU * 12 * t) * bump(t, .28, .38, .60, .68)
    if st == 'seed':
        turn = {'hips': (0, 0, 18 * rise), 'stem': (4 * shake, 0, 0)}
        for i in range(1, 7):
            turn[f'petal{i}'] = (-68 * rise - 22 * burst, 0, 0)
        return dict(turn=turn, hips=(0, 0, .12 * rise))

    turn = {
        'hips': (-14 * rise + 12 * burst, 0, 0),
        'spine': (-16 * rise + 16 * burst, 0, 0),
        'chest': (-18 * rise + 18 * burst, 0, 0),
        'head': (-22 * rise + 12 * burst + 2 * shake, 0, 0),
        'arm.L': (-118 * rise - 28 * burst, -62 * rise - 44 * burst, 22 * rise),
        'fore.L': (-36 * rise - 8 * burst, 0, 18 * rise),
        'arm.R': (-118 * rise - 28 * burst, 62 * rise + 44 * burst, -22 * rise),
        'fore.R': (-36 * rise - 8 * burst, 0, -18 * rise),
        'root_arm.L': (-58 * rise - 20 * burst, -54 * rise - 32 * burst, 20 * rise),
        'root_fore.L': (-28 * rise + 20 * burst, 0, 0),
        'root_arm.R': (-58 * rise - 20 * burst, 54 * rise + 32 * burst, -20 * rise),
        'root_fore.R': (-28 * rise + 20 * burst, 0, 0),
        'arm2.L': (-136 * rise - 36 * burst, -58 * rise, 0), 'fore2.L': (-20 * rise, 0, 0),
        'arm2.R': (-136 * rise - 36 * burst, 58 * rise, 0), 'fore2.R': (-20 * rise, 0, 0),
        'arm3.L': (-40 * rise - 10 * burst, -72 * rise, 0),
        'arm3.R': (-40 * rise - 10 * burst, 72 * rise, 0),
        'halo': (-12 * rise + 16 * burst, 0, 35 * rise + 60 * burst),
        'dragon': (-22 * rise + 18 * burst, 0, 20 * shake),
        'tail1': (-12 * rise, 0, 18 * rise), 'tail2': (-10 * rise, 0, -20 * rise),
        'tail3': (0, 0, 24 * burst), 'tail4': (0, 0, -24 * burst),
        'hair_c': (8 * rise + 10 * burst, 0, 0),
    }
    return dict(turn=turn, hips=(0, 0, .14 * rise - .06 * burst))


def death(t, info=None):
    st = _style(info or {})
    k = ease(t, .05, .85)
    if st == 'seed':
        turn = {'hips': (42 * k, 18 * k, 0), 'stem': (38 * k, 14 * k, 0)}
        for i in range(1, 7):
            turn[f'petal{i}'] = (32 * k, 0, 0)
        return dict(turn=turn, hips=(0, 0, -.25 * k))

    turn = {
        'hips': (28 * k, 14 * k, 12 * k),
        'spine': (32 * k, 8 * k, 0),
        'chest': (28 * k, 6 * k, 0),
        'head': (42 * k, 18 * k, 10 * k),
        'arm.L': (48 * k, -14 * k, 12 * k), 'fore.L': (-20 * k, 0, 0),
        'arm.R': (48 * k, 14 * k, -12 * k), 'fore.R': (-20 * k, 0, 0),
        'root_arm.L': (52 * k, -28 * k, 0), 'root_fore.L': (36 * k, 0, 0),
        'root_arm.R': (52 * k, 28 * k, 0), 'root_fore.R': (36 * k, 0, 0),
        'arm2.L': (42 * k, -20 * k, 0), 'fore2.L': (16 * k, 0, 0),
        'arm2.R': (42 * k, 20 * k, 0), 'fore2.R': (16 * k, 0, 0),
        'arm3.L': (36 * k, -14 * k, 0), 'arm3.R': (36 * k, 14 * k, 0),
        'halo': (46 * k, 22 * k, 18 * k),
        'dragon': (26 * k, 14 * k, 0),
        'tail1': (12 * k, 14 * k, 18 * k), 'tail2': (8 * k, 10 * k, -14 * k),
        'hair_c': (-26 * k, 0, 0),
    }
    return dict(turn=turn, hips=(0, .08 * k, -.36 * k))


LIBRARY = {
    'Idle': (idle, 72, True),
    'Walk': (walk, 36, True),
    'Attack': (attack, 34, False),
    'Spell': (spell, 48, False),
    'Death': (death, 42, False),
}
CLIPS = ('Idle', 'Walk', 'Attack', 'Spell', 'Death')

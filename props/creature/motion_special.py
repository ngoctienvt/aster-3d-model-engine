"""Clips for special skeletons: 8-legged spider, hopping reed sprite, floating winged orb-beast."""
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
    return info.get('motion_style', 'spider')


def idle(t, info=None):
    st = _style(info or {})
    b = S(TAU * t)
    b2 = S(TAU * t - .8)
    if st == 'spider':
        turn = {
            'hips': (2 * b, 0, 0),
            'abdomen': (-4 + 5 * b2, 0, 3 * b),
            'head': (3 * b, 0, 2 * b2),
            'fang.L': (-6 + 6 * S(2 * TAU * t), 0, 4 * b),
            'fang.R': (-6 + 6 * S(2 * TAU * t), 0, -4 * b),
        }
        for i in range(1, 5):
            for s, tag in ((1, '.L'), (-1, '.R')):
                turn[f'leg{i}{tag}'] = (0, s * (3 * b), s * (2 * b2))
                turn[f'knee{i}{tag}'] = (0, -s * (3 * b), 0)
        return dict(turn=turn, hips=(0, 0, .012 * b))

    if st == 'sprite':
        turn = {
            'hips': (3 * b, 0, 6 * b),
            'body': (4 * b2, 4 * b, -4 * b),
            'head': (-3 * b, 5 * b2, 6 * b),
            'plume': (10 * b2, 12 * b, 8 * b),
            'arm.L': (12 + 8 * b, -18, 0), 'arm.R': (12 - 8 * b, 18, 0),
            'leg.L': (0, 0, 0), 'leg.R': (0, 0, 0),
        }
        return dict(turn=turn, hips=(0, 0, .018 * abs(b)))

    # floater (chaos_spirit): hovering ink-smoke orb with 4 small wings & orbiting stone ring.
    f1 = S(2 * TAU * t)
    f2 = S(2 * TAU * t - .7)
    turn = {
        'hips': (4 * b, 5 * b2, 6 * b),
        'ring': (14 * b2, 18 * b, t * 360.),
        'wing_u.L': (8 * f1, -24 + 28 * f1, -12 * f1),
        'wing_u.R': (8 * f1, 24 - 28 * f1, 12 * f1),
        'wing_l.L': (6 * f2, -18 + 24 * f2, -10 * f2),
        'wing_l.R': (6 * f2, 18 - 24 * f2, 10 * f2),
        'wisp1': (12 * b2, 0, 14 * b), 'wisp2': (-10 * b, 0, -14 * b2),
    }
    return dict(turn=turn, hips=(0, 0, .14 + .06 * b))


def walk(t, info=None):
    st = _style(info or {})
    if st == 'spider':
        # Alternating tetrapod gait: group A (1L, 2R, 3L, 4R) vs group B (1R, 2L, 3R, 4L)
        s = S(TAU * t)
        c = C(TAU * t)
        turn = {
            'hips': (3 * S(2 * TAU * t), 3 * s, 4 * s),
            'abdomen': (-6 + 5 * C(2 * TAU * t), -4 * s, -6 * s),
            'head': (4 * S(2 * TAU * t), 0, -4 * s),
            'fang.L': (-8 + 8 * abs(s), 0, 0), 'fang.R': (-8 + 8 * abs(s), 0, 0),
        }
        for i in range(1, 5):
            for sgn, tag in ((1, '.L'), (-1, '.R')):
                phase = 1. if ((i % 2 == 1) == (sgn > 0)) else -1.
                swing = 22. * s * phase
                lift = max(0., c * phase) * 28.
                turn[f'leg{i}{tag}'] = (0, -sgn * lift, swing)
                turn[f'knee{i}{tag}'] = (0, sgn * lift * .85, 0)
        return dict(turn=turn, hips=(0, 0, .016 * abs(c)))

    if st == 'sprite':
        # Fast bouncy reed-sprite scurry!
        s = S(TAU * t)
        c = C(TAU * t)
        hop = abs(s)
        turn = {
            'hips': (14, 6 * s, 10 * s),
            'body': (8, -6 * s, -8 * s),
            'head': (-10, 6 * s, 6 * s),
            'plume': (24 + 14 * hop, 14 * s, 10 * s),
            'arm.L': (-35 * s, -22, 0), 'arm.R': (35 * s, 22, 0),
            'leg.L': (-44 * s, 0, 0), 'leg.R': (44 * s, 0, 0),
        }
        return dict(turn=turn, hips=(0, 0, .06 * hop))

    # floater glides forward leaning into flight, faster wing beats.
    f1 = S(3 * TAU * t)
    f2 = S(3 * TAU * t - .6)
    turn = {
        'hips': (16 + 4 * S(TAU * t), 6 * S(TAU * t), 0),
        'ring': (20, 12 * S(TAU * t), t * 360.),
        'wing_u.L': (14 * f1, -28 + 38 * f1, -18 * f1),
        'wing_u.R': (14 * f1, 28 - 38 * f1, 18 * f1),
        'wing_l.L': (12 * f2, -22 + 32 * f2, -14 * f2),
        'wing_l.R': (12 * f2, 22 - 32 * f2, 14 * f2),
        'wisp1': (26 + 10 * f1, 0, 10 * S(TAU * t)), 'wisp2': (22 + 10 * f2, 0, -10 * S(TAU * t)),
    }
    return dict(turn=turn, hips=(0, 0, .18 + .05 * S(2 * TAU * t)))


def attack(t, info=None):
    st = _style(info or {})
    w = bump(t, 0, .32, .36, .48)
    hit = bump(t, .40, .54, .66, .95)
    if st == 'spider':
        turn = {
            'hips': (-22 * w + 16 * hit, 0, 0),
            'abdomen': (-16 * w + 14 * hit, 0, 0),
            'head': (-18 * w + 20 * hit, 0, 0),
            'fang.L': (-36 * w + 18 * hit, 0, -24 * w + 18 * hit),
            'fang.R': (-36 * w + 18 * hit, 0, 24 * w - 18 * hit),
        }
        for i in range(1, 5):
            for sgn, tag in ((1, '.L'), (-1, '.R')):
                if i == 1:
                    turn[f'leg{i}{tag}'] = (0, -sgn * (42 * w + 16 * hit), -sgn * (20 * w - 34 * hit))
                    turn[f'knee{i}{tag}'] = (0, sgn * (36 * w - 10 * hit), 0)
                else:
                    turn[f'leg{i}{tag}'] = (0, sgn * (12 * w), 0)
                    turn[f'knee{i}{tag}'] = (0, -sgn * (10 * w), 0)
        return dict(turn=turn, hips=(0, .10 * w - .22 * hit, .05 * w - .03 * hit))

    if st == 'sprite':
        turn = {
            'hips': (-20 * w + 34 * hit, 0, 0),
            'body': (-18 * w + 28 * hit, 0, 0),
            'head': (-14 * w + 24 * hit, 0, 0),
            'plume': (-35 * w + 55 * hit, 0, 0),
            'arm.L': (-70 * w + 40 * hit, -30, 0), 'arm.R': (-70 * w + 40 * hit, 30, 0),
            'leg.L': (24 * hit, 0, 0), 'leg.R': (-20 * hit, 0, 0),
        }
        return dict(turn=turn, hips=(0, .08 * w - .20 * hit, .12 * hit))

    # floater: rear back, whip wings & slam forward with spinning ring.
    turn = {
        'hips': (-24 * w + 36 * hit, 0, -20 * w + 24 * hit),
        'ring': (-35 * w + 50 * hit, 0, 180 * hit),
        'wing_u.L': (-40 * w + 36 * hit, -55 * w + 35 * hit, 0),
        'wing_u.R': (-40 * w + 36 * hit, 55 * w - 35 * hit, 0),
        'wing_l.L': (-30 * w + 28 * hit, -45 * w + 28 * hit, 0),
        'wing_l.R': (-30 * w + 28 * hit, 45 * w - 28 * hit, 0),
        'wisp1': (-24 * w + 40 * hit, 0, 0), 'wisp2': (-24 * w + 40 * hit, 0, 0),
    }
    return dict(turn=turn, hips=(0, .16 * w - .28 * hit, .22 + .08 * w - .06 * hit))


def spell(t, info=None):
    st = _style(info or {})
    rise = bump(t, 0, .35, .62, .84)
    burst = bump(t, .55, .70, .80, .98)
    if st == 'spider':
        turn = {
            'hips': (-34 * rise + 18 * burst, 0, 0),
            'abdomen': (24 * rise - 18 * burst, 0, 0),
            'head': (-26 * rise + 22 * burst, 0, 0),
            'fang.L': (-44 * rise, 0, -28 * rise), 'fang.R': (-44 * rise, 0, 28 * rise),
        }
        for i in range(1, 5):
            for sgn, tag in ((1, '.L'), (-1, '.R')):
                turn[f'leg{i}{tag}'] = (0, -sgn * (54 * rise if i <= 2 else -12 * rise), -sgn * (24 * rise if i <= 2 else 0))
                turn[f'knee{i}{tag}'] = (0, sgn * (40 * rise if i <= 2 else 12 * rise), 0)
        return dict(turn=turn, hips=(0, .06 * rise, .12 * rise))

    if st == 'sprite':
        turn = {
            'hips': (-16 * rise + 18 * burst, 0, 360 * rise),
            'body': (-14 * rise, 0, 0),
            'plume': (-40 * rise + 48 * burst, 20 * S(TAU * 6 * t) * rise, 0),
            'arm.L': (-120 * rise, -45 * rise, 0), 'arm.R': (-120 * rise, 45 * rise, 0),
        }
        return dict(turn=turn, hips=(0, 0, .18 * rise))

    turn = {
        'hips': (-18 * rise + 16 * burst, 0, 0),
        'ring': (75 * rise, 25 * burst, 360 * t),
        'wing_u.L': (0, -68 * rise + 42 * burst, 0), 'wing_u.R': (0, 68 * rise - 42 * burst, 0),
        'wing_l.L': (0, -58 * rise + 36 * burst, 0), 'wing_l.R': (0, 58 * rise - 36 * burst, 0),
        'wisp1': (-30 * rise + 40 * burst, 0, 30 * rise), 'wisp2': (-30 * rise + 40 * burst, 0, -30 * rise),
    }
    return dict(turn=turn, hips=(0, 0, .30 * rise + .14))


def death(t, info=None):
    st = _style(info or {})
    k = ease(t, .05, .84)
    if st == 'spider':
        turn = {'hips': (18 * k, 155 * k, 12 * k), 'abdomen': (24 * k, 0, 0), 'head': (20 * k, 0, 0)}
        for i in range(1, 5):
            for sgn, tag in ((1, '.L'), (-1, '.R')):
                turn[f'leg{i}{tag}'] = (0, sgn * 48 * k, 0)
                turn[f'knee{i}{tag}'] = (0, sgn * 72 * k, 0)
        return dict(turn=turn, hips=(0, 0, -.06 * k))

    if st == 'sprite':
        turn = {'hips': (85 * k, 22 * k, 0), 'plume': (30 * k, 0, 0), 'arm.L': (30 * k, -40 * k, 0), 'arm.R': (30 * k, 40 * k, 0)}
        return dict(turn=turn, hips=(0, .12 * k, -.24 * k))

    turn = {
        'hips': (68 * k, 28 * k, 45 * k),
        'ring': (82 * k, 0, 90 * k),
        'wing_u.L': (30 * k, 48 * k, 0), 'wing_u.R': (30 * k, -48 * k, 0),
        'wing_l.L': (30 * k, 48 * k, 0), 'wing_l.R': (30 * k, -48 * k, 0),
    }
    return dict(turn=turn, hips=(0, 0, -.26 * k))


LIBRARY = {
    'Idle': (idle, 64, True),
    'Walk': (walk, 24, True),
    'Attack': (attack, 28, False),
    'Spell': (spell, 40, False),
    'Death': (death, 34, False),
}
CLIPS = ('Idle', 'Walk', 'Attack', 'Spell', 'Death')

"""Quadruped clips as plain numbers. Each clip returns, for a phase 0..1, turns in degrees and foot spots."""
import numpy as np

FPS = 30
LEGS = ('front.L', 'front.R', 'hind.L', 'hind.R')
S = np.sin
TAU = 2 * np.pi


def ease(t, a, b):
    k = np.clip((t - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def bump(t, a, b, c, d):
    return ease(t, a, b) * (1 - ease(t, c, d))


def tail(t, sway, lift=0., speed=1, lag=.10):
    return {f'tail{k}': (lift + 3 * S(TAU * (speed * 2 * t - lag * k)), 0, sway * (.6 + .25 * k) * S(TAU * (speed * t - lag * k))) for k in (1, 2, 3, 4)}


def gait(t, order, stance, stride, lift):
    """Foot spots (forward shift, height, toe pitch) with the paw fixed to the ground during stance."""
    out = {}
    for leg in LEGS:
        p = (t - order[leg]) % 1
        if p < stance:
            out[leg] = (stride * (p / stance - .5), 0, 14 * ease(p / stance, .75, 1))
        else:
            k = (p - stance) / (1 - stance)
            out[leg] = (stride * (.5 - ease(k, 0, 1)), lift * S(np.pi * k)**1.2, 14 + 30 * S(np.pi * min(1, k * 1.5)) - 14 * ease(k, .4, 1))
    return out


def idle(t):
    b = S(TAU * t)
    turn = {'chest': (.9 * b, 0, 0), 'neck': (-1.6 * b, 0, 1.5 * S(TAU * t + 1)), 'head': (1.2 * S(TAU * t - .7), 2.0 * S(TAU * t + .4), 0)}
    flick = bump(t, .30, .33, .34, .40) + .7 * bump(t, .42, .45, .46, .52)
    turn['ear.L'] = (0, 0, 0)
    turn['ear.R'] = (16 * flick, -14 * flick, 0)
    turn.update(tail(t, 9))
    return dict(turn=turn, hips=(0, 0, -.004 + .004 * b), blink=bump(t, .70, .72, .745, .78))


def walk(t):
    order = {'hind.L': 0, 'front.L': .25, 'hind.R': .5, 'front.R': .75}
    s, d = S(TAU * t), S(2 * TAU * t)
    turn = {'hips': (0, 2.5 * s, 3 * s), 'chest': (1. * d, -4 * s, -5 * s), 'neck': (2.5 * S(2 * TAU * t + .8), 0, 1.5 * s), 'head': (-2 * S(2 * TAU * t + .4), 1.5 * s, 1 * s),
            'ear.L': (3 * d, 0, 0), 'ear.R': (3 * d, 0, 0)}
    turn.update(tail(t, 11, 4))
    return dict(turn=turn, hips=(0, 0, -.026 + .007 * S(2 * TAU * t + .6)), feet=gait(t, order, .62, .24, .060))


def run(t):
    order = {'hind.L': 0, 'hind.R': .08, 'front.L': .46, 'front.R': .56}
    s = S(TAU * t + .9)
    turn = {'hips': (7 * s, 0, 0), 'chest': (-11 * S(TAU * t + .7), 0, 0), 'neck': (6 + 5 * S(TAU * t + .5), 0, 0), 'head': (-4 + 5 * S(TAU * t - .1), 0, 0),
            'ear.L': (-24 + 8 * S(TAU * t), 0, 0), 'ear.R': (-24 + 8 * S(TAU * t), 0, 0), 'jaw': .22 + .1 * S(TAU * t)}
    turn.update({f'tail{k}': (-12 + 9 * S(TAU * (t - .11 * k)), 0, 0) for k in (1, 2, 3, 4)})
    return dict(turn=turn, hips=(0, 0, -.058 + .024 * S(TAU * t - 1.9)), feet=gait(t, order, .36, .30, .105))


def bite(t):
    back, go = bump(t, 0, .26, .30, .42), bump(t, .30, .44, .58, .92)
    wide = bump(t, .10, .34, .42, .48)
    snap = bump(t, .44, .48, .55, .70)
    turn = {'hips': (-5 * back + 8 * go, 0, 0), 'chest': (9 * back - 6 * go, 0, 0), 'neck': (-14 * back + 16 * go, 0, 0),
            'head': (-10 * back - 20 * wide + 10 * snap, 9 * snap, 0), 'jaw': 1.45 * wide, 'ear.L': (-30 * (back + go), 0, 0), 'ear.R': (-30 * (back + go), 0, 0)}
    turn.update({f'tail{k}': (8 * back - 12 * go, 0, 8 * S(TAU * 2 * t - .5 * k) * go) for k in (1, 2, 3, 4)})
    hop = S(np.pi * np.clip((t - .30) / .16, 0, 1)) + S(np.pi * np.clip((t - .62) / .26, 0, 1)) * .6
    step = -.17 * go
    feet = {g: (step, .055 * hop, 16 * hop) for g in ('front.L', 'front.R')}
    return dict(turn=turn, hips=(0, .055 * back - .15 * go, -.060 * back - .030 * go), feet=feet)


def howl(t):
    up = bump(t, .10, .32, .78, .97)
    hold = bump(t, .28, .38, .72, .82)
    shake = S(TAU * 9 * t) * hold
    turn = {'hips': (-2 * up, 0, 0), 'chest': (-3 * up + 5 * bump(t, .02, .12, .14, .26), 0, 0), 'neck': (-24 * up, 0, 0),
            'head': (-38 * up + .7 * shake + 10 * bump(t, .02, .12, .14, .26), 0, 0), 'jaw': .85 * hold + .05 * shake,
            'ear.L': (-26 * up, 0, 0), 'ear.R': (-26 * up, 0, 0)}
    turn.update({f'tail{k}': (-9 * up + 2 * S(TAU * 3 * t - .5 * k), 0, 5 * S(TAU * 2 * t - .5 * k)) for k in (1, 2, 3, 4)})
    return dict(turn=turn, hips=(0, .012 * up, -.040 * up), blink=bump(t, .20, .24, .84, .88))


def hurt(t):
    k = bump(t, 0, .14, .30, .95)
    w = S(TAU * 2.5 * t) * (1 - t)
    turn = {'hips': (-2 * k, 0, 4 * k), 'chest': (5 * k, 0, 6 * k), 'neck': (12 * k, 0, 10 * w), 'head': (10 * k, 14 * k, 8 * w),
            'jaw': .45 * k, 'ear.L': (-38 * k, 0, 0), 'ear.R': (-38 * k, 0, 0)}
    turn.update({f'tail{n}': (-14 * k, 0, 10 * w) for n in (1, 2, 3, 4)})
    return dict(turn=turn, hips=(.008 * w, .034 * k, -.062 * k), blink=bump(t, .01, .06, .45, .55))


def swipe(t):
    """Weight back, left paw up, one heavy strike across, recover."""
    back, go = bump(t, 0, .28, .34, .46), bump(t, .34, .46, .58, .92)
    raised, snap = bump(t, .06, .30, .36, .47), bump(t, .40, .47, .56, .78)
    turn = {'hips': (-2 * back + 1 * go, 0, 3 * back - 3 * go), 'chest': (-5 * back + 4 * go, 6 * back - 4 * snap, 9 * back - 8 * go),
            'neck': (4 * back - 4 * go, 0, -8 * back + 8 * go), 'head': (6 * back - 5 * go, -6 * back + 6 * snap, -6 * back + 6 * go),
            'jaw': .35 * back + .95 * snap, 'ear.L': (-26 * (back + go), 0, 0), 'ear.R': (-26 * (back + go), 0, 0)}
    turn.update({f'tail{k}': (-9 * go + 5 * back, 0, (12 * back - 14 * go) * (.6 + .2 * k)) for k in (1, 2, 3, 4)})
    feet = {'front.L': (-.13 * raised - .12 * go, .27 * raised + .05 * S(np.pi * np.clip((t - .62) / .28, 0, 1)), -20 * raised)}
    return dict(turn=turn, hips=(-.018 * (back + go), .015 * back - .070 * go, -.075 * back - .075 * go), feet=feet)


def roar(t):
    dip, up = bump(t, 0, .13, .17, .30), bump(t, .18, .32, .76, .96)
    hold = bump(t, .24, .33, .70, .82)
    shake = S(TAU * 11 * t) * hold
    turn = {'hips': (2 * up, 0, 0), 'chest': (6 * dip - 3 * up, 0, 0), 'neck': (9 * dip - 4 * up, 0, 0),
            'head': (10 * dip - 15 * up + .8 * shake, 1.6 * S(TAU * 3 * t) * hold, 5 * S(TAU * 1.5 * t) * hold), 'jaw': 1.65 * hold + .06 * shake,
            'ear.L': (-34 * up, 0, 0), 'ear.R': (-34 * up, 0, 0)}
    turn.update({f'tail{k}': (-8 * up, 0, 9 * S(TAU * 3 * t - .5 * k) * up) for k in (1, 2, 3, 4)})
    return dict(turn=turn, hips=(0, .02 * dip - .015 * up, -.045 * dip - .035 * up))


def death(t):
    """Collapse onto belly/side, head drops, legs tuck, tail goes limp. Non-looping."""
    fall = ease(t, .05, .58)
    settle = ease(t, .45, .92)
    jolt = bump(t, 0, .10, .14, .28)
    turn = {
        'hips': (8 * fall + 4 * settle, 26 * fall + 18 * settle, 6 * fall),
        'chest': (12 * fall - 6 * jolt, 18 * fall + 10 * settle, -5 * fall),
        'neck': (26 * fall + 12 * settle - 14 * jolt, 10 * fall, 12 * fall),
        'head': (22 * fall + 16 * settle - 10 * jolt, 16 * fall, 14 * fall),
        'jaw': .55 * jolt + .25 * fall,
        'ear.L': (-42 * fall, 0, 0), 'ear.R': (-42 * fall, 0, 0),
    }
    turn.update({f'tail{k}': (-18 * fall - 6 * settle, 8 * fall, 10 * fall) for k in (1, 2, 3, 4)})
    feet = {
        'front.L': (-.08 * fall, .04 * jolt, 30 * fall),
        'front.R': (.06 * fall, .02 * jolt, 25 * fall),
        'hind.L': (.08 * fall, 0, -24 * fall),
        'hind.R': (-.04 * fall, 0, -20 * fall),
    }
    return dict(turn=turn, hips=(.05 * fall, .04 * fall, -.30 * fall - .06 * settle), feet=feet, blink=ease(t, .15, .45))


def rear_swipe(t):
    """Heavy bear-like rear up on hind legs, then smash both forepaws down."""
    rear = bump(t, 0, .36, .44, .60)
    slam = bump(t, .48, .62, .72, .96)
    turn = {
        'hips': (-34 * rear + 10 * slam, 0, 4 * rear - 4 * slam),
        'chest': (-22 * rear + 18 * slam, 0, 8 * rear - 10 * slam),
        'neck': (14 * rear - 12 * slam, 0, 0),
        'head': (16 * rear - 10 * slam, 0, 0),
        'jaw': 1.2 * rear + 1.4 * slam,
        'ear.L': (-28 * (rear + slam), 0, 0), 'ear.R': (-28 * (rear + slam), 0, 0),
    }
    turn.update({f'tail{k}': (-12 * rear + 6 * slam, 0, 6 * S(TAU * 2 * t) * slam) for k in (1, 2, 3, 4)})
    feet = {
        'front.L': (-.08 * rear - .16 * slam, .36 * rear + .04 * S(np.pi * np.clip((t - .62) / .28, 0, 1)), -30 * rear + 12 * slam),
        'front.R': (-.06 * rear - .14 * slam, .30 * rear, -26 * rear + 10 * slam),
    }
    return dict(turn=turn, hips=(0, .06 * rear - .10 * slam, .06 * rear - .10 * slam), feet=feet)


# Clip name: function, frames, looping.
LIBRARY = {'Idle': (idle, 72, True), 'Walk': (walk, 30, True), 'Run': (run, 15, True),
         'Bite': (bite, 30, False), 'Howl': (howl, 84, False), 'Hurt': (hurt, 20, False),
           'Swipe': (swipe, 30, False), 'Roar': (roar, 66, False),
           'Death': (death, 36, False), 'RearSwipe': (rear_swipe, 34, False)}
CLIPS = ('Idle', 'Walk', 'Run', 'Bite', 'Howl', 'Hurt')

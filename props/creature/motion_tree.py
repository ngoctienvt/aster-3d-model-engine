"""Clips for a rooted tree boss: one trunk with an eye, two eye covers, foliage pads and a ring of root whips."""
import numpy as np

FPS = 30
S = np.sin
TAU = 2 * np.pi


def ease(t, a, b):
    k = np.clip((t - a) / max(b - a, 1e-6), 0, 1)
    return k * k * (3 - 2 * k)


def bump(t, a, b, c, d):
    return ease(t, a, b) * (1 - ease(t, c, d))


def outward(deg, angle):
    """Euler turn (applied X, then Y, then Z) that tips a part away from the trunk by `angle` degrees."""
    a, w = np.radians(deg), np.radians(angle)
    x, y = np.cos(a), np.sin(a)               # Level axis square to the heading (sin a, -cos a).
    c, s, k = np.cos(w), np.sin(w), 1 - np.cos(w)
    m = np.array([[c + x * x * k, x * y * k, y * s], [x * y * k, c + y * y * k, -x * s], [-y * s, x * s, c]])
    return tuple(np.degrees([np.arctan2(m[2, 1], m[2, 2]), -np.arcsin(np.clip(m[2, 0], -1, 1)), np.arctan2(m[1, 0], m[0, 0])]))


def compose(info, lean, twist, open_, whip, sway):
    """`open_`: -1 shut, 0 resting, 1 wide. `whip(i, deg)` gives the outward bend of the three joints."""
    turn = {'hips': (lean * .35, 0, twist * .3), 'trunk': (lean * .65, 0, twist * .7), 'crown': (lean * .4 + 1.5 * sway, 1.5 * sway, 0),
            'cover_l': (0, 0, 26 * open_ if open_ > 0 else 44 * open_), 'cover_r': (0, 0, -26 * open_ if open_ > 0 else -44 * open_)}
    for i in range(1, 5):
        turn[f'pad{i}'] = (3 * S(sway + i) + lean * .15, 2.5 * sway * (-1) ** i, 0)
    for i, deg in enumerate(info['whips'], 1):
        for part, angle in zip('abc', whip(i, deg)):
            turn[f'whip{i}{part}'] = outward(deg, angle)
    return dict(turn=turn, hips=(0, 0, 0))


def idle(t, info):
    b = S(TAU * t)
    blink = -bump(t, .60, .66, .69, .76)

    def whip(i, _):
        return 5 * S(TAU * t + i * 1.1), 9 * S(TAU * t + i * 1.1 - .8), 15 * S(TAU * t + i * 1.1 - 1.6)
    return compose(info, 1.2 * b, 1.5 * S(TAU * t - .7), blink, whip, b)


def attack(t, info):
    """Shuts the eye while the front whips rear up, then stares and lashes them down in front."""
    wind, hit = bump(t, 0, .34, .40, .52), bump(t, .42, .56, .70, .98)

    def whip(i, deg):
        front = 1. if abs(deg) < 60 else .35
        return front * (-34 * wind + 52 * hit), front * (-30 * wind + 40 * hit), front * (-34 * wind + 24 * hit)
    return compose(info, -7 * wind + 11 * hit, 0, -wind + hit, whip, S(TAU * 3 * t) * hit)


def spell(t, info):
    """Every whip closes over the trunk, the eye opens wide, and the ring slams outwards."""
    rise, burst = bump(t, 0, .35, .58, .70), bump(t, .58, .70, .84, 1.)
    shake = S(TAU * 11 * t) * bump(t, .26, .36, .54, .62)

    def whip(i, _):
        return -36 * rise + 50 * burst + 1.5 * shake, -26 * rise + 42 * burst, -30 * rise + 26 * burst + 4 * shake
    return compose(info, -6 * rise + 6 * burst, 1.2 * shake, -bump(t, 0, .12, .20, .32) + bump(t, .22, .34, .86, 1.), whip, .8 * shake)


def death(t, info):
    k, limp = ease(t, .10, .90), ease(t, .0, .55)
    shake = S(TAU * 9 * t) * (1 - ease(t, .1, .5)) * ease(t, 0, .06)

    def whip(i, _):
        j = ease(t, .04 * i, .45 + .05 * i)
        return 34 * j, 44 * j, 40 * j
    now = compose(info, 20 * k + 2 * shake, 9 * k, -limp, whip, shake)
    for i in range(1, 5):
        now['turn'][f'pad{i}'] = (10 * k, (12 if i % 2 else -12) * k, 0)
    return now


LIBRARY = {'Idle': (idle, 96, True), 'Attack': (attack, 34, False), 'Spell': (spell, 48, False), 'Death': (death, 48, False)}
CLIPS = tuple(LIBRARY)

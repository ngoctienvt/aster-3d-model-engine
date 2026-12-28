"""Clips for the lotus tree boss: hinged petals around a core, a ring of roots, blossom pads and dead claw branches."""
import numpy as np
from motion_tree import FPS, TAU, bump, ease, outward

S = np.sin


def compose(info, bloom, lean, whip, claw, sway, fallen=False):
    """`bloom` opens each petal in degrees by its number."""
    turn = {'hips': (lean * .3, 0, 0), 'trunk': (lean * .7, 0, 1.5 * sway), 'core': (0, 0, 0)}
    for i, deg in enumerate(info['petals'], 1):
        free = 1. if i <= info['outer'] or abs(deg) > 60 or fallen else .12      # Inner petals behind the core never bow over it.
        turn[f'petal{i}'] = outward(deg, free * bloom(i))
    for i in range(1, 5):
        turn[f'pad{i}'] = (2.5 * S(sway + i), 2.5 * sway * (-1) ** i, 0)
    for i in range(1, 4):
        turn[f'claw{i}'] = (claw + 3 * sway, 2 * sway, claw * .4 * (-1) ** i)
    for i, deg in enumerate(info['whips'], 1):
        for part, angle in zip('abc', whip(i, deg)):
            turn[f'whip{i}{part}'] = outward(deg, angle)
    return dict(turn=turn, hips=(0, 0, 0))


def idle(t, info):
    b = S(TAU * t)
    return compose(info, lambda i: 2.5 + 2.5 * S(TAU * t - i * .35), .8 * b, lambda i, _: (0, 1.5 * S(TAU * t + i), 3 * S(TAU * t + i - .8)), 2 * b, b)


def attack(t, info):
    """The bud clenches and the front roots lift, then petals snap open and the roots hammer the ground."""
    wind, hit = bump(t, 0, .34, .40, .52), bump(t, .42, .56, .70, .98)

    def whip(i, deg):
        front = 1. if abs(deg) < 100 else .3
        return front * (-42 * wind + 8 * hit), front * (-34 * wind + 4 * hit), front * (-26 * wind)
    return compose(info, lambda i: -3 * wind + (20 if i <= info['outer'] else 9) * hit, -5 * wind + 8 * hit, whip, -26 * wind + 16 * hit, S(TAU * 3 * t) * hit)


def spell(t, info):
    """Full bloom: the ring of petals falls open from the outside in and bares the burning core."""
    rise = bump(t, 0, .45, .82, 1.)
    beat = bump(t, .56, .68, .76, .92)
    shake = S(TAU * 11 * t) * bump(t, .30, .40, .54, .62)

    def bloom(i):
        late = bump(t, .02 * i, .40 + .012 * i, .82, 1.)
        return (46 if i <= info['outer'] else 24) * late + 8 * beat + shake
    return compose(info, bloom, -3 * rise + 3 * beat, lambda i, _: (-24 * rise + 30 * beat, -20 * rise + 20 * beat, -20 * rise), -30 * rise + 26 * beat, shake)


def death(t, info):
    k = ease(t, .15, .92)
    shake = S(TAU * 9 * t) * (1 - ease(t, .1, .5)) * ease(t, 0, .06)

    def bloom(i):
        return (78 if i <= info['outer'] else 52) * ease(t, .03 * i, .42 + .04 * i) + 2 * shake
    now = compose(info, bloom, 16 * k, lambda i, _: (4 * k, 8 * k, 10 * k), 30 * k, shake, True)
    for i in range(1, 5):
        now['turn'][f'pad{i}'] = (12 * k, -14 * k, 0)
    return now


LIBRARY = {'Idle': (idle, 96, True), 'Attack': (attack, 34, False), 'Spell': (spell, 48, False), 'Death': (death, 48, False)}
CLIPS = tuple(LIBRARY)

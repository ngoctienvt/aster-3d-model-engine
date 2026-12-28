"""Clips for a reared bone centipede: spine wave, legs that ripple in turn, scythe arms, hinged ribs around an egg."""
import numpy as np
from motion_tree import FPS, TAU, bump, ease

S = np.sin


def about(axis, angle):
    """Euler turn (X, then Y, then Z) around any axis."""
    x, y, z = np.asarray(axis, float) / np.linalg.norm(axis)
    w = np.radians(angle)
    c, s, k = np.cos(w), np.sin(w), 1 - np.cos(w)
    m = np.array([[c + x * x * k, x * y * k - z * s, x * z * k + y * s], [y * x * k + z * s, c + y * y * k, y * z * k - x * s], [z * x * k - y * s, z * y * k + x * s, c + z * z * k]])
    return tuple(np.degrees([np.arctan2(m[2, 1], m[2, 2]), -np.arcsin(np.clip(m[2, 0], -1, 1)), np.arctan2(m[1, 0], m[0, 0])]))


def compose(info, rear, yaw, head, mouth, arms, ribs, tail, legs, hips=(0, 0, 0)):
    """`rear`: forward bend spread over the reared spine. `arms`: (raise, reach) in degrees. `legs(k)`: (swing, lift)."""
    share = (.18, .26, .28, .28)
    turn = {f'up{k + 1}': (rear * w, 0, yaw * w) for k, w in enumerate(share)}
    turn |= {'hips': (0, 0, 0), 'head': head, 'mouth': (mouth, 0, 0)}
    for tag, s in (('l', 1), ('r', -1)):
        turn[f'scythe_{tag}1'] = (arms[0], 0, s * arms[0] * .25)
        turn[f'scythe_{tag}2'] = (arms[1], 0, 0)
        turn[f'rib_{tag}'] = (0, 0, s * ribs)
    for k in range(1, 8):
        turn[f'tail{k}'] = tail(k)
    for order, (name, axis) in enumerate(info['leg_axes'].items()):
        swing, lift = legs(order)
        for tag, s in (('l', 1), ('r', -1)):
            a, up = (swing, lift) if s > 0 else (-legs(order + 3)[0], legs(order + 3)[1])
            roll = about(axis, s * up)
            turn[name + tag] = (roll[0], roll[1], roll[2] + a)
    return dict(turn=turn, hips=hips)


def idle(t, info):
    b, late = S(TAU * t), S(TAU * t - 1.)
    return compose(info, 3.5 * b, 5 * late, (-3 * b + 2 * late, 0, 5 * S(TAU * t - 1.8)), 5 + 5 * S(2 * TAU * t), (3 * b, 4 * late), 2 + 2 * b,
                   lambda k: (0, 0, 2.6 * S(TAU * t - .6 * k)), lambda k: (4 * S(TAU * t - .7 * k), 3 * max(0., S(TAU * t - .7 * k + 1.5))))


def walk(t, info):
    b = S(TAU * t)
    return compose(info, 8 + 3 * S(2 * TAU * t), 9 * b, (-7, 0, -6 * b), 8, (4 * b, 6), 3,
                   lambda k: (0, 0, 7 * S(TAU * t - .8 * k)), lambda k: (20 * S(2 * TAU * t - .9 * k), 15 * max(0., S(2 * TAU * t - .9 * k + 1.57))), (.05 * b, 0, .03 * S(2 * TAU * t)))


def attack(t, info):
    """Rears back with both scythes high, then the whole front drops and cuts."""
    wind, hit = bump(t, 0, .34, .40, .52), bump(t, .42, .56, .70, .98)
    return compose(info, -20 * wind + 46 * hit, 0, (10 * wind - 12 * hit, 0, 0), 26 * wind - 4 * hit, (-46 * wind + 30 * hit, -34 * wind + 34 * hit), 4 * wind,
                   lambda k: (0, 0, (4 * wind - 6 * hit) * (1 if k % 2 else -1)), lambda k: (0, 6 * wind * (k < 5)), (0, .15 * wind - .30 * hit, 0))


def spell(t, info):
    """Ribs swing open and bare the egg while the body stands tall and shrieks."""
    rise, burst = bump(t, 0, .35, .74, .96), bump(t, .56, .70, .80, .98)
    shake = S(TAU * 12 * t) * bump(t, .28, .38, .60, .70)
    return compose(info, -24 * rise + 10 * burst, 1.5 * shake, (-20 * rise + 8 * burst + 2 * shake, 0, 0), 30 * rise, (-24 * rise - 14 * burst, -20 * rise - 16 * burst), 58 * rise,
                   lambda k: (0, 0, 5 * rise * S(k * 1.3 + 9 * t)), lambda k: (5 * shake, 10 * rise * (k % 2)))


def death(t, info):
    k, limp = ease(t, .12, .80), ease(t, .05, .60)
    shake = S(TAU * 9 * t) * (1 - ease(t, .1, .5)) * ease(t, 0, .06)
    now = compose(info, 96 * k - 14 * bump(t, 0, .12, .16, .34), 26 * k + 3 * shake, (-26 * k, 0, 22 * k), 20 * limp, (34 * limp, 22 * limp), 16 * k,
                  lambda j: (0, 0, 3 * k * (1 if j % 2 else -1)), lambda j: (6 * S(j) * k, 34 * ease(t, .2 + .02 * j, .6 + .02 * j)))
    return now


LIBRARY = {'Idle': (idle, 96, True), 'Walk': (walk, 40, True), 'Attack': (attack, 34, False), 'Spell': (spell, 48, False), 'Death': (death, 48, False)}
CLIPS = tuple(LIBRARY)

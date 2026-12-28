"""Region rocks: ridge walls, standing stone, moon-gazing wolf rock, waterfall cliff, beast den."""
import math
from recipes.land_shared import tilt, turn_z

WATER = dict(color=(.62, .82, .84, 1), roughness=.6)


def _wall(k, parts):
    k.begin('rock')
    for i, (x, y, w, d, h, turn) in enumerate(parts):
        k.crag((x, y, 0), (w, d, h), 'ink_cliff', sides=7, tiers=4 if h > 4 else 3, seed=13 + i * 17, lean=(.25 * (-1) ** i, .15),
               tilt_top=.28, wobble=.045, turn=turn_z(turn))


def ridge_1(k):
    _wall(k, [(-2.4, .2, 5.0, 4.6, 5.4, 8), (1.4, -.1, 5.2, 4.8, 6.6, -14), (4.0, .3, 3.8, 4.0, 4.2, 24), (-.6, -2.0, 3.2, 2.2, 2.2, 10), (3.0, -2.0, 2.6, 2.0, 1.5, -20)])


def ridge_2(k):
    _wall(k, [(-3.0, -.1, 4.4, 4.4, 6.2, -20), (.4, .3, 4.8, 4.4, 4.6, 12), (3.4, 0, 4.8, 4.6, 5.8, 30), (-1.2, -2.1, 3.0, 2.2, 1.9, 0), (1.9, 2.0, 3.4, 2.2, 2.4, 15)])


def standing(k):
    k.begin('rock')
    k.crag((0, 0, 0), (2.0, 1.7, 5.4), 'ink_cliff', sides=6, tiers=4, seed=7, lean=(.5, .1), tilt_top=.3, wobble=.03)
    k.crag((.9, -.6, 0), (1.5, 1.2, 1.8), 'ink_cliff', sides=6, tiers=2, seed=29, lean=(.2, -.1), wobble=.02)
    k.crag((-.9, .4, 0), (1.3, 1.2, 1.2), 'ink_cliff', sides=6, tiers=2, seed=41, wobble=.02)


def moon(k):
    """A leaning rock that reads as a wolf raising its muzzle; profile faces the camera."""
    k.begin('rock')
    k.crag((.8, 0, 0), (6.4, 4.4, 3.4), 'ink_cliff', sides=8, tiers=3, seed=5, lean=(-.7, 0), tilt_top=.3, wobble=.05)
    k.crag((-.9, 0, 1.6), (3.4, 2.9, 4.6), 'ink_cliff', sides=7, tiers=3, seed=19, lean=(-1.1, 0), tilt_top=.15, wobble=.04)
    k.stone((-2.0, 0, 6.3), (2.9, 2.3, 2.3), 'ink_cliff', cuts=6, seed=3, wobble=.03, flat_bottom=False)
    # Upper muzzle raised to the sky, lower jaw open beneath it.
    k.crag((-2.5, 0, 6.5), (1.75, 1.5, 2.7), 'ink_cliff', sides=7, tiers=3, seed=11, tilt_top=.08, wobble=.015, turn=tilt(y=-48))
    k.crag((-2.5, 0, 5.7), (1.2, 1.15, 1.9), 'ink_cliff', sides=6, tiers=2, seed=23, wobble=.01, turn=tilt(y=-84))
    for side in (-1, 1):
        k.crag((-1.3, side * .75, 6.9), (1.0, .6, 1.05), 'ink_cliff', sides=5, tiers=2, seed=31 + side, wobble=.01, turn=tilt(x=-side * 14, y=52))
    # Brush tail curled along the ground.
    k.tube([(3.6, .4, .8), (5.2, -.4, .9), (5.6, -1.7, .7), (4.6, -2.5, .4)], [.8, .85, .7, .2], 'ink_cliff', segs_lo=7, wobble=.04)
    k.crag((3.4, -1.4, 0), (2.4, 2.0, 1.6), 'ink_cliff', sides=6, tiers=2, seed=47, wobble=.02)


def waterfall(k):
    k.begin('rock')
    for x, y, w, d, h, s in ((-5.6, .8, 5.6, 5.4, 7.2, 3), (-2.6, 1.9, 4.4, 4.4, 9.0, 11), (2.7, 1.9, 4.6, 4.4, 8.4, 19), (5.8, .9, 5.6, 5.2, 6.6, 27),
                             (0, 2.9, 4.2, 3.4, 7.6, 35), (-4.0, -2.0, 3.0, 2.4, 2.4, 43), (4.2, -2.1, 3.2, 2.4, 2.8, 51)):
        k.crag((x, y, 0), (w, d, h), 'ink_cliff', sides=7, tiers=4, seed=s, lean=(-.1 * x / 5, .2), tilt_top=.25, wobble=.05)
    for i in range(11):
        a = math.pi + math.pi * i / 10
        k.stone((4.6 * math.cos(a), -2.3 + 3.4 * math.sin(a), .22), (1.15, .95, .7), 'ink_stone_dark', cuts=6, seed=i * 3 + 1)
    k.begin('water', solid_mat=WATER, mat_name='fall-water', cull=False)
    k.cloth(lambda u, v: ((u - .5) * (2.5 + .5 * v), 1.0 - .4 * math.sin(v * 1.57) - 1.2 * v, 7.6 * (1 - v ** 1.25) + .15), 'x', nu_lo=6, nv_lo=10, thick=.06)
    k.lathe([(0, .16), (4.2, .16)], 'x', segs_lo=24, center=(0, -2.6, 0), cap_top=False, cap_bot=False)


def den(k):
    """Rock den: a dark mouth facing the camera under a heavy lintel."""
    k.begin('rock')
    k.crag((-2.0, .3, 0), (2.7, 3.4, 2.7), 'ink_cliff', sides=7, tiers=3, seed=5, lean=(.3, 0), wobble=.03)
    k.crag((2.0, .3, 0), (2.8, 3.4, 3.0), 'ink_cliff', sides=7, tiers=3, seed=17, lean=(-.3, 0), wobble=.03)
    k.crag((0, 1.8, 0), (4.6, 2.8, 3.4), 'ink_cliff', sides=8, tiers=3, seed=29, wobble=.03)
    k.stone((0, .2, 2.75), (5.0, 3.2, 1.3), 'ink_cliff', cuts=7, seed=9, wobble=.03, flat_bottom=False, turn=tilt(y=5))
    k.slab((0, .25, 1.05), (2.6, .4, 2.1), 'ink_obsidian', bevel=0)
    k.slab((0, -.6, .03), (2.3, 1.7, .06), 'ink_black_root', bevel=0)


def pond(k):
    """Shallow still pool with a broken stone rim, open on the camera side."""
    k.begin('rock')
    for i in range(17):
        a = math.tau * i / 17
        if i in (11, 12, 13):
            continue
        reach = 4.05 + .3 * math.sin(i * 2.3)
        size = .75 + .3 * math.sin(i * 1.7) ** 2
        k.stone((reach * math.cos(a), reach * math.sin(a), .12), (size * 1.2, size, .5), 'ink_stone_dark', cuts=6, seed=i * 5 + 2)
    k.begin('water', solid_mat=WATER, mat_name='still-water', cull=False)
    k.lathe([(0, .006), (4.1, .006)], 'x', segs_lo=28, center=(0, 0, 0), cap_top=False, cap_bot=False)

"""Small ambient animals, 200-450 triangles. They face -Y; wings spread along X so the game can flap them."""
import math
from recipes.land_shared import tilt


def _legs(k, xs, ys, top, r, mat):
    for x in xs:
        for y in ys:
            k.rod((x, y, top / 2), (0, 0, 1), r, top, mat)


def hen(k):
    k.begin('body')
    k.tube([(0, .34, .5), (0, .12, .36), (0, -.12, .36), (0, -.24, .56), (0, -.27, .66)], [.05, .17, .17, .09, .08], 'ink_fur_brown', segs_lo=7)
    k.tube([(0, -.32, .66), (0, -.42, .64)], [.035, .01], 'old_gold', segs_lo=4)
    k.slab((0, -.26, .77), (.03, .14, .09), 'ink_cloth_cinnabar')
    _legs(k, (-.07, .07), (0,), .22, .015, 'old_gold')


def duck(k):
    k.begin('body')
    k.tube([(0, .36, .3), (0, .12, .2), (0, -.14, .2), (0, -.26, .4), (0, -.29, .5)], [.04, .17, .17, .07, .085], 'ink_fur_white', segs_lo=7)
    k.tube([(0, -.35, .49), (0, -.5, .46)], [.045, .03], 'old_gold', segs_lo=4)


def rabbit(k):
    k.begin('body')
    k.tube([(0, .3, .18), (0, .16, .24), (0, -.08, .2), (0, -.24, .32), (0, -.36, .3)], [.05, .18, .14, .11, .04], 'ink_fur_white', segs_lo=7)
    for x in (-.05, .05):
        k.tube([(x, -.22, .4), (x * 1.4, -.14, .56), (x * 1.6, -.08, .66)], [.03, .04, .01], 'ink_fur_white', segs_lo=4)
    k.stone((0, .33, .24), (.13, .13, .13), 'ink_silk', cuts=0, subdiv=1)


def squirrel(k):
    k.begin('body')
    k.tube([(0, .1, .1), (0, .02, .2), (0, -.1, .3), (0, -.2, .3)], [.1, .11, .08, .02], 'ink_fur_brown', segs_lo=6)
    k.tube([(0, .12, .1), (0, .32, .22), (0, .3, .46), (0, .42, .56)], [.05, .1, .11, .03], 'ink_fur_brown', segs_lo=6)


def monkey(k):
    k.begin('body')
    k.tube([(0, .1, .1), (0, .08, .35), (0, 0, .62), (0, -.02, .72)], [.2, .21, .15, .08], 'ink_fur_brown', segs_lo=8)
    k.stone((0, -.05, .86), (.32, .3, .3), 'ink_fur_brown', cuts=0, subdiv=1, flat_bottom=False)
    k.stone((0, -.16, .84), (.2, .14, .2), 'ink_bone', cuts=0, subdiv=1, flat_bottom=False)
    for s in (-1, 1):
        k.tube([(s * .15, 0, .58), (s * .3, -.18, .38), (s * .14, -.32, .3)], [.06, .05, .035], 'ink_fur_brown', segs_lo=5)
        k.tube([(s * .13, 0, .14), (s * .26, -.26, .26), (s * .22, -.34, .03)], [.08, .06, .04], 'ink_fur_brown', segs_lo=5)
    k.tube([(0, .25, .1), (.1, .5, .12), (.25, .55, .35)], [.035, .03, .02], 'ink_fur_brown', segs_lo=4)


def heron(k):
    k.begin('body')
    k.tube([(0, .42, .72), (0, .15, .82), (0, -.1, .86), (0, -.26, 1.1), (0, -.16, 1.34), (0, -.26, 1.46)], [.03, .15, .14, .06, .045, .06], 'ink_fur_white', segs_lo=7)
    k.tube([(0, -.31, 1.46), (0, -.62, 1.4)], [.03, .006], 'old_gold', segs_lo=4)
    k.tube([(0, .3, .74), (0, .52, .64)], [.09, .02], 'ink_fur_dark', segs_lo=5)
    _legs(k, (-.05, .05), (.05,), .74, .016, 'ink_fur_dark')


def _bird(k, mat, size):
    k.begin('body')
    k.tube([(0, .5 * size, .02), (0, .22 * size, 0), (0, -.12 * size, .02), (0, -.3 * size, .05), (0, -.44 * size, .03)], [.05 * size, .11 * size, .12 * size, .08 * size, .01], mat, segs_lo=6)
    for s in (-1, 1):
        def wing(u, v):
            chord = .36 * (1 - .75 * u ** 1.5)
            return s * size * (.05 + .8 * u), size * (-.14 + .16 * u + chord * v), size * (.05 + .02 * math.sin(v * 3))
        k.cloth(wing, mat, nu_lo=4, nv_lo=1, nu_hi=16, nv_hi=6, thick=.02 * size)


def crow(k):
    _bird(k, 'ink_fur_dark', .95)


def sparrow(k):
    _bird(k, 'ink_fur_brown', .5)


def crane_fly(k):
    _bird(k, 'ink_fur_white', 1.5)

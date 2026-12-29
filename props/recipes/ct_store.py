"""Cultivation Together — Sect Storehouse / Granary (2x2 tiles = 3.0m x 3.0m).

Matches Art Style Bible assets.png top-right: elevated timber granary on stone footings,
vertical plank walls, double wooden doors + entry steps, grain sacks & supply crates outside,
hanging golden wheat sheaf, and curved ink-teal tiled roof (separate 'roof' part).
"""
import math
from mathutils import Matrix

NAME = 'ct_store'
TEXTURE = 2304
INK_MODE = True
SMOOTH_NORMALS = False
CAGE = .035
AO_DISTANCE = .55
AO_STRENGTH = .42
FOOTPRINT = (2, 2)
TILE_SPAN = 1.5


def foundation(k):
    k.slab((0., 0., .035), (2.94, 2.94, .07), 'ql_stone_dark')
    for row in range(6):
        for col in range(6):
            k.slab(((col - 2.5) * .49, (row - 2.5) * .49, .083),
                   (.477, .477, .054), 'ql_stone', bevel=.008)
    for side in (-1, 1):
        for depth in (-1, 1):
            px, py = side * .96, depth * .81
            k.slab((px, py, .235), (.28, .28, .25), 'ql_stone', bevel=.014)
            k.slab((px, py, .365), (.225, .225, .06), 'ql_stone_dark')
            k.slab((px, py, 1.135), (.155, .155, 1.51), 'ql_wood_dark', bevel=.008)
    k.slab((0., 0., .49), (2.17, 1.87, .13), 'ql_wood_dark', bevel=.009)
    for row in range(9):
        k.slab((0., (row - 4) * .19, .57), (2., .184, .05), 'ql_wood_x')
    for step in range(4):
        k.slab((0., -1.36 + step * .124, .17 + step * .115), (.75, .13, .105), 'ql_wood_light', bevel=.006)
    for side in (-1, 1):
        k.slab((side * .397, -1.17, .334), (.08, .715, .105), 'ql_wood_x',
               turn=Matrix.Rotation(.733, 4, 'X'))


def walls(k):
    for side in (-1, 1):
        for index in range(8):
            k.slab((side * .96, (index - 3.5) * .184, 1.205), (.088, .177, 1.26), 'ql_wood', bevel=.005)
        for index in range(2):
            k.slab((side * (.581 + index * .201), -.81, 1.205), (.194, .088, 1.26), 'ql_wood')
        for height in (.67, 1.55, 1.865):
            k.slab((side * .96, 0., height), (.137, 1.62, .095), 'ql_wood_dark')
        k.slab((0., side * .81, 1.865), (2.22, .15, .10), 'ql_wood_dark')
        k.slab((0., side * .81, 1.613), (1.88, .13, .103), 'ql_wood_x')
        k.slab((side * .47, -.81, 1.081), (.101, .162, .97), 'ql_wood_dark')
        for index in range(3):
            k.slab((side * (.072 + index * .138), -.82, 1.08), (.132, .098, .968), 'ql_wood')
        for height in (.658, 1.501):
            k.slab((side * .21, -.881, height), (.40, .044, .067), 'ql_wood_x')
        k.slab((side * .108, -.928, 1.047), (.047, .044, .094), 'ql_gold')
    for index in range(10):
        k.slab(((index - 4.5) * .177, .81, 1.205), (.17, .088, 1.26), 'ql_wood')
        k.slab(((index - 4.5) * .177, -.81, 1.74), (.065, .081, .178), 'ql_wood_dark')
    k.slab((0., -.9, 1.092), (.62, .061, .081), 'ql_wood_dark')


def crate(k, px, py, base):
    k.slab((px, py, base + .18), (.365, .365, .36), 'ql_wood_light', bevel=.006)
    for side in (-1, 1):
        for depth in (-1, 1):
            k.slab((px + side * .178, py + depth * .178, base + .18), (.044, .044, .36), 'ql_wood')
        for height in (.029, .331):
            k.slab((px, py + side * .18, base + height), (.354, .04, .064), 'ql_wood_x')
            k.slab((px + side * .18, py, base + height), (.04, .354, .064), 'ql_wood_x')


def supplies(k):
    for position in ((1.245, -.396, .11), (1.245, .044, .11), (1.245, .044, .472), (-.604, .464, .595)):
        crate(k, *position)
    for px, py, base, height in ((-.995, -1.183, .11, .628), (-.61, -1.234, .11, .485),
                                  (-.162, .49, .595, .67), (.33, .474, .595, .56)):
        k.sack((px, py, base), (.432, .399, height), 'ql_sack')
        k.lathe([(.088, height * .836), (.088, height * .884)], 'ql_wood_dark',
                center=(px, py, base), segs_hi=12, segs_lo=6)
    k.slab((1.098, .254, 1.608), (.262, .074, .079), 'ql_wood_dark')
    for index in range(-2, 3):
        offset = index * .052
        k.tube([(1.165, .254, 1.62), (1.165, .254 + offset * .32, 1.466),
                (1.19, .254 + offset, 1.232), (1.2, .254 + offset * 1.45, 1.012 + abs(offset))],
               [.017, .016, .046, .009], 'ql_wheat', segs_hi=10, segs_lo=5)
    k.lathe([(.063, 1.449), (.063, 1.49)], 'ql_wood_dark', center=(1.165, .254, 0.), segs_lo=6)


def build(k):
    k.begin('body')
    foundation(k)
    walls(k)
    supplies(k)

    k.begin('roof')
    k.roof((0.0, 0.0, 1.94), (3.12, 2.74, 0.92), 'ql_tile',
           sag=0.16, eave_lift=0.16, thick=0.085, tile_cols=20,
           ridge_mat='ql_tile_trim', nu_lo=10, nv_lo=8)
    for side in (-1, 1):
        fx = 1.55 * side
        k.tube([(fx - side * 0.07, 0.0, 2.88), (fx + side * 0.07, 0.0, 3.04)],
               [0.064, 0.036], 'ql_tile_trim', segs_hi=10, segs_lo=5)
        k.rod((fx + side * 0.08, 0.0, 3.06), (side * 0.3, 0.0, 1.0), 0.036, 0.042, 'ql_gold', bevel=.005)
    for side in (-1, 1):
        k.slab((side * .96, 0., 2.284), (.112, .104, .794), 'ql_wood_dark')
        for depth in (-1, 1):
            k.slab((side * .96, depth * .38, 2.12), (.105, .088, .89), 'ql_wood_x',
                   turn=Matrix.Rotation(depth * .996, 4, 'X'))

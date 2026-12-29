import math
from mathutils import Matrix

NAME = 'ct_door'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = False
CAGE = .025
AO_DISTANCE = .36
AO_STRENGTH = .38
FOOTPRINT = (1, 1)
TILE_SPAN = 1.5
MARKERS = {'door': (0, 0, 0)}


def build(kit):
    box = kit.slab
    kit.begin('frame')
    for side in (-1, 1):
        box((side*.657, 0, 1), (.186, .28, 2), 'ql_wood_dark')
        box((side*.65, 0, .14), (.2, .34, .28), 'ql_stone')
    box((0, 0, 2.02), (1.5, .35, .18), 'ql_tile')
    for side in (-1, 1):
        box((side*.647, 0, 1.82), (.205, .376, .119), 'ql_wood', bevel=.016)
        box((side*.647, 0, .31), (.204, .32, .066), 'ql_wood_light', bevel=.009)
    for column in range(-4, 5):
        kit.tube([(column*.16, -.174, 2.11), (column*.16, .174, 2.11)], .034, 'ql_tile_trim', segs_lo=6)
    kit.begin('leaf', pivot=(-.55, 0, 0))
    for side in (-1, 1):
        for column in (-.45, -.225, 0, .225, .45):
            box((column, side*.052, .67), (.025, .021, .92), 'ql_wood_dark')
        for direction in (-1, 1):
            for height in (.32, 1):
                kit.tube([(0, side*.079, height), (direction*.294, side*.079, .66)],
                         .032, 'ql_wood_light', segs_lo=6)
    for level in (1.36, 1.72):
        box((0, 0, level), (1.08, .118, .04), 'ql_wood_dark')
    box((0, 0, .63), (1.1, .1, 1.22), 'ql_cinnabar')
    for column in range(-3, 4):
        box((column*.166, 0, 1.54), (.06, .1, .67), 'ql_wood')
    for height in (.17, 1.18, 1.88):
        box((0, 0, height), (1.1, .14, .105), 'ql_wood_dark')
    box((.39, 0, .89), (.12, .24, .13), 'ql_gold')

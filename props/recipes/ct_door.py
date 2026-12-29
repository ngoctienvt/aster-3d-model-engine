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
    kit.begin('leaf', pivot=(-.55, 0, 0))
    box((0, 0, .63), (1.1, .1, 1.22), 'ql_cinnabar')
    for column in range(-3, 4):
        box((column*.166, 0, 1.54), (.06, .1, .67), 'ql_wood')
    for height in (.17, 1.18, 1.88):
        box((0, 0, height), (1.1, .14, .105), 'ql_wood_dark')
    box((.39, 0, .89), (.12, .24, .13), 'ql_gold')

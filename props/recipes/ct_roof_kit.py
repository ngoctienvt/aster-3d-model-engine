import math
from mathutils import Matrix

NAME = 'ct_roof_kit'
TEXTURE = 1024
INK_MODE = True
SMOOTH_NORMALS = False
CAGE = .025
AO_DISTANCE = .36
AO_STRENGTH = .38
FOOTPRINT = (1, 1)
TILE_SPAN = 1.5
MARKERS = {}


def build(kit):
    box = kit.slab
    for shape in ('edge', 'corner_out', 'corner_in', 'ridge', 'fill'):
        kit.begin(shape)
        box((0, 0, .06), (1.5, 1.5, .12), 'ql_tile', bevel=0)
        for column in range(-3, 4):
            box((column*.207, 0, .138), (.052, 1.5, .036), 'ql_tile_trim', bevel=0)
        if shape in ('edge', 'corner_out'):
            box((0, .69, .19), (1.5, .12, .068), 'ql_wood_dark', bevel=0)
        if shape == 'corner_out':
            box((.69, -.06, .19), (.12, 1.38, .068), 'ql_wood_dark', bevel=0)
        if shape == 'corner_in':
            box((.55, .55, .2), (.37, .37, .088), 'ql_tile_trim')
        if shape == 'ridge':
            box((0, 0, .23), (1.5, .19, .148), 'ql_tile_trim', bevel=0)

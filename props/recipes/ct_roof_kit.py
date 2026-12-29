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
        kit.tile_panel((1.5, 1.5), .12)
        for row in range(-3, 4):
            box((0, row*.1875, .123), (1.5, .018, .014), 'ql_tile_trim', bevel=.004)
        if shape.startswith('corner'):
            sign = 1 if shape == 'corner_out' else -1
            kit.tube([(0, 0, .16), (.43, sign*.43, .185), (.71, sign*.71, .26)],
                     [.058, .052, .038], 'ql_tile_trim', segs_lo=8)
        if shape in ('edge', 'corner_out'):
            box((0, .69, .19), (1.5, .12, .068), 'ql_wood_dark', bevel=0)
        if shape == 'corner_out':
            box((.69, -.06, .19), (.12, 1.38, .068), 'ql_wood_dark', bevel=0)
        if shape == 'corner_in':
            box((.55, .55, .2), (.37, .37, .088), 'ql_tile_trim')
        if shape == 'ridge':
            kit.tube([(-.75, 0, .303), (.75, 0, .303)], .061, 'ql_tile', segs_lo=8)
            box((0, 0, .23), (1.5, .19, .148), 'ql_tile_trim', bevel=0)

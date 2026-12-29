import math
from mathutils import Matrix

NAME = 'ct_pen'
TEXTURE = 1024
INK_MODE = True
SMOOTH_NORMALS = False
CAGE = .025
AO_DISTANCE = .36
AO_STRENGTH = .38
FOOTPRINT = (2, 2)
TILE_SPAN = 1.5
MARKERS = {'door': (0, 1.5, 0), 'work_1': (-.75, .75, 0), 'work_2': (.75, 2.25, 0)}


def build(kit):
    box = kit.slab
    kit.begin('body')
    for side in (-1, 1):
        for depth in (-1.2, .08, 1.22):
            height = 1.84 if depth < 1 else 1.02
            box((side*1.22, depth, height/2), (.18, .18, height), 'ql_wood')
            box((side*1.22, depth, height), (.23, .23, .11), 'ql_wood_dark')
        for height in (.33, .74):
            box((side*1.22, 0, height), (.12, 2.44, .15), 'ql_wood_light')
            box((side*.91, 1.22, height), (.64, .12, .15), 'ql_wood_light')
        box((side*.59, 1.22, .5), (.15, .16, 1), 'ql_wood_dark')
        box((0, -.56+side*.64, 1.73), (2.71, .16, .17), 'ql_wood_dark')
    box((0, -1.21, .74), (2.39, .12, 1.48), 'ql_wood')
    for height in (.19, 1.35):
        box((0, -1.29, height), (2.51, .11, .13), 'ql_wood_dark')
    for offset in (-.61, .61):
        kit.tube([(offset-.56, -1.33, .24), (offset+.56, -1.33, 1.33)], .067, 'ql_wood_light', segs_lo=5)
    for offset in (-.69, 0, .69):
        kit.sack((offset, -.78, .34), (.62, .58, .68), 'ql_wheat', tie_mat='ql_wood')
    box((.89, .61, .21), (.4, .85, .42), 'ql_wood_dark')
    box((.89, .61, .43), (.31, .75, .04), 'ql_water')
    kit.begin('roof')
    kit.roof((0, -.56, 1.91), (3.07, 1.81, .65), 'ql_tile', ridge_mat='ql_tile_trim')

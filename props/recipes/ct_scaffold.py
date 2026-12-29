import math
from mathutils import Matrix

NAME = 'ct_scaffold'
TEXTURE = 1024
INK_MODE = True
SMOOTH_NORMALS = False
CAGE = .025
AO_DISTANCE = .36
AO_STRENGTH = .38
FOOTPRINT = (3, 2)
TILE_SPAN = 1.5
MARKERS = {}


def build(kit):
    box = kit.slab
    for width, depth in [(1, 1), (1, 2), (2, 1), (2, 2), (3, 2)]:
        kit.begin(f's{width}x{depth}')
        half = .75*width-.14
        reach = .75*depth-.14
        for side in (-1, 1):
            for end in (-1, 1):
                box((side*half, end*reach, .92), (.116, .116, 1.84), 'ql_wood')
                box((side*half, end*reach, 1.48), (.16, .16, .17), 'ql_sack')
            box((0, side*reach, 1.37), (2*half+.18, .12, .12), 'ql_wood_light')
            box((side*half, 0, 1.37), (.12, 2*reach, .12), 'ql_wood_light')
            kit.tube([(-half, side*reach, .16), (half, side*reach, 1.36)], .056, 'ql_wood', segs_lo=5)
        for offset in (.14, .4):
            box((0, offset-reach, 1.48), (2*half+.14, .24, .09), 'ql_wood_light')

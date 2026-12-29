import math
from mathutils import Matrix

NAME = 'ct_rubble'
TEXTURE = 1024
INK_MODE = True
SMOOTH_NORMALS = False
CAGE = .025
AO_DISTANCE = .36
AO_STRENGTH = .38
FOOTPRINT = (2, 2)
TILE_SPAN = 1.5
MARKERS = {}


def build(kit):
    box = kit.slab
    for size in (1, 2):
        kit.begin(f'r{size}x{size}')
        for index in range(10*size):
            angle = index*2.4
            radius = (.16+.36*(index%5)/4)*size
            height = .18+.09*(index%4)
            box((radius*math.cos(angle), radius*math.sin(angle), height/2), (.29, .22, height), ['ql_stone', 'ql_tile', 'ql_stone_dark'][index%3], turn=Matrix.Rotation(angle, 4, 'Z'), wobble=.002)
        kit.lathe([(.47*size, 0), (.41*size, .14), (.13*size, .33)], 'ql_soil', segs_lo=24)
        for index in range(5*size):
            angle = index*2.4+.78
            radius = (.26+.115*(index%3))*size
            kit.stone((radius*math.cos(angle), radius*math.sin(angle), .135),
                      (.31, .254, .27), 'ql_stone_dark' if index%2 else 'ql_stone',
                      cuts=4, seed=index+63, subdiv=1)
        for index in range(3):
            box(((index-1)*.138, .118, .429+index*.044), (.118, .52, .058), 'ql_tile_trim',
                bevel=.012, turn=Matrix.Rotation(.43, 4, 'X') @ Matrix.Rotation(-.29, 4, 'Z'))
        for side in (-1, 1):
            box((0, side*.19, .4), (size*.98, .14, .14), 'ql_wood', turn=Matrix.Rotation(side*.6, 4, 'Z'))

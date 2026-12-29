import math
from mathutils import Matrix

NAME = 'ct_wall'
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
    for shape, arms in dict(single='', end='N', straight='NS', corner='NE', tee='NEW', cross='NESW').items():
        for version, height in [('full', 2.1), ('low', .52)]:
            kit.begin(shape+'_'+version)
            box((0, 0, height/2), (.29, .29, height), 'ql_wood_dark')
            box((0, 0, height+.045), (.36, .36, .09), 'ql_tile_trim')
            for arm in arms:
                east, north = dict(N=(0, 1), S=(0, -1), E=(1, 0), W=(-1, 0))[arm]
                for level, span, width, material in [(.1, .2, .26, 'ql_stone'), (height/2, height-.4, .18, 'ql_plaster'), (height-.1, .2, .27, 'ql_tile')]:
                    box((east*.4475, north*.4475, level), (.605 if east else width, .605 if north else width, span), material, bevel=0)

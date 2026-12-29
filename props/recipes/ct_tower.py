NAME = 'ct_tower'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
FOOTPRINT = (1, 1)
TILE_SPAN = 1.5
MARKERS = {'door': (0, 1.5, 0), 'work_1': (1.5, 0, 0), 'work_2': (-1.5, 0, 0)}


def build(kit):
    kit.begin('body')
    kit.slab((0, 0, .13), (1.43, 1.43, .26), 'ql_stone_dark', bevel=.03)
    kit.slab((0, 0, .273), (1.36, 1.36, .072), 'ql_stone', bevel=.016)
    for side in (-1, 1):
        for edge in (-1, 1):
            kit.tube([(side*.54, edge*.54, .22), (side*.42, edge*.42, 2.46)], [.137, .099], 'ql_wood', segs_lo=8)
            kit.tube([(side*.5, edge*.5, .48), (-side*.43, edge*.43, 1.96)], .065, 'ql_wood_dark', segs_lo=6)
            kit.tube([(edge*.5, side*.5, .48), (edge*.43, -side*.43, 1.96)], .065, 'ql_wood_dark', segs_lo=6)
    for height, width in ((.43, 1.3), (1.98, 1.16), (2.36, 1.48)):
        kit.slab((0, 0, height), (width, width, .15), 'ql_wood_dark')
    kit.slab((0, 0, 2.47), (1.42, 1.42, .11), 'ql_wood_light')
    kit.lathe([(.51, 2.52), (.46, 2.7)], 'ql_iron')
    for side in (-1, 1):
        for edge in (-1, 1):
            kit.lathe([(.162, .22), (.158, .39), (.134, .46)], 'ql_stone',
                      center=(side*.535, edge*.535, 0), segs_lo=8)
            kit.slab((side*.625, edge*.625, 2.688), (.105, .105, .408), 'ql_wood_dark', bevel=.012)
            kit.slab((side*.625, edge*.625, 2.9), (.138, .138, .065), 'ql_cinnabar', bevel=.012)
        for level in (2.618, 2.81):
            kit.slab((side*.625, 0, level), (.067, 1.255, .066), 'ql_wood')
            kit.slab((0, side*.625, level), (1.255, .067, .066), 'ql_wood')
        kit.tube([(side*.2, .6, .23), (side*.2, .505, 2.31)], .037, 'ql_wood_light', segs_lo=6)
    for index in range(8):
        kit.slab((0, .607-index*.012, .48+index*.237), (.43, .065, .051), 'ql_wood_light')
    kit.begin('top', pivot=(0, 0, 2.7))
    kit.lathe([(.36, 2.69), (.33, 2.95)], 'ql_tile')
    kit.slab((0, 0, 3), (.23, 1.24, .2), 'ql_wood')
    kit.tube([(-.66, -.16, 3.12), (-.41, .3, 3.12), (0, .42, 3.12), (.41, .3, 3.12), (.66, -.16, 3.12)], .078, 'ql_wood_dark')
    kit.tube([(-.66, -.16, 3.12), (0, -.52, 3.12), (.66, -.16, 3.12)], .019, 'ql_sack')
    kit.tube([(0, -.53, 3.15), (0, .47, 3.15)], .047, 'ql_iron')
    kit.tube([(0, .46, 3.15), (0, .72, 3.15)], [.135, .008], 'ql_jade', segs_lo=4)

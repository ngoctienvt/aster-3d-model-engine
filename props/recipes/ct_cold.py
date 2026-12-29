NAME = 'ct_cold'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
FOOTPRINT = (1, 1)
TILE_SPAN = 1.5
MARKERS = {'door': (0, 1.5, 0), 'work_1': (1.5, 0, 0), 'work_2': (-1.5, 0, 0)}


def build(kit):
    kit.begin('body')
    kit.slab((0, 0, .1), (1.31, 1, .2), 'ql_stone_dark')
    kit.slab((0, 0, .97), (1.19, .87, 1.59), 'ql_tile')
    for side in (-1, 1):
        kit.slab((side*.274, .45, 1), (.51, .09, 1.44), 'ql_plaster', bevel=.022)
        kit.slab((side*.109, .538, .86), (.055, .09, .36), 'ql_wood_dark')
        for edge in (-1, 1):
            kit.slab((side*.588, edge*.423, .98), (.106, .115, 1.63), 'ql_wood_dark')
        for height in (.35, 1.55):
            kit.slab((side*.49, .504, height), (.19, .035, .08), 'ql_iron')
    kit.slab((0, 0, 1.81), (1.38, 1.06, .14), 'ql_tile_trim')
    kit.slab((0, 0, 1.895), (1.23, .92, .06), 'ql_stone')
    kit.lathe([(.427, 1.92), (.41, 1.97)], 'ql_tile_trim', segs_lo=8)
    for side in (-1, 1):
        for level in (.31, 1.02, 1.64):
            kit.slab((side*.6, 0, level), (.052, .8, .065), 'ql_wood', bevel=.012)
        for offset in (-.29, .29):
            kit.slab((side*.6, offset, .965), (.046, .045, 1.32), 'ql_wood_dark')
        for direction in (-1, 1):
            for height in (.46, .94):
                kit.tube([(side*.622, 0, height), (side*.622, direction*.2, .7)],
                         .023, 'ql_jade', segs_lo=6)
        kit.slab((side*.278, -.442, 1), (.49, .046, 1.39), 'ql_wood', bevel=.018)
        for height in (.42, 1.02, 1.58):
            kit.slab((side*.278, -.475, height), (.5, .04, .066), 'ql_wood_dark')
        kit.slab((side*.277, .5, .48), (.41, .03, .046), 'ql_tile_trim')
    kit.lotus_inlay((0, 0, 1.974), .39, 'ql_stone', petals=6)
    kit.begin('glow', solid_mat={'color': (.35, .75, .78, 1), 'emission': (.15, .46, .59, 1), 'strength': .55})
    kit.lathe([(.19, 1.97), (.15, 2.09), (.018, 2.32)], 'ql_jade', segs_lo=6)
    for east, north in ((.54, 0), (.28, .38), (.28, -.38)):
        kit.tube([(-east, -north, 1.99), (east, north, 1.99)], .041, 'ql_jade', segs_lo=6)
    for side in (-1, 1):
        kit.tube([(0, .53, 1.14), (side*.19, .53, 1.35), (0, .53, 1.56)], .038, 'ql_jade', segs_lo=5)

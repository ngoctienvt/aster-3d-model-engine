NAME = 'ct_focus'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
FOOTPRINT = (1, 1)
TILE_SPAN = 1.5
MARKERS = {'door': (0, 1.5, 0), 'work_1': (1.5, 0, 0), 'work_2': (-1.5, 0, 0)}


from math import cos, sin, tau


def build(kit):
    kit.begin('body')
    kit.lathe([(.68, 0), (.7, .1), (.58, .18), (.55, .23)], 'ql_stone_dark')
    kit.lathe([(.49, .22), (.37, .31), (.41, .53), (.56, .64), (.54, .7), (.29, .72)], 'ql_stone')
    kit.lathe([(.40, .40), (.425, .46)], 'ql_gold')
    for index in range(6):
        angle = tau * index / 6
        kit.tube([(.34*cos(angle), .34*sin(angle), .55), (.57*cos(angle), .57*sin(angle), .9), (.6*cos(angle), .6*sin(angle), 1.07)], [.11, .105, .014], 'ql_tile', segs_lo=10)
    kit.lotus_inlay((0, 0, .785), .265, 'ql_jade', petals=6)
    for index in range(6):
        angle = tau * (index + .5) / 6
        kit.tube([(span*cos(angle), span*sin(angle), level) for span, level in
                  ((.34, .58), (.47, .73), (.51, .85))], [.08, .083, .008], 'ql_jade', segs_lo=6)
        kit.slab((.59*cos(angle), .59*sin(angle), .14), (.11, .11, .08), 'ql_stone', bevel=.016)
    kit.lathe([(.562, .64), (.57, .67), (.548, .7)], 'ql_tile_trim')
    kit.lathe([(.31, .71), (.28, .78)], 'ql_iron')
    kit.begin('glow', solid_mat={'color': (.17, .55, .49, 1), 'emission': (.12, .52, .45, 1), 'strength': .6})
    kit.lathe([(.025, .83), (.29, 1.19), (.23, 1.39), (.01, 1.68)], 'ql_jade', segs_lo=12)

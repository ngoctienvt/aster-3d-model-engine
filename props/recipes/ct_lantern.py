NAME = 'ct_lantern'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
FOOTPRINT = (1, 1)
TILE_SPAN = 1.5
MARKERS = {'door': (0, 1.5, 0), 'work_1': (1.5, 0, 0), 'work_2': (-1.5, 0, 0)}


from math import cos, sin, tau


def build(kit):
    kit.begin('body')
    kit.lathe([(.31, 0), (.3, .15), (.18, .24)], 'ql_stone', segs_lo=16)
    kit.lathe([(.115, .21), (.074, 1.19)], 'ql_wood_dark', segs_lo=16)
    kit.lathe([(.21, 1.12), (.33, 1.24), (.29, 1.3)], 'ql_wood', segs_lo=16)
    for index in range(6):
        angle = tau * index / 6
        kit.tube([(radius*cos(angle), radius*sin(angle), level) for radius, level in
                  ((.235, 1.29), (.333, 1.4), (.333, 1.74), (.235, 1.86))],
                 .021, 'ql_wood_dark', segs_lo=4, subdiv_hi=1)
    kit.lathe([(.12, 1.045), (.145, 1.09), (.13, 1.15)], 'ql_cinnabar', segs_lo=8)
    kit.lathe([(.443, 1.87), (.45, 1.9)], 'ql_tile_trim', segs_lo=20)
    kit.lathe([(.112, 2.135), (.086, 2.21), (.03, 2.245)], 'ql_wood', segs_lo=8)
    kit.lathe([(.43, 1.85), (.44, 1.91), (.16, 2.08), (.055, 2.2)], 'ql_tile', segs_lo=16)
    kit.begin('glow', solid_mat={'color': (.89, .55, .16, 1), 'emission': (.84, .34, .06, 1), 'strength': .52})
    kit.lathe([(.23, 1.29), (.33, 1.4), (.33, 1.74), (.23, 1.86)], 'ql_gold', segs_lo=16)

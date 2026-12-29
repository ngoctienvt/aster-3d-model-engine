NAME = 'ct_lantern'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
FOOTPRINT = (1, 1)
TILE_SPAN = 1.5
MARKERS = {'door': (0, 1.5, 0), 'work_1': (1.5, 0, 0), 'work_2': (-1.5, 0, 0)}


def build(kit):
    kit.begin('body')
    kit.lathe([(.31, 0), (.3, .15), (.18, .24)], 'ql_stone', segs_lo=16)
    kit.lathe([(.115, .21), (.074, 1.19)], 'ql_wood_dark', segs_lo=16)
    kit.lathe([(.21, 1.12), (.33, 1.24), (.29, 1.3)], 'ql_wood', segs_lo=16)
    kit.lathe([(.21, 1.26), (.31, 1.4), (.31, 1.74), (.21, 1.88)], 'ql_sack', segs_lo=16)
    kit.lathe([(.43, 1.85), (.44, 1.91), (.16, 2.08), (.055, 2.2)], 'ql_tile', segs_lo=16)
    kit.begin('glow', solid_mat={'color': (.89, .55, .16, 1), 'emission': (.84, .34, .06, 1), 'strength': .52})
    kit.lathe([(.23, 1.29), (.33, 1.4), (.33, 1.74), (.23, 1.86)], 'ql_gold', segs_lo=16)

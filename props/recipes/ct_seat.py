NAME = 'ct_seat'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
FOOTPRINT = (1, 1)
TILE_SPAN = 1.5
MARKERS = {'door': (0, 1.5, 0), 'work_1': (1.5, 0, 0), 'work_2': (-1.5, 0, 0)}


def build(kit):
    kit.begin('body')
    kit.lotus_inlay((0, 0, .263), .356, 'ql_sack', petals=5, width=.016)
    kit.lathe([(.085, .258), (.06, .282)], 'ql_wood_dark', segs_lo=8)
    kit.lathe([(.54, 0), (.68, .055), (.66, .12), (.58, .16)], 'ql_sack', segs_lo=16)
    kit.lathe([(.65, .075), (.67, .09), (.65, .115)], 'ql_wood_dark', segs_lo=16)
    kit.lathe([(.46, .15), (.49, .20), (.41, .255), (.26, .26)], 'ql_quilt', segs_lo=16)
    kit.lathe([(.52, .155), (.52, .166), (.55, .166), (.55, .155)], 'ql_wood', closed=True, segs_lo=16)

NAME = 'ct_gate_base'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
FOOTPRINT = (2, 2)
TILE_SPAN = 1.5
MARKERS = {'door': (.75, 2.25, 0), 'work_1': (2.25, .75, 0), 'work_2': (-2.25, .75, 0)}


def build(kit):
    kit.begin('body')
    # Stepped square dark-slate pedestal resting at Z=0 (2.90m x 2.90m).
    kit.slab((0.0, 0.0, 0.10), (2.90, 2.90, 0.20), 'ql_stone_dark', bevel=.018, wobble=.005)
    kit.slab((0.0, 0.0, 0.25), (2.48, 2.48, 0.12), 'ql_stone', bevel=.014, wobble=.004)

    kit.lathe([(.63, .305), (.57, .38)], 'ql_iron', segs_lo=8)
    kit.lathe([(.56, .37), (.56, .42), (.46, .42), (.46, .37)], 'ql_stone', segs_lo=8, closed=True)

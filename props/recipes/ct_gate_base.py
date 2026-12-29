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

    kit.lotus_inlay((0, 0, .384), .414, 'ql_stone', width=.021)
    for side in (-1, 1):
        for edge in (-1, 1):
            kit.slab((side*.99, edge*.99, .33), (.37, .37, .095), 'ql_stone_dark', bevel=.025)
            kit.lathe([(.158, .37), (.122, .428), (.082, .441)], 'ql_tile_trim',
                      center=(side*.99, edge*.99, 0), segs_lo=8)
        for axis in (0, 1):
            kit.slab((side*1.11*axis, side*1.11*(1-axis), .312),
                     (.042 if axis else 1.57, 1.57 if axis else .042, .024), 'ql_iron')
            kit.slab((side*.78*axis, side*.78*(1-axis), .32),
                     (.31 if axis else .18, .18 if axis else .31, .046), 'ql_tile_trim', bevel=.012)
    kit.lathe([(.63, .305), (.57, .38)], 'ql_iron', segs_lo=8)
    kit.lathe([(.56, .37), (.56, .42), (.46, .42), (.46, .37)], 'ql_stone', segs_lo=8, closed=True)

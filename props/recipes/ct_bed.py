"""Cultivation Together — Disciple Timber Bed (1x2 tiles = 1.5m x 3.0m).

Traditional wooden cultivation sleeping platform with low carved headboard/footboard,
warm paper-cream sleeping mat & bolster pillow, folded jade-linen quilt, and bedside stool.
"""
MARKERS = {'door': (0, 2.25, 0), 'work_1': (1.5, .75, 0), 'work_2': (-1.5, .75, 0)}

NAME = 'ct_bed'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = .035
AO_DISTANCE = .45
AO_STRENGTH = .40
FOOTPRINT = (1, 2)
TILE_SPAN = 1.5


def build(k):
    k.begin('body')
    # 4 sturdy dark timber bed legs resting cleanly at Z=0 (bed length along Y: 2.26m, width along X: 1.18m).
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.slab((sx * 0.52, sy * 1.02, 0.24), (0.09, 0.09, 0.48), 'ql_wood_dark', bevel=.006)

    # Main timber bed frame + recessed slat deck.
    k.slab((0.0, 0.0, 0.38), (1.16, 2.16, 0.14), 'ql_wood', bevel=.008)
    # Carved headboard (+Y) & lower footboard (-Y).
    k.slab((0.0, 1.04, 0.72), (1.18, 0.09, 0.68), 'ql_wood_dark', bevel=.008)
    k.slab((0.0, 1.04, 0.78), (0.96, 0.11, 0.36), 'ql_wood', bevel=.006)
    k.slab((0.0, -1.04, 0.54), (1.18, 0.08, 0.36), 'ql_wood_dark', bevel=.008)

    # Warm cream mattress pad / woven mat.
    k.slab((0.0, 0.0, 0.50), (1.04, 1.98, 0.12), 'ql_plaster', bevel=.025, wobble=.004)

    # Turned-back top hem of quilt in warm cream.
    k.slab((0.0, 0.42, 0.60), (1.06, 0.16, 0.10), 'ql_sack', bevel=.024, wobble=.004)

    # Cylindrical bolster pillow near headboard.
    k.tube([(-0.34, 0.74, 0.64), (0.34, 0.74, 0.64)], [0.095, 0.095], 'ql_plaster', segs_hi=18, segs_lo=8)

    # Small wooden bedside stool / tea stand at -Y front-right.
    k.slab((0.36, -1.30, 0.34), (0.32, 0.28, 0.05), 'ql_wood_light', bevel=.005)
    for lx in (-0.11, 0.11):
        for ly in (-0.09, 0.09):
            k.slab((0.36 + lx, -1.30 + ly, 0.17), (0.04, 0.04, 0.34), 'ql_wood_dark', bevel=.003)
    # Small celadon tea cup on stool.
    k.lathe([(0.0, 0.365), (0.032, 0.365), (0.042, 0.44), (0.0, 0.43)],
            'ql_jade', segs_hi=14, segs_lo=8, center=(0.36, -1.30, 0.0), closed=True)

    for side in (-1, 1):
        k.slab((side*.49, -.27, .639), (.044, 1.28, .024), 'ql_jade', bevel=.006)
        k.slab((side*.547, 1.04, .972), (.102, .144, .31), 'ql_wood', bevel=.016)
        k.lathe([(.079, 1.118), (.062, 1.176), (.02, 1.208)], 'ql_wood_light',
                center=(side*.547, 1.04, 0), segs_lo=8)
    for level in (-.825, .283):
        k.slab((0, level, .643), (.979, .068, .019), 'ql_jade')
    k.lotus_inlay((0, -.27, .649), .337, 'ql_tile_trim', petals=6, width=.015)
    k.slab((0, 1.04, 1.06), (1.14, .14, .075), 'ql_wood_light', bevel=.018)
    k.begin('quilt', mat_name='ct-peak-mask', solid_mat={'color': (.91, .85, .67, 1), 'roughness': .95})
    k.slab((0, -.27, .58), (1.08, 1.36, .12), 'ql_plaster', bevel=.032)

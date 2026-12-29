"""Cultivation Together — Sect Kitchen / Stove Pavilion (2x1 tiles = 3.0m x 1.5m).

Matches Art Style Bible assets.png top-center: open-front cooking pavilion with stone plinth,
whitewashed chimney on +X, dual brick/plaster hearth (bamboo steamer + dark iron wok + firewood),
wooden prep table with bowls, clay water jar, and curved ink-teal tiled roof (separate 'roof' part).
"""
import math
from mathutils import Matrix

NAME = 'ct_stove'
TEXTURE = 1792
INK_MODE = True
SMOOTH_NORMALS = False
CAGE = .040
AO_DISTANCE = .55
AO_STRENGTH = .42
FOOTPRINT = (2, 1)
TILE_SPAN = 1.5


def pavilion(k):
    k.slab((0., 0., .036), (2.94, 1.46, .072), 'ql_stone_dark', bevel=.008)
    for row in range(3):
        for col in range(6):
            k.slab(((col - 2.5) * .49, (row - 1) * .486, .083),
                   (.477, .473, .054), 'ql_stone', bevel=.008)
    for side in (-1, 1):
        px = side * 1.30
        for depth in (-1, 1):
            py = depth * .59
            k.slab((px, py, .225), (.225, .225, .25), 'ql_stone', bevel=.014)
            k.slab((px, py, .96), (.146, .146, 1.26), 'ql_wood_dark', bevel=.008)
            k.slab((px, py - depth * .14, 1.402), (.10, .096, .36), 'ql_wood',
                   turn=Matrix.Rotation(depth * .81, 4, 'X'))
            k.slab((px - side * .14, py, 1.395), (.097, .10, .36), 'ql_wood_dark',
                   turn=Matrix.Rotation(-side * .81, 4, 'Y'))
        k.slab((px, 0., 1.596), (.14, 1.46, .115), 'ql_wood_dark')
    k.slab((0., .59, 1.54), (2.94, .115, .112), 'ql_wood_dark')
    k.slab((-.92, -.59, 1.507), (.94, .085, .08), 'ql_wood_x')
    k.slab((.29, .59, .813), (1.91, .092, 1.414), 'ql_plaster')
    k.slab((1.30, .14, .83), (.096, .87, 1.45), 'ql_plaster')


def hearth(k):
    for index, center in enumerate((-.235, .545)):
        top = .72 + index * .055
        k.slab((center, .20, .11 + (top - .11) / 2), (.78, .71, top - .11), 'ql_plaster')
        k.slab((center, .153, top), (.795, .80, .092), 'ql_stone' if not index else 'ql_plaster', bevel=.012)
        k.slab((center, -.21, .143), (.75, .17, .064), 'ql_stone')
        for side in (-1, 1):
            k.slab((center + side * .30, -.20, .41), (.18, .16, .52), 'ql_plaster')
        k.slab((center, -.184, .318), (.44, .08, .306), 'ql_iron')
        k.slab((center, -.21, (top + .526) / 2), (.46, .14, top - .526), 'ql_plaster')
        facing = Matrix.Translation((center, 0., 0.)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z')
        recess = k.dome_end(.21, .228, (.22, .18), .374, 'ql_iron')
        surround = k.arch(.21, .30, (.276, .234), .062, .374, 'ql_stone', segs=8)
        recess.data.transform(facing)
        surround.data.transform(facing)
        for side in (-1, 1):
            k.slab((center + side * .245, -.262, .27), (.062, .084, .21), 'ql_stone')
    for offset, height in ((-.126, .232), (0., .232), (.126, .232), (-.063, .34), (.063, .34), (0., .445)):
        k.tube([(.545 + offset, -.32 + offset * .13, height), (.545 + offset, -.217, height)],
               .06, 'ql_wood_light', segs_hi=12, segs_lo=6)
    for offset, height in ((-.112, .338), (0., .474), (.108, .375)):
        k.tube([(-.235 + offset, -.265, .18), (-.22 + offset, -.26, height)],
               [.078, .015], 'ql_cinnabar', segs_hi=10, segs_lo=5)
        k.tube([(-.235 + offset, -.313, .185), (-.25 + offset, -.304, height - .082)],
               [.053, .012], 'ql_gold', segs_hi=8, segs_lo=4)


def cookware(k):
    basket = (-.235, .065, 0.)
    k.lathe([(.278, .756), (.285, 1.038), (.25, 1.084), (.06, 1.115)],
            'ql_wood_light', segs_hi=24, segs_lo=12, center=basket)
    for height in (.789, .914, 1.028):
        k.lathe([(.296, height - .013), (.296, height + .013)], 'ql_wood_dark',
                segs_hi=24, segs_lo=12, center=basket)
    k.tube([(-.314, .065, 1.101), (-.296, .065, 1.17), (-.174, .065, 1.17), (-.156, .065, 1.101)],
           .024, 'ql_wood_dark', segs_hi=10, segs_lo=5)
    k.lathe([(.123, .81), (.23, .876), (.316, 1.017), (.285, 1.019), (.208, .908), (.114, .852)],
            'ql_iron', segs_hi=32, segs_lo=14, center=(.545, .054, 0.))
    for side in (-1, 1):
        k.tube([(.545 + side * .28, -.014, .981), (.545 + side * .363, .054, 1.061),
                (.545 + side * .28, .122, .981)], .019, 'ql_iron', segs_hi=8, segs_lo=4)
    chimney = (.964, .343, 0.)
    for profile, material in (([(.266, .69), (.223, 1.91), (.178, 2.635)], 'ql_plaster'),
                              ([(.23, 2.596), (.23, 2.704), (.135, 2.704), (.135, 2.649)], 'ql_wood_dark')):
        k.lathe(profile, material, segs_hi=4, segs_lo=4, center=chimney,
                turn=Matrix.Rotation(math.pi / 4, 4, 'Z'))


def build(k):
    k.begin('body')
    pavilion(k)
    hearth(k)
    cookware(k)

    # Wooden prep table on front-left (-X, -Y) with bowls & greens.
    tx, ty = -.972, -.328
    k.slab((tx, ty, 0.60), (0.694, 0.42, 0.06), 'ql_wood_light', bevel=.006)
    k.slab((tx, ty, 0.28), (0.68, 0.36, 0.04), 'ql_wood', bevel=.004)
    for lx in (-.286, .286):
        for ly in (-0.17, 0.17):
            k.slab((tx + lx, ty + ly, 0.34), (0.055, 0.055, 0.50), 'ql_wood_dark', bevel=.004)
    # Ceramic bowl + jade greens platter on prep table.
    k.lathe([(0.0, 0.63), (0.07, 0.63), (0.11, 0.72), (0.095, 0.72), (0.06, 0.65), (0.0, 0.65)],
            'ql_plaster', segs_hi=16, segs_lo=8, center=(tx + 0.16, ty, 0.0), cap_bot=False, cap_top=False)
    k.lathe([(0.0, 0.63), (0.12, 0.63), (0.14, 0.71), (0.0, 0.73)],
            'ql_bamboo', segs_hi=16, segs_lo=8, center=(tx - 0.16, ty, 0.0), closed=True)

    for offset in (-.073, 0., .073):
        k.tube([(tx - .16 + offset, ty - .086, .713), (tx - .16 + offset, ty, .757),
                (tx - .14 + offset, ty + .104, .797)], [.022, .048, .012],
               'ql_bamboo', segs_hi=10, segs_lo=5)

    # Large terracotta water/oil jar at front-right corner.
    k.lathe([(0.0, 0.10), (0.15, 0.10), (0.21, 0.32), (0.19, 0.50), (0.12, 0.58), (0.14, 0.63), (0.0, 0.62)],
            'ql_wood_dark', segs_hi=20, segs_lo=8, center=(1.085, -0.221, 0.0), closed=True)

    k.tube([(-1.006, -.59, 1.51), (-1.006, -.59, 1.371)], .015, 'ql_sack', segs_lo=4)
    tray = (-1.006, -.59, 1.21)
    tilt = Matrix.Rotation(1.29, 4, 'X')
    k.lathe([(.151, -.026), (.184, .014)], 'ql_wood_light',
            segs_hi=16, segs_lo=8, center=tray, turn=tilt)
    k.lathe([(.159, .008), (.197, .008), (.197, .046), (.159, .046)],
            'ql_wood_x', segs_hi=16, segs_lo=8, center=tray, turn=tilt, closed=True)
    k.tube([(-.607, -.59, 1.51), (-.607, -.59, 1.337)], .018, 'ql_sack', segs_lo=4)
    for offset in (-.098, 0., .098):
        k.tube([(-.607, -.59, 1.39), (-.607 + offset, -.625, 1.246),
                (-.625 + offset * 1.25, -.63, 1.036 + abs(offset))],
               [.021, .046, .009], 'ql_cinnabar', segs_hi=10, segs_lo=5)

    # Separate curved ink-teal tiled roof for cutaway/fading.
    k.begin('roof')
    k.slab((0., -.59, 1.582), (2.94, .115, .105), 'ql_wood_dark')
    k.roof((0.0, 0.0, 1.60), (3.32, 1.84, 0.68), 'ql_tile',
           sag=0.16, eave_lift=0.13, thick=0.075, tile_cols=22,
           ridge_mat='ql_tile_trim', nu_lo=10, nv_lo=6)
    for side in (-1, 1):
        fx = 1.65 * side
        k.tube([(fx - side * 0.06, 0.0, 2.29), (fx + side * 0.06, 0.0, 2.42)],
               [0.055, 0.032], 'ql_tile_trim', segs_hi=10, segs_lo=5)
        k.rod((fx + side * 0.07, 0.0, 2.44), (side * 0.3, 0.0, 1.0), 0.030, 0.036, 'ql_gold', bevel=.004)
    for side in (-1, 1):
        k.slab((side * 1.30, 0., 1.871), (.115, .112, .48), 'ql_wood_dark')
        for depth in (-1, 1):
            k.slab((side * 1.30, depth * .29, 1.816), (.105, .095, .71), 'ql_wood',
                   turn=Matrix.Rotation(depth * .96, 4, 'X'))

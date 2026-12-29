import math

NAME = 'ct_banner'
TEXTURE = 768
INK_MODE = True
SMOOTH_NORMALS = False
FOOTPRINT = (1, 1)


def emblem(kit, index, center, scale, upright=False):
    def point(horizontal, vertical):
        offset = (horizontal, 0, vertical) if upright else (horizontal, vertical, 0)
        return tuple(origin + value * scale for origin, value in zip(center, offset))

    def stroke(start, end, width):
        kit.tube([point(*start), point(*end)], width * scale, 'ql_gold', segs_lo=5, segs_hi=5)

    if index == 0:
        for side in (-1, 1):
            kit.tube([point(.09 * side, -.7), point(.38 * side, .12), point(.73 * side, .76)],
                     [.06 * scale, .26 * scale, .025 * scale], 'ql_gold', segs_lo=5, segs_hi=5)
    elif index == 1:
        stroke((0, -.17), (0, .86), .155)
        for side in (-1, 1):
            stroke((0, -.08), (.56 * side, -.72), .13)
    else:
        for side in (-1, 1):
            for tip in (-1, 1):
                stroke((0, .84 * tip), (.68 * side, 0), .10)
        stroke((0, -.09), (0, .09), .16)


def build(kit):
    kit.begin('pole')
    kit.lathe([(.22, 0), (.22, .12), (.155, .22), (.12, .3)], 'ql_stone_dark', center=(-.52, 0, 0), segs_lo=16)
    kit.lathe([(.065, .22), (.044, 2.48)], 'ql_wood_dark', center=(-.52, 0, 0), segs_lo=16)
    kit.lathe([(.055, 2.40), (.103, 2.49), (0, 2.69)], 'ql_gold', center=(-.52, 0, 0), segs_lo=16)
    kit.tube([(-.58, 0, 2.33), (.58, 0, 2.33)], .044, 'ql_wood_x', segs_lo=16)
    kit.begin('cloth', mat_name='peak-mask', solid_mat={'color': (.86, .78, .59, 1)})
    kit.cloth(lambda across, down: ((across - .5) * 1.14, .06 + down * .04 + .009 * math.sin(across * 6.28),
                                    2.33 - down * 1.32 + down ** 5 * .22 * abs(2 * across - 1)),
              'ql_plaster', nu_lo=6, nv_lo=4, nu_hi=6, nv_hi=4)
    for index, label in enumerate(('thanh_truc', 'thien_kiem', 'huyen_co')):
        kit.begin(label, solid_mat={'color': (.115, .078, .042, 1)})
        emblem(kit, index, ((index - 1) * .365, .107, 1.72), .225, True)

        emblem(kit, index, ((index - 1) * .365, .047, 1.72), .225, True)

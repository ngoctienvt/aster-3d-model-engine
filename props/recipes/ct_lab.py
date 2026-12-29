"""Cultivation Together — Sect Apothecary / Herb Lab (2x2 tiles = 3.0m x 3.0m).

Matches Art Style Bible assets.png bottom-left: whitewashed timber-framed herb house with
sliding lattice doors, recessed medicine shelf interior, outdoor bamboo herb drying rack
(two trays of dried red/gold herbs) on left, hanging herb bundles on right, and curved
ink-teal tiled roof (separate 'roof' part for cutaway).
"""
import math
from mathutils import Matrix

NAME = 'ct_lab'
TEXTURE = 2048
INK_MODE = True
SMOOTH_NORMALS = False
CAGE = .045
AO_DISTANCE = .55
AO_STRENGTH = .42
FOOTPRINT = (2, 2)
TILE_SPAN = 1.5


MARKERS = {'door': (0, 1.47, 0), 'work_1': (-.75, 2.25, 0), 'work_2': (.75, 2.25, 0)}


def build(k):
    k.begin('body')
    k.stone_plinth(FOOTPRINT, TILE_SPAN, .10, ((-1.32, 1.23), (1.29, -.98), (.81, 1.31)))
    k.slab((0.0, 0.92, 0.92), (2.04, 0.12, 1.66), 'ql_plaster', bevel=.006)
    k.slab((-0.98, 0.08, 0.92), (0.12, 1.74, 1.66), 'ql_plaster', bevel=.006)
    k.slab((0.98, 0.08, 0.92), (0.12, 1.74, 1.66), 'ql_plaster', bevel=.006)
    for sx in (-1, 1):
        k.slab((sx * 0.70, -0.76, 0.92), (0.62, 0.10, 1.66), 'ql_wood', bevel=.006)
        k.slab((sx * 0.70, -0.81, 1.00), (0.44, 0.03, 1.12), 'ql_plaster', bevel=.004)

    for sx in (-1, 1):
        for sy in (-1, 1):
            k.tube([(sx * 1.00, 0.08 + sy * 0.86, 0.10), (sx * 1.00, 0.08 + sy * 0.86, 1.74)],
                   [0.075, 0.070], 'ql_wood_dark', segs_hi=12, segs_lo=12)
    k.slab((0.0, -0.76, 1.66), (2.10, 0.14, 0.12), 'ql_wood_dark', bevel=.005)

    k.slab((0.0, 0.66, 0.78), (1.36, 0.34, 1.18), 'ql_wood', bevel=.008)
    for side in (-1, 1):
        for offset in (-.11, .11):
            k.slab((side * .70 + offset, -.84, 1.), (.028, .04, 1.16), 'ql_wood_dark')
        for height in (.47, .71, .95, 1.19, 1.43):
            k.slab((side * .70, -.84, height), (.46, .044, .03), 'ql_wood_x')
        for height in (.25, 1.56, 1.72):
            k.slab((side, .08, height), (.15, 1.88, .085), 'ql_wood_dark')
    for jx in (-0.36, 0.0, 0.36):
        k.lathe([(0.0, 1.36), (.115, 1.36), (.13, 1.52), (.075, 1.59), (0., 1.59)],
                'ql_plaster', segs_hi=14, segs_lo=14, center=(jx, 0.56, 0.0), closed=True)

    rack_start = len(k.parts['body']['objects'])
    rx, ry = -.95, -1.18
    for dx in (-0.28, 0.28):
        for dy in (-0.26, 0.26):
            k.tube([(rx + dx, ry + dy, 0.10), (rx + dx, ry + dy, 1.19)], 0.024, 'ql_wood_light', segs_hi=8, segs_lo=8)
    for tz, mat in ((1.03, 'ql_cinnabar'), (0.44, 'ql_wheat')):
        k.lathe([(0.0, tz), (0.24, tz), (0.26, tz + 0.05), (0.0, tz + 0.06)],
                'ql_wood_light', segs_hi=18, segs_lo=18, center=(rx, ry, 0.0), closed=True)
        k.lathe([(0.0, tz + 0.05), (0.21, tz + 0.05), (0.18, tz + 0.09), (0.0, tz + 0.10)],
                mat, segs_hi=16, segs_lo=16, center=(rx, ry, 0.0), closed=True)

    for piece in k.parts['body']['objects'][rack_start:]:
        duplicate = piece.copy()
        duplicate.data = piece.data.copy()
        duplicate.data.transform(Matrix.Translation((.29, 2.4, 0)))
        piece.users_collection[0].objects.link(duplicate)
        k.parts['body']['objects'].append(duplicate)
    for height in (.44, 1.03):
        for offset in (-.24, .24):
            k.slab((-.66, 1.22 + offset, height), (.62, .052, .045), 'ql_wood_x')
    for height in (.26, 1.54):
        k.slab((0, .99, height), (2.10, .09, .09), 'ql_wood_dark')
    hx, hy = 1.24, -0.38
    for dy in (-0.42, 0.42):
        k.tube([(hx, hy + dy, 0.10), (hx, hy + dy, 1.24)], 0.028, 'ql_wood', segs_hi=10, segs_lo=10)
    k.tube([(hx, hy - 0.48, 1.18), (hx, hy + 0.48, 1.18)], 0.026, 'ql_wood', segs_hi=10, segs_lo=10)
    for dy, mat in ((-0.20, 'ql_bamboo'), (0.0, 'ql_pine'), (0.20, 'ql_jade')):
        k.lathe([(0.0, 0.72), (0.09, 0.84), (0.04, 1.08), (0.0, 1.16)],
                mat, segs_hi=12, segs_lo=12, center=(hx, hy + dy, 0.0), closed=True)
    k.lathe([(0.0, 0.10), (0.16, 0.10), (0.21, 0.34), (0.0, 0.36)],
            'ql_sack', segs_hi=16, segs_lo=16, center=(hx, hy - 0.62, 0.0), closed=True)
    k.lathe([(0.0, 0.34), (0.18, 0.34), (0.14, 0.46), (0.0, 0.48)],
            'ql_bamboo', segs_hi=14, segs_lo=14, center=(hx, hy - 0.62, 0.0), closed=True)

    for offset in (-.3, 0, .3):
        for side in (-1, 1):
            k.tube([(hx, hy + offset, 1.18), (hx, hy + offset + .05 * side, .88),
                    (hx + .09, hy + offset + .1 * side, .62)], [.015, .072, .009], 'ql_bamboo', segs_lo=6)
    for height in (.44, 1.03):
        for offset in (-.24, .24):
            k.slab((rx, ry + offset, height), (.62, .052, .045), 'ql_wood_x')
    for height, pigment in ((1.13, 'ql_cinnabar'), (.54, 'ql_wheat')):
        for index in range(7):
            angle = math.tau*index/7
            k.lathe([(.044,height-.018),(.055,height+.021),(.027,height+.059)], pigment,
                    center=(rx+.144*math.cos(angle),ry+.144*math.sin(angle),0),segs_hi=6,segs_lo=6)
    for offset in (-.29,0,.29):
        for height in (.45,.77,1.09):
            k.slab((offset,.454,height),(.265,.09,.28),'ql_wood_x')
            k.slab((offset,.39,height),(.089,.05,.045),'ql_iron')
    k.begin('roof')
    k.roof((0.0, 0.26, 1.76), (2.78, 2.02, 0.84), 'ql_tile',
           sag=0.16, eave_lift=0.15, thick=0.08, tile_cols=18,
           nu_lo=10, nv_lo=8)
    for side in (-1, 1):
        for strip in range(-7, 8):
            height = .78 * (1 - abs(strip) / 8) ** 1.48
            k.slab((side * .99, .26 + strip * .124, 1.70 + height / 2),
                   (.095, .125, height), 'ql_plaster')
        k.slab((side * 1.04, .26, 1.71), (.115, 1.95, .095), 'ql_wood_dark')

    for part in k.parts.values():
        for obj in part['objects']:
            obj.data.transform(Matrix.Rotation(math.pi, 4, 'Z'))

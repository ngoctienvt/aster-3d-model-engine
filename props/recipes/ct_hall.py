import math
from mathutils import Matrix

NAME = 'ct_hall'
TEXTURE = 2048
INK_MODE = True
SMOOTH_NORMALS = False
CAGE = .025
AO_DISTANCE = .36
AO_STRENGTH = .38
FOOTPRINT = (3, 2)
TILE_SPAN = 1.5
MARKERS = {'door': (0, 1.5, 0), 'work_1': (0, .75, 0), 'work_2': (0, -.34, 0)}


def build(kit):
    box = kit.slab
    kit.begin('body')
    for side in (-1, 1):
        box((side*1.93, 0, 1.11), (.15, 2.58, 2.22), 'ql_plaster')
        box((side*1.93, 0, .19), (.24, 2.59, .38), 'ql_stone')
        for depth in (-1.24, 0, 1.24):
            box((side*1.93, depth, 1.2), (.25, .24, 2.4), 'ql_wood_dark')
            box((side*1.93, depth, .15), (.34, .34, .3), 'ql_stone_dark')
        for height in (.59, 1.89, 2.29):
            box((side*1.93, 0, height), (.21, 2.78, .11), 'ql_wood_x')
        for depth in (-1.24, 1.24):
            box((side*.77, depth, 1.17), (.18, .19, 2.34), 'ql_cinnabar')
            box((side*.77, depth, .14), (.28, .28, .28), 'ql_stone')
        box((side*1.35, 1.22, .49), (1.06, .13, .98), 'ql_wood')
        for column in range(5):
            box((side*(.92+column*.21), 1.22, 1.47), (.056, .08, 1.03), 'ql_wood')
        for depth in (-.46, .42):
            box((side*1.16, depth, .21), (1.03, .37, .42), 'ql_wood_light')
        box((0, side*1.24, 2.16), (4.33, .23, .24), 'ql_wood_dark')
    box((0, -1.24, 1.07), (3.79, .13, 2.14), 'ql_plaster')
    box((0, -1.32, .19), (3.8, .13, .38), 'ql_stone')
    for offset in (-1.34, 0, 1.34):
        box((offset, -1.32, 1.34), (.88, .08, .86), 'ql_wood_dark')
        for bar in range(-2, 3):
            box((offset+bar*.15, -1.37, 1.34), (.095, .04, .68), 'ql_sack')
        box((offset, -1.4, 1.34), (.88, .04, .06), 'ql_wood')
    box((0, -.91, .43), (1.18, .48, .86), 'ql_wood')
    box((0, -.91, .9), (1.33, .56, .09), 'ql_wood_light')
    box((0, 1.39, 2.05), (1.31, .12, .41), 'ql_tile_trim')
    for offset in (-.33, 0, .33):
        box((offset, 1.46, 2.05), (.155, .04, .155), 'ql_gold', turn=Matrix.Rotation(.785, 4, 'Y'))
    kit.begin('roof')
    kit.roof((0, 0, 2.36), (4.89, 3.42, .84), 'ql_tile', ridge_mat='ql_tile_trim')
    box((0, 0, 3.04), (3.47, 1.39, .67), 'ql_wood_dark')
    for side in (-1, 1):
        for column in range(-6, 7):
            box((column*.25, side*.702, 3.18), (.125, .04, .3), 'ql_sack')
    kit.roof((0, 0, 3.4), (4.07, 2.17, .88), 'ql_tile', ridge_mat='ql_tile_trim')

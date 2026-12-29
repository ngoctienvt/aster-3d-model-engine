from math import sin

NAME = 'ct_border'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = 0.008
AO_DISTANCE = .32
AO_STRENGTH = .39
FOOTPRINT = (6, 4)
MAX_EAVE_OVERHANG = 0


def build(kit):
    kit.begin('border')
    for index in range(7):
        along = (index-3)*.86
        height = .43+.24*(1+sin(index*2.4))
        kit.stone((along,.54,height*.5),(1.57,1.02,height),'ql_stone_dark',cuts=0,wobble=0)
        kit.pine_pad((along,1.37,height),1.04,.81,.54,'ql_pine' if index%3 else 'ql_bamboo',index,8,.002)
        kit.pine_pad((along,2.16,.31+.11*sin(index*1.7)),1.23,.72,.18,'ql_stone',index,7,.002)

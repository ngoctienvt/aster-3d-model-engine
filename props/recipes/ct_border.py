from math import sin, cos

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
    for index in range(13):
        along = (index-6)*.548
        height = .47+.33*(1+sin(index*1.31))+.19*cos(index*2.4)
        kit.crag((along,.83+.28*cos(index*2),0),(1.52,.96+.62*height,height),
                 'ql_river_crag' if index%3 else 'ql_stone_dark',sides=7,tiers=4,
                 lean=(.26*sin(index),.11),tilt_top=.57,seed=index+7,wobble=.002)
        kit.crag((along,1.62,0),(1.47,1.27,height+.27),'ql_stone_dark',sides=6,tiers=3,seed=index,wobble=.002)
    for index, (along,height,span) in enumerate([(-3.1,1.74,.76),(-2.17,2.46,1.12),(-.73,1.28,.68),(.66,2.13,1.23),(1.65,1.41,.74),(2.85,2.35,1.01)]):
        root = (along,1.55,.13)
        elbow = (along-.28,1.42,height*.64)
        kit.tube([root,elbow,(along+.14,1.59,height)],[.158,.102,.04],'ql_wood_dark',6,6)
        for tier in range(4):
            side = (-1)**tier
            east = along+side*span*(.62-.153*tier)
            back = 1.53+.29*sin(tier*2+index)
            level = height*(.65+.12*tier)
            kit.tube([elbow,(east,back,level)],[.074,.029],'ql_wood_dark',4,4)
            for tuft in range(3):
                angle = tuft*2.4+index+tier
                kit.pine_pad((east+.36*span*cos(angle),back+.31*sin(angle),level+.084*tuft),
                             span*(.49+.12*cos(angle)),.41+.1*sin(angle),.145+.044*(tuft%2),
                             'ql_bamboo' if tuft==2 and tier%2 else 'ql_pine',index+tuft,7,.003)
    for index in range(5):
        along = -3.05+index*1.47
        level = .29+.18*sin(index*1.7)
        kit.tube([(along-1,.56,level),(along-.42,.32,level+.08),(along+.25,.27,level+.12),
                  (along+1.16,.54,level+.27)],[.009,.056,.039,.006],'ql_mist',5,5,subdiv_hi=1)

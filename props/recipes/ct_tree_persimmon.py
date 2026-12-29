from math import cos, sin

TEXTURE = 1024
INK_MODE = True
FOOTPRINT = (1, 1)
CAGE = .021


def build(kit):
    for index, alias in enumerate('ab'):
        kit.begin(alias)
        height = 1.55 + index*.32
        kit.tube([(0,0,0),(0,0,.22),(-.11,.04,.79),(.04,0,height)],[.15,.105,.086,.046],'ql_wood_dark',10,7,subdiv_hi=1)
        for branch in range(6):
            yaw = branch*2.4+index
            level = height-.51+branch*.123
            radius = .36 if branch < 5 else .06
            east, north = radius*cos(yaw), radius*sin(yaw)
            kit.tube([(-.06,.02,level-.39),(east*.78,north*.78,level-.18),(east,north,level+.09)],[.06,.038,.02],'ql_wood_dark',6,5,subdiv_hi=1)
            kit.pine_pad((east,north,level),.35,.315,.285,'ql_bamboo' if branch%3 else 'ql_pine',branch+index*7,8,.003)
            if branch in (1, 4):
                kit.pine_pad((east*.61,north*.61,level+.185),.32,.25,.18,'ql_bamboo',branch+31,7,.002)
            for fruit in range(3):
                direction = yaw + (fruit-1)*1.14
                center = (east+.265*cos(direction),north+.253*sin(direction),level+.085+.10*fruit)
                kit.pine_pad(center,.096,.096,.16,'ql_cinnabar' if fruit!=2 else 'ql_wheat',fruit+4,4,.001)

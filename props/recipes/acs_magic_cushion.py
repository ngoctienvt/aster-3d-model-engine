from recipes.acs_ritual import *

NAME = 'acs_magic_cushion'
INK_MODE = True
TEXTURE = 1536
FOOTPRINT = (1, 1)


def build(kit):
    kit.begin('magic_cushion')
    roundel(kit,(0,0,0),.57,.12,TEAL)
    for index in range(12):
        angle = tau*index/12
        ray(kit,[(sin(angle)*radius,cos(angle)*radius,level) for radius,level in [(.3,.104),(.5,.16),(.69,.36)]],[.091,.143,.012],JADE,6)
    roundel(kit,(0,0,.16),.48,.18,'ql_quilt')
    kit.collar((0,0,.316),.434,.014,GOLD)
    kit.collar((0,0,.34),.302,.009,TEAL)
    kit.begin('bagua_cushion')
    roundel(kit,(0,0,0),.69,.17,'ql_sack',24)
    roundel(kit,(0,0,.16),.62,.055,INK,8)
    compass(kit,.558,.219,WHITE)
    loop(kit,.339,.22,.012,GOLD)
    for side,mat in [(-1,JADE),(1,WHITE)]:
        roundel(kit,(0,side*.155,.215),.154,.024,mat)
        roundel(kit,(0,side*.155,.239),.037,.012,INK)

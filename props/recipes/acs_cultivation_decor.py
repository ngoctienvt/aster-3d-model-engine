from recipes.acs_ritual import *

NAME = 'acs_cultivation_decor'
INK_MODE = True
TEXTURE = 2560
UV_ANGLE = 38
FOOTPRINT = (2, 2)


def build(kit):
    kit.begin('censer')
    vessel(kit,.64,True)
    for offset in (-.21,0,.21):
        ray(kit,[(offset,0,.82),(offset*1.83,0,1.56)],.015,RED)
    kit.begin('tripod')
    vessel(kit,1.13,False)
    kit.begin('dragon_bell')
    for side in (-1,1):
        roundel(kit,(side*1.01,0,0),.32,.26,STONE,8)
        kit.slab((side*1.01,0,1.24),(.18,.23,2.13),WOOD)
    kit.slab((0,0,2.31),(2.74,.29,.22),RED)
    kit.lathe([(.748,.43),(.714,.54),(.584,.8),(.505,1.67),(.36,1.865),(.125,1.92)],INK,24,24)
    for level,radius in [(.53,.72),(.76,.61),(1.68,.5)]:loop(kit,radius,level,.028,GOLD)
    loop(kit,.184,0,.052,JADE,14,(0,0,2.066),Matrix.Rotation(1.57,4,'X'))
    coil = [(.595-step*.0039, step*tau/20, .79+step*.0415) for step in range(21)]
    ray(kit,[(radius*cos(angle),radius*sin(angle),height) for radius,angle,height in coil],.038,JADE,8)
    ray(kit,[(.56,0,1.62),(.54,.22,1.78),(.52,.42,1.8)],[.076,.11,.067],JADE)
    for side in (-1, 1):
        kit.slab((side*.89,0,2.08),(.105,.16,.59),WOOD,turn=Matrix.Rotation(side*.68,4,'Y'))
        kit.collar((side*1.01,0,.33),.155,.025,GOLD,8)
    kit.begin('guzheng')
    for side in (-1,1):
        kit.slab((side*.87,0,.352),(.122,.611,.704),WOOD)
        kit.slab((side*.87,0,.057),(.26,.75,.114),TEAL)
    kit.slab((0,0,.748),(2.56,.812,.153),'ql_wood_x',bevel=.028)
    for side in (-1,1):kit.slab((side*1.146,0,.852),(.212,.82,.084),RED)
    for index in range(9):
        depth=(index-4)*.076
        kit.slab((0,depth,.897),(2.22,.013,.014),WHITE)
        kit.slab(((index-4)*.144,depth,.859),(.043,.053,.083),INK)
    kit.begin('sword_pillar')
    roundel(kit,(0,0,0),1.22,.23,DARK,8)
    roundel(kit,(0,0,.22),.84,.29,STONE,8)
    for index in range(7):
        angle=index*tau/6
        radius=.86 if index else 0
        level=1.69 if index else 2.86
        center=(radius*cos(angle),radius*sin(angle),0)
        kit.lathe([(.051,.224),(.194,level-.25),(.142,level)],JADE if index else TEAL,4,4,center=center,turn=spin(angle))
        kit.slab((*center[:2],level),(.633,.095,.091),GOLD,turn=spin(angle))
        ray(kit,[(*center[:2],level),(*center[:2],level+.44)],.064,WOOD)
        roundel(kit,(*center[:2],level+.39),.093,.114,RED,8)
    kit.begin('sleeve_space')
    roundel(kit,(0,0,0),1.08,.235,DARK,8)
    turn=Matrix.Rotation(tau/4,4,'X')
    for radius,width,material in [(1,.118,TEAL),(.841,.033,GOLD),(.76,.054,JADE)]:loop(kit,radius,0,width,material,32,(0,0,1.18),turn)
    for index in range(8):
        angle=index*tau/8
        kit.slab((sin(angle),0,1.18+cos(angle)),(.217,.31,.235),STONE,turn=Matrix.Rotation(angle,4,'Y'))
    kit.lathe([(.023,.795),(.249,1.18),(.023,1.565)],JADE,6,6)
    kit.begin('spirit_pond')
    roundel(kit,(0,0,0),1.394,.224,DARK,16)
    loop(kit,1.254,.227,.128,STONE,16)
    roundel(kit,(0,0,.185),1.178,.094,'ql_water',24)
    for offset,depth in [(-.64,.12),(.42,-.51),(.64,.32)]:
        roundel(kit,(offset,depth,.27),.293,.034,JADE,10)
        for index in range(7):
            angle=tau*index/7
            ray(kit,[(offset,depth,.302),(offset+.092*cos(angle),depth+.092*sin(angle),.385),(offset+.171*cos(angle),depth+.171*sin(angle),.496)],[.032,.066,.008],WHITE,5)

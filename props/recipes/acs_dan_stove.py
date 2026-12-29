from recipes.acs_ritual import *

NAME = 'acs_dan_stove'
INK_MODE = True
TEXTURE = 1536
FOOTPRINT = (2, 2)


def build(kit):
    kit.begin('body')
    vessel(kit,1.24,True)
    for index in range(8):
        angle = tau*(index+.5)/8
        ray(kit,[(sin(angle)*radius,cos(angle)*radius,level) for radius,level in ((.91,1.55),(.74,1.68),(.59,1.83),(.23,1.93))],.024,TEAL,5)
    kit.collar((0,0,2.18),.154,.027,GOLD)
    for part, color, height in [('fire',(.76,.15,.035,1),.38),('frost',(.16,.76,.88,1),.59)]:
        kit.begin(part,solid_mat={'color':color,'emission':color,'strength':.45})
        for index in range(8):
            angle = tau*index/8
            ray(kit,[(sin(angle)*radius,cos(angle)*radius,level) for radius,level in [(.55,1.62),(.64,1.73),(.79 if part=='frost' else .56,1.73+height*(1-.32*(index%2)))]],[.09,.097,.009],JADE,5)
        loop(kit,.96,.855,.024,JADE)

from recipes.acs_ritual import *

NAME = 'acs_refining_table'
INK_MODE = True
TEXTURE = 1536
FOOTPRINT = (2, 2)


def build(kit):
    kit.begin('body')
    roundel(kit,(0,0,0),1.4,.23,DARK,8)
    roundel(kit,(0,0,.2),1.24,.13,STONE,8)
    roundel(kit,(0,0,.32),.81,.33,TEAL)
    roundel(kit,(0,0,.63),1,.12,JADE)
    compass(kit,.97,.752,WHITE)
    kit.collar((0,0,.35),.83,.032,GOLD,8)
    kit.lotus_inlay((0,0,.765),.55,TEAL,petals=6)
    for side in (-1,1):
        ray(kit,[(side*1.06,0,.28),(side*1.22,0,.89),(side*.93,0,1.51)],[.19,.125,.025],DARK)
        loop(kit,.15,0,.033,GOLD,12,(side*1.21,0,.86))
    kit.begin('glow',solid_mat={'color':(.055,.39,.31,1),'emission':(.12,.63,.5,1),'strength':.19})
    loop(kit,.63,.762,.022,JADE)
    kit.lathe([(.025,.91),(.27,1.28),(.018,1.89)],JADE,6,6)

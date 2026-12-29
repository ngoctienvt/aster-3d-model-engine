from recipes.acs_ritual import *

NAME = 'acs_sect_gate'
INK_MODE = True
TEXTURE = 1536
FOOTPRINT = (3, 1)


def build(kit):
    kit.begin('big_gate')
    for side in (-1,1):
        for offset in (1.08,1.95):
            center = side*offset
            roundel(kit,(center,0,0),.29,.34,STONE,8)
            ray(kit,[(center,0,.3),(center,0,2.62)],.13,RED,12)
            for level in (.4,2.16,2.49): loop(kit,.141,level,.026,WOOD,12,(center,0,0))
            for sign in (-1,1):
                kit.slab((center,sign*.19,2.48),(.16,.14,.63),WOOD,turn=Matrix.Rotation(sign*.89,4,'X'))
        kit.slab((side*1.51,0,.47),(.86,.28,.87),STONE)
        kit.slab((side*1.51,0,.94),(.94,.39,.11),DARK)
        roundel(kit,(side*1.52,0,1.69),.194,.4,RED,10)
        ray(kit,[(side*1.52,0,1.54),(side*1.52,0,2.27)],.024,GOLD)
        for level in (1.49,1.91):
            kit.collar((side*1.52,0,level),.17,.034,WOOD,10)
        ray(kit,[(side*1.52,0,1.5),(side*1.52,0,1.18)],[.024,.061],RED)
    for level in (2.23,2.61): kit.slab((0,0,level),(4.45,.34,.16),WOOD)
    kit.roof((0,0,2.65),(4.81,1.93,.86),TEAL,sag=.18,eave_lift=.21,tile_cols=30,nu_lo=14,nv_lo=6)
    for side in (-1,1):
        kit.slab((0,side*.24,2.39),(1.21,.1,.47),JADE)
        for offset in (-.31,0,.31): kit.slab((offset,side*.301,2.39),(.146,.034,.146),GOLD,turn=Matrix.Rotation(.785,4,'Y'))
    kit.begin('sect_stele')
    roundel(kit,(0,0,0),.69,.22,DARK,8)
    kit.slab((0,0,.98),(.81,.38,1.55),STONE,bevel=.04)
    kit.slab((0,0,1.79),(1.02,.52,.14),DARK)
    roundel(kit,(0,0,1.85),.39,.26,JADE,6)
    for side in (-1,1):
        kit.slab((0,side*.2,1),(.54,.055,1.23),TEAL)
        for level in (.64,.95,1.26): kit.slab((0,side*.236,level),(.17,.03,.17),GOLD,turn=Matrix.Rotation(.785,4,'Y'))

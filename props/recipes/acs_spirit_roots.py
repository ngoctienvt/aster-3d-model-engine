from nature_kit import prepare_export, cards
from recipes.acs_canopy import crown, frond, bud, petal_leaf
from recipes.acs_grove import *

NAME = 'acs_spirit_roots'
TEXTURE = 1536
INK_MODE = True
FOOTPRINT = (2, 2)
MAX_EAVE_OVERHANG = 0
CAGE = .009


def build(kit):
    crown(kit,'huo',2.1,BARK,1,[0,0,.21,.15,-.05,-.21,-.33],[(1,-.72,.5,.69),(2,.85,.62,.73),(3,-.81,.76,.63),(4,.5,.83,.67),(5,-.17,.94,.55)])
    kit.begin('jin')
    sprays = []
    for index in range(7):
        yaw = index*tau/7
        stem(kit,[grow(BASE,yaw,.68,.032),grow(BASE,yaw,.31,.17),(0,0,.68)],[.024,.115,.14],WOOD)
    stem(kit,[BASE,(0,0,.48),(0,0,.82)],[.25,.19,.12],BARK,9)
    for side in (-1,1):
        yaw = .785 if side > 0 else .785+tau/2
        arc = [grow(BASE,yaw,reach,level) for reach,level in ((0,.52),(.38,.87),(.76,1.17),(.94,1.69),(.82,2.09),(.55,2.42),(.39,2.68))]
        stem(kit,arc,[.18,.16,.134,.1,.077,.046,.015],WOOD,8)
        for joint in (2,3,4,5,6):
            tip = grow(arc[joint],yaw,.37 if joint<5 else .18,.23)
            stem(kit,[arc[joint],tip],[.055,.012],OCHRE)
            sprays.append((tip,.45 if joint<5 else .34,14))
            for fan in (-1,0,1):
                frond(kit,tip,yaw+fan*1.12,.21,.34+.09*(fan==0),.104,OCHRE if fan else MILK)
    stem(kit,[(0,0,.74),(0,0,1.19),(0,0,1.52)],[.11,.062,.031],OCHRE)
    bud(kit,(0,0,1.69),.245,OCHRE,1.55)
    for index in range(6):
        frond(kit,(0,0,1.31),index*tau/6,.32,.42,.113,MILK)
    cards(kit,'jin',2,sprays,38,limit=1.49)
    kit.begin('mu')
    sprays = []
    for vine in range(3):
        path = [grow((0,0,.12+index*.15),vine*tau/3+index*.45,.31,0) for index in range(16)]
        stem(kit,path,[.113-index*.006 for index in range(16)],BARK if vine else WOOD,7)
        stem(kit,[grow(path[0],vine*tau/3,.27,-.08),path[0]],[.034,.12],WOOD)
        for index in range(3,16,3):
            yaw = vine*tau/3+index*.45
            elbow = grow(path[index],yaw,.35,.22)
            hook = grow(elbow,yaw+.7,.23,-.11)
            stem(kit,[path[index],elbow,hook,grow(hook,yaw+2,.15,-.32)],[.078,.056,.033,.009],WOOD)
            sprays.append((elbow,.44,7))
    kit.tube([BASE,(0,0,.2)],[.41,.32],BARK,12,8)
    cards(kit,'mu',1,sprays,37,limit=1.49)
    kit.begin('shui')
    stem(kit,[BASE,(0,0,.49)],[.11,.06],LEAF)
    for index in range(8):
        petal_leaf(kit,(0,0,.234),index*tau/8,1.28,.09,.44,LEAF if index%2 else JADE,True)
    for tier,count in enumerate((9,7,5)):
        for index in range(count):
            angle = index*tau/count+tier*.51
            tone = ((JADE,BLUE,JADE),(MILK,JADE,MILK),(MILK,MILK,MILK))[tier][index%3]
            petal_leaf(kit,(0,0,.43),angle,1.04-.245*tier,.29+.17*tier+.047*(index%3),.34-.058*tier,tone,True)
    bud(kit,(0,0,1.03),.198,OCHRE,1.18)
    for index in range(8):
        bud(kit,grow((0,0,1.08),index*tau/8,.209,0),.052,MILK,1.45)
    kit.begin('tu')
    for index in range(6):
        yaw = index*2.4
        base = grow(BASE,yaw,.42+.052*(index%3) if index else 0,0)
        scale = .86+.13*(index%3)
        kit.lathe([(radius*scale,level*scale) for radius,level in [(0,0),(.12,0),(.22,.08),(.25,.18),(.216,.285),(.123,.37),(.071,.47),(.049,.54),(0,.55)]],OCHRE,14,8,center=base)
        tip = grow(base,yaw,.26,1.12+.22*(index%3))
        stem(kit,[grow(base,0,0,.44*scale),grow(base,yaw,.025,.55*scale),base.lerp(tip,.75),tip],[.067,.052,.043,.023],MOSS)
        for tier in range(4):
            petal_leaf(kit,base.lerp(tip,.48+.14*tier),yaw+2.4*tier,.56-.035*tier,.075+.036*tier,.12,LIGHT if tier%2 else MOSS)
        for side in (-1,1): bud(kit,grow(tip,yaw+side,.08,-.09),.092,MILK,1.44)

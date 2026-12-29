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
    for index, reach in enumerate((.86,.55,.73,.94,.61)):
        yaw = index*tau/5+.32
        knee = grow(BASE,yaw+.31,reach*.47,.19)
        stem(kit,[(0,0,.69),grow(BASE,yaw,.18,.38),knee,grow(BASE,yaw+.46,reach*.73,.082),
                  grow(BASE,yaw+.26,reach,.022)],[.152,.14,.102,.062,.016],WOOD,8)
        stem(kit,[knee,grow(BASE,yaw+.05,reach*.61,.085),grow(BASE,yaw-.19,reach*.84,.022)],
             [.072,.046,.012],BARK)
    stem(kit,[BASE,(0,0,.48),(0,0,.82)],[.25,.19,.12],BARK,9)
    for side in (1,):
        yaw = .785
        arc = [grow(BASE,yaw,reach,level) for reach,level in ((0,.52),(.38,.87),(.76,1.17),(.94,1.69),(.82,2.09),(.31,2.42),(-.36,2.68))]
        stem(kit,arc,[.21,.2,.17,.145,.117,.079,.034],WOOD,9)
        for joint in (2,3,4,5,6):
            tip = grow(arc[joint],yaw,.37 if joint<5 else .18,.23)
            stem(kit,[arc[joint],tip],[.081,.033],WOOD)
            frond(kit,arc[joint],yaw+2.6,.32,.23,.12,OCHRE)
            sprays.append((tip,.45 if joint<5 else .34,14))
            for fan in (-1,0,1):
                frond(kit,tip,yaw+fan*1.12,.21,.34+.09*(fan==0),.104,OCHRE if fan else MILK)
    stem(kit,[(0,0,.74),(0,0,1.19),(0,0,1.52)],[.11,.062,.031],OCHRE)
    stem(kit,[(0,0,1.52),(-.08,-.08,1.94),arc[-1]],[.063,.045,.021],OCHRE)
    for index in range(5):
        frond(kit,(0,0,1.47),index*tau/5,.21,.69,.14,OCHRE if index%2 else MILK)
    sprays.append(((-.12,-.12,2.16),.42,10))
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
        kit.lathe([(radius*scale,level*scale) for radius,level in [(0,0),(.16,0),(.18,.08),(.12,.18),(.26,.285),(.25,.37),(.104,.47),(.066,.54),(0,.55)]],OCHRE,14,8,center=base)
        for spur in (-1,1):
            ridge = grow(base,yaw+spur*.94,.31,.17)
            stem(kit,[grow(base,yaw,0,.35*scale),ridge,grow(base,yaw+spur*.94,.52,.026)],[.121,.082,.019],OCHRE)
        tip = grow(base,yaw,.19,2.03 if not index else 1.02+.17*(index%3))
        stem(kit,[grow(base,0,0,.44*scale),grow(base,yaw,.025,.55*scale),base.lerp(tip,.75),tip],[.067,.052,.043,.023],MOSS)
        for tier in range(4):
            petal_leaf(kit,base.lerp(tip,.48+.14*tier),yaw+2.4*tier,.68-.055*tier,.13+.052*tier,.215,JADE if tier%2 else LIGHT)
        for petal in range(5):
            frond(kit,tip,yaw+petal*tau/5,.29,.16,.115,OCHRE if petal%2 else MILK)
        bud(kit,grow(tip,yaw,0,.14),.104,OCHRE,1.5)

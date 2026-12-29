from recipes.acs_grove import *

NAME = 'acs_spirit_roots'
TEXTURE = 1536
INK_MODE = True
FOOTPRINT = (2, 2)
MAX_EAVE_OVERHANG = 0
CAGE = .009


def build(kit):
    tree(kit,'huo',2.1,.8,BARK,[LEAF,MOSS])
    tree(kit,'jin',2.74,.62,WOOD,[OCHRE,MOSS])
    kit.begin('mu')
    for vine in range(3):
        path = [grow((0,0,.12+index*.15),vine*tau/3+index*.45,.31,0) for index in range(16)]
        stem(kit,path,[.113-index*.006 for index in range(16)],BARK if vine else WOOD,6)
        for index in range(3,16,3):
            yaw = vine*tau/3+index*.45
            elbow = grow(path[index],yaw,.35,.22)
            hook = grow(elbow,yaw+.7,.23,-.11)
            stem(kit,[path[index],elbow,hook,grow(hook,yaw+2,.15,-.32)],[.078,.056,.033,.009],WOOD)
            for side in [-1,1]: blade(kit,elbow,yaw+side,.34,.15,.097,LEAF)
    mass(kit,BASE,.58,.24,BARK)
    kit.begin('shui')
    for index in range(6): mass(kit,grow(BASE,index*tau/6,.78,0),.62,.14,LEAF if index%2 else JADE,index,.83)
    stem(kit,[BASE,(0,0,.49)],[.11,.06],LEAF)
    bloom(kit,(0,0,.46),1.12,[MILK,BLUE,OCHRE,RED,JADE],11)
    kit.begin('tu')
    for index in range(7):
        yaw = index*2.4
        base = grow(BASE,yaw,.48 if index else 0,0)
        mass(kit,base,.29,.44,OCHRE,index)
        tip = grow(base,yaw,.26,.94+.17*(index%3))
        stem(kit,[grow(base,0,0,.1),tip],[.06,.029],MOSS)
        for tier in range(4):
            blade(kit,base.lerp(tip,.42+.16*tier),yaw+2.4*tier,.49,.23,.133,LIGHT if tier%2 else MOSS)
        for side in [-1,1]: mass(kit,grow(tip,yaw+side,.08,-.11),.096,.19,MILK,index)

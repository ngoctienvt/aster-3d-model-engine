from recipes.acs_ritual import *

NAME = 'acs_statues_sacred'
INK_MODE = True
TEXTURE = 3072
FOOTPRINT = (1, 1)


def pearl(kit, center, size, mat=STONE):
    shape = kit.lathe([(.36,-.94),(.8,-.63),(1,0),(.84,.56),(.4,.95)],mat,10,10)
    shape.data.transform(Matrix.Translation(center) @ Matrix.Diagonal((*size,1)))


def pedestal(kit, name):
    kit.begin(name)
    roundel(kit,(0,0,0),.685,.16,DARK,8)
    roundel(kit,(0,0,.15),.58,.095,STONE,8)


def sage(kit, index):
    pedestal(kit,'statue_'+str(index))
    robe = [STONE,JADE,DARK][index-1]
    kit.lathe([(.54,.24),(.51,.4),(.35,.73),(.41,1.14),(.22,1.31)],robe,12,12)
    pearl(kit,(0,0,1.49),(.247,.226,.29),WHITE)
    for side in (-1,1):
        ray(kit,[(side*.29,0,1.16),(side*.39,.22,.88),(side*.143,.38,.99)],[.157,.2,.14],robe)
        ray(kit,[(side*.21,.105,1.28),(side*.11,.38,.94),(side*.32,.35,.36)],.041,WHITE)
        ray(kit,[(side*.05,.22,1.53),(side*.151,.18,1.54)],.02,DARK)
    ray(kit,[(0,.157,1.42),(0,.26,1.25),(.07,.39,1.06)],[.153,.112,.014],STONE)
    roundel(kit,(0,0,1.685),.237,.099,DARK)
    if index==1:
        pearl(kit,(0,0,1.84),(.136,.13,.14),JADE)
        pearl(kit,(0,.48,1.09),(.14,.14,.14),JADE)
        loop(kit,.453,0,.034,GOLD,24,(0,-.21,1.49),Matrix.Rotation(1.571,4,'X'))
    elif index==2:
        kit.slab((0,0,1.845),(.57,.29,.135),DARK)
        kit.slab((0,.49,1.125),(.197,.073,.506),WHITE,turn=Matrix.Rotation(-.28,4,'X'))
    else:
        for offset in (-.145,0,.145):ray(kit,[(offset,0,1.74),(offset*1.24,0,1.99-abs(offset))],[.093,.035],JADE)
        ray(kit,[(-.49,.31,.24),(-.49,.31,1.72)],.034,GOLD)
        loop(kit,.119,0,.032,JADE,12,(-.49,.31,1.75),Matrix.Rotation(1.57,4,'X'))


def beast(kit, kind):
    pedestal(kit,kind)
    shell = kind=='LsXuanWu_Carve'
    bird = kind=='LsPhoenix_Carve'
    dragon = kind=='LsDragon_Carve'
    panda = kind=='LsPanda_Carve'
    lion = kind=='stone_lion'
    fox = kind=='LsFox_Carve'
    height = .68 if shell else 1.42 if dragon or bird else 1.08
    surface = JADE if dragon or bird else STONE
    if dragon:
        ray(kit,[(.47,-.2,.33),(.17,.23,.41),(-.4,.1,.56),(-.33,-.21,.85),(.21,-.19,1.08),(0,.18,1.43)],[.047,.146,.19,.18,.155,.175],JADE,10)
        for step in range(5):
            ray(kit,[(.12,-.18,1.05+step*.06),(.24,-.49+step*.06,1.19+step*.07)],[.084,.009],DARK)
    else:
        pearl(kit,(0,-.09,.53 if shell else .67),(.49 if shell else .35,.49 if shell else .344,.295 if shell else .445),JADE if shell else surface)
        if bird:ray(kit,[(0,0,.72),(0,.23,1.27),(0,.18,1.44)],[.25,.131,.11],JADE)
        for side in (-1,1):
            pearl(kit,(side*.24,.225,.36),(.14,.196,.12),DARK if panda else STONE)
            if shell:pearl(kit,(side*.28,-.35,.354),(.163,.18,.126))
            elif not bird:ray(kit,[(side*.23,.18,.365),(side*.22,.17,.803)],.116,DARK if panda else surface)
    if shell:
        for level in (.54,.68):loop(kit,.49 if level<.6 else .427,level,.023,DARK,12,(0,-.09,0))
        ray(kit,[(-.38,-.29,.42),(-.55,-.15,.86),(-.3,-.12,1.15),(-.02,-.11,1.03)],[.096,.067,.062,.088],JADE)
    if lion:
        for index in range(12):
            angle=index*tau/12
            pearl(kit,(.332*cos(angle),.093,height+.33*sin(angle)),(.126,.15,.131),DARK)
        pearl(kit,(.285,.442,.418),(.165,.165,.165),JADE)
    if fox or bird:
        for index in range(-3,4):
            ray(kit,[(0,-.27,.44),(index*.148,-.43,.76),(index*.205,-.49,1.45-abs(index)*.146)],[.083,.12,.012],JADE if index%2 else STONE)
    if bird:
        for side in (-1,1):
            for index in range(4):ray(kit,[(side*.19,0,.66),(side*.45,0,.98),(side*(.711-index*.079),-.13,1.23+index*.108)],[.1,.091,.009],JADE if index%2 else DARK)
    size=.17 if bird or shell else .298
    depth=.476 if shell else .22
    pearl(kit,(0,depth,height),(size,size*.87,size),surface)
    ray(kit,[(0,depth+.102,height-.029),(0,depth+(.24 if shell else .414 if fox or dragon else .325),height-.09)],[size*.56,.012 if bird else size*.31],GOLD if bird else DARK if panda else STONE)
    for side in (-1,1):
        pearl(kit,(side*size*.48,depth+size*.73,height+.031),(.067 if panda else .033,.031,.07 if panda else .036),DARK)
        if panda or lion:pearl(kit,(side*.24,.158,height+.204),(.105,.103,.113),DARK)
        elif not shell:
            ray(kit,[(side*size*.52,depth,height+.1),(side*size*.93,depth-(.27 if dragon or bird else .06),height+(.53 if dragon or fox else .35))],[size*.41,.012],DARK if not bird else JADE)
    if kind=='LsDog_Carve':
        loop(kit,.288,.856,.039,JADE,12,(0,.074,0))
        ray(kit,[(.21,-.284,.43),(.42,-.43,.71),(.42,-.3,.95),(.31,-.17,.97)],[.09,.085,.064,.046],STONE)


def build(kit):
    for index in (1,2,3):sage(kit,index)
    for kind in ('stone_lion','LsDragon_Carve','LsPhoenix_Carve','LsXuanWu_Carve','LsFox_Carve','LsPanda_Carve','LsDog_Carve'):beast(kit,kind)

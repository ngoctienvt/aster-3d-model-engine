from recipes.ct_botany import grow, blade

NAME = 'ct_wheat_crop'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = 0.008
AO_DISTANCE = .32
AO_STRENGTH = .39
FOOTPRINT = (1, 1)
MAX_EAVE_OVERHANG = 0


def build(kit):
    for stage, alias in enumerate(('sprout','young','tall','ripe','withered')):
        kit.begin(alias)
        color = 'ql_soil' if stage==4 else 'ql_wheat' if stage==3 else 'ql_bamboo'
        for plant in range(9):
            angle = plant*2.4
            base = ((plant%3-1)*.36,(plant//3-1)*.36,.016)
            height = [.14,.38,.69,.74,.3][stage]*(.88+.06*(plant%4))
            tip = grow(base,angle,.081,height)
            kit.tube([base,tip],[.028,.017],color,3,3)
            for side in [-1,1]:
                blade(kit,grow(base,angle,.02,height*.31),angle+side*1.55,.194 if stage else .105,
                      height*.46 if stage!=4 else .024,.069,color if side==1 or stage>=3 else 'ql_pine')
            if stage>=2:
                reach = [.035,.21,.177][stage-2]
                end = grow(tip,angle,reach,[.248,-.076,-.13][stage-2])
                kit.tube([tip,grow(tip,angle,reach*.48,.115 if stage==2 else .05),end],
                         [.043,.115,.022],color,5,5,subdiv_hi=1)

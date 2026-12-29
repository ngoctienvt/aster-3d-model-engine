from recipes.ct_botany import grow, folded_leaf

NAME = 'ct_wheat_crop'
TEXTURE = 768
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
            tip = grow(base,angle,.052+.026*(plant%3),height)
            kit.tube([base,tip],[.026,.018],color,3,3)
            for side in [-1,1]:
                folded_leaf(kit,grow(base,angle,.02,height*.31),angle+side*1.55,.295 if stage else .122,
                      height*.57 if stage!=4 else .024,.081,'ql_grass' if side<0 and stage<3 else 'ql_soil' if stage==4 else 'ql_bamboo' if side<0 else color)
            if stage>=2:
                reach = [.053,.219,.177][stage-2]
                end = grow(tip,angle,reach,[.29,-.103,-.13][stage-2])
                neck = grow(tip,angle,reach*.48,.115 if stage==2 else .022)
                kit.tube([tip,neck,end],[.022,.019,.009],color,3,3,subdiv_hi=1)
                for grain in range(3):
                    start = tip.lerp(end,.18+.212*grain)
                    start.z += .018
                    point = grow(start,angle+(-1)**grain*.79,.087,.068 if stage==2 else -.069)
                    kit.tube([start,point],[.041,.009],'ql_sack' if stage==3 and grain%2 else color,3,3)

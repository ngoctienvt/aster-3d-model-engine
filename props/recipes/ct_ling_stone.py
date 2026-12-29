from math import sin, cos, tau

NAME = 'ct_ling_stone'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = False
CAGE = 0.018
AO_DISTANCE = .32
AO_STRENGTH = .39
FOOTPRINT = (1, 1)
MAX_EAVE_OVERHANG = 0


def build(kit):
    for variant, alias in enumerate('abc'):
        kit.begin(alias)
        kit.crag((0,0,0),(.98,.9,.34),'ql_stone_dark',sides=7,tiers=2,seed=53+variant,wobble=.002)
        specs = [(0,0,0,.229,1.31-.095*variant,.06,-.05,.2)]
        for piece in range(4+variant):
            angle = variant+piece*tau/(4+variant)
            specs.append((.28*cos(angle),.28*sin(angle),-.058,.122,.49+.134*(piece%3),0,.29,angle))
        kit.crystal_cluster((0,0,.15),specs,'ql_jade',sides=6,wobble=.001)

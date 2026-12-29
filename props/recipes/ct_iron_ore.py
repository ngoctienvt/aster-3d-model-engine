from recipes.ct_botany import grow

NAME = 'ct_iron_ore'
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
        kit.crag((0,0,0),(1.04,.92,.51),'ql_stone_dark',sides=7,tiers=3,seed=17+variant,wobble=.002)
        for piece in range(4+variant):
            angle = variant+piece*6.283/(4+variant)
            base = grow((0,0,.038),angle,.325,0)
            height = .43+.11*((piece+variant)%4)
            top = grow(base,angle,.083,height)
            kit.tube([base,grow(base,angle,.05,height*.71),top],[.18,.224,.145],'ql_ore',5,5,subdiv_hi=1)
            seam = grow(top,angle,.018,.016)
            kit.tube([grow(seam,angle,-.15,-.038),seam,grow(seam,angle+.36,.14,-.034)],
                     [.019,.087,.036],'ql_wood',4,4,subdiv_hi=1)

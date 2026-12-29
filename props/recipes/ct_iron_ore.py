from math import sin
from recipes.ct_botany import grow

NAME = 'ct_iron_ore'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = False
CAGE = 0.018
AO_DISTANCE = .32
AO_STRENGTH = .32
FOOTPRINT = (1, 1)
MAX_EAVE_OVERHANG = 0


def build(kit):
    for variant, alias in enumerate('abc'):
        kit.begin(alias)
        kit.crag((0,0,0),(1.24,1.04,.21),'ql_stone_dark',sides=8,tiers=3,seed=17+variant,wobble=.002)
        for index, (east,north,width,depth,height) in enumerate([
                (-.13,.09,.94,.79,.79),(.28,-.13,.67,.75,.51),(-.29,-.28,.51,.55,.33),
                (.12,.38,.73,.45,.39),(-.48,.17,.38,.47,.23)]):
            angle = .47+variant*1.95+index*.29
            peak = grow((east,north,0),angle,.14,height*(1+.13*sin(angle*4)))
            kit.crag((east,north,0),(width,depth,peak.z),'ql_rust' if index!=2 else 'ql_stone_dark',
                     sides=6,tiers=3,seed=13+index+variant,lean=(peak.x-east,peak.y-north),tilt_top=.68,wobble=.002)
            if index < 3:
                for step in range(3):
                    point = grow(peak,angle+2.8,.09+step*.089,-peak.z*(.17+step*.22))
                    kit.crag(point,(width*(.49-.08*step),depth*.31,.151-.027*step),
                             'ql_rust' if step!=1 else 'ql_iron',sides=5,tiers=2,seed=index+step,lean=(.072,-.041),tilt_top=.73,wobble=.001)
        for chip in range(7):
            kit.crag(grow((0,0,0),chip*2.4,.536,0),(.28,.23,.106+.043*(chip%3)),
                     'ql_rust' if chip%3 else 'ql_soil',sides=5,tiers=2,seed=chip,wobble=.001)

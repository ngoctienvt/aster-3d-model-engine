from math import sin, cos, tau
from mathutils import Matrix, Vector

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
        specs = [(0,0,0,.193,1.38-.119*variant,.09,-.12,.2)]
        for piece in range(4+variant):
            angle = variant+piece*tau/(4+variant)
            specs.append((.28*cos(angle),.28*sin(angle),-.058,.109+.021*(piece%2),.38+.185*(piece%3),.09,.42,angle))
        kit.crystal_cluster((0,0,.15),specs,'ql_jade',sides=6,wobble=.001)
        for east,north,up,radius,height,tilt,lean,yaw in specs:
            rotation = Matrix.Rotation(yaw,3,'Z') @ Matrix.Rotation(tilt,3,'X') @ Matrix.Rotation(lean,3,'Y')
            for face in range(0,6,2):
                angle = (face+.5)*tau/6
                points = [Vector((east,north,up+.15))+rotation @ Vector((cos(angle)*radius*offset,sin(angle)*radius*offset,height*lift))
                          for lift,offset in ((.12,.837),(.49,.846),(.73,.781),(.96,.122))]
                kit.tube(points,[radius*factor for factor in (.016,.31,.185,.009)],'ql_glint',3,3,subdiv_hi=1)
        for index in range(7):
            angle = index*tau/7+variant
            kit.crag((.43*cos(angle),.41*sin(angle),0),(.31,.26,.138+.081*(index%3)),
                     'ql_river_crag',sides=5,tiers=2,seed=index+5,wobble=.001)

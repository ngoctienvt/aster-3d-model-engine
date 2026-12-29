from math import pi
from mathutils import Matrix, Vector

TEXTURE = 512
INK_MODE = True
FOOTPRINT = (1, 1)
CAGE = .012


def build(kit):
    kit.begin('water')
    surface = kit.slab((0,0,.016),(1.5,1.5,.032),'ql_water',bevel=0)
    for face in surface.data.polygons:
        face.use_smooth = False
    for side, alias in enumerate(('north','west','south','east')):
        kit.begin(alias)
        rotation = Matrix.Rotation(side*pi/2,4,'Z')
        for index in range(5):
            center = rotation @ Vector((-.60+index*.30,.682,.061))
            kit.slab(center,(.30,.136,.122),'ql_stone_dark',bevel=0,turn=rotation)
            if index == 2:
                kit.pine_pad((center.x,center.y,.11),.066,.066,.028,'ql_bamboo',index,4,.001)

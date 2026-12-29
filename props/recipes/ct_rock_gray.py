from math import cos, sin

NAME = 'ct_rock_gray'
TEXTURE = 1024
INK_MODE = True
FOOTPRINT = (1, 1)
MAX_EAVE_OVERHANG = 0
CAGE = .035


def build(kit):
    for variant, alias in enumerate('abc'):
        kit.begin(alias)
        for piece, width in enumerate((.99,.58,.39,.24,.18)):
            angle = variant*2.1+piece*1.58
            distance = .04 if not piece else .35
            center = (distance*cos(angle),distance*sin(angle),0)
            rock = kit.crag(center,(width,width*.83,width*(.68+.18*variant)),
                     'ql_moonstone',
                     sides=9,tiers=5,seed=variant*7+piece,lean=(.105,-.052),wobble=0,tilt_top=.12)
            for vertex in rock.data.vertices:
                level = min(1,vertex.co.z/(width*(.68+.18*variant)))
                vertex.co.z *= 1.49-.49*level
            for face in rock.data.polygons:
                face.use_smooth = True

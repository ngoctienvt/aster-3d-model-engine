from recipes.ct_botany import grow

NAME = 'ct_rock_gray'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = 0.018
AO_DISTANCE = .32
AO_STRENGTH = .39
FOOTPRINT = (1, 1)
MAX_EAVE_OVERHANG = 0


def build(kit):
    for variant, alias in enumerate('abc'):
        kit.begin(alias)
        for piece in range(3+variant):
            center = grow((0,0,0),variant*2.1+piece*1.62,.11 if piece==0 else .427,0)
            width = [.97,.49,.32,.42,.26][piece]
            height = width*(.71+.124*variant)
            kit.stone((*center.xy,height*.5),(width,width*.85,height),'ql_stone_dark' if piece not in (0,2) else 'ql_stone',
                      cuts=2 if piece==0 else 0,wobble=0,subdiv=2)

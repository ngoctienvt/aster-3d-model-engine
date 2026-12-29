from recipes.ct_botany import grow, blade

NAME = 'ct_ground_detail'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = 0.008
AO_DISTANCE = .32
AO_STRENGTH = .39
FOOTPRINT = (1, 1)
MAX_EAVE_OVERHANG = 0


def build(kit):
    for index, alias in enumerate('abcdefgh'):
        kit.begin(alias)
        if index>=6:
            for piece in range(index-3):
                center = grow((0,0,.052),piece*2.4,.115+.038*piece,0)
                kit.stone(center,(.22-.027*piece,.15,.104),'ql_stone' if index==6 else 'ql_stone_dark',cuts=0,subdiv=1,wobble=0)
            continue
        for leaf in range(4+index%3):
            blade(kit,(0,0,.01),leaf*2.4+index,.141+.048*(leaf%3),.11+.058*((leaf+index)%3),.056,
                  'ql_pine' if index%2 else 'ql_bamboo')
        if index>=4:
            kit.tube([(0,0,.009),(0,0,.32)],.017,'ql_pine',3,3)
            for petal in range(3):
                blade(kit,(0,0,.32),petal*2.094,.127,.074,.06,'ql_plaster' if index==4 else 'ql_jade')

from recipes.ct_botany import grow, folded_leaf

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
                kit.stone(center,(.247-.028*piece,.132+.021*(piece%2),.104),'ql_stone' if index==6 else 'ql_stone_dark',cuts=0,subdiv=1,wobble=0)
            continue
        for leaf in range(6 if index>=4 else 8+index%4):
            folded_leaf(kit,(0,0,.01),leaf*2.4+index,.184+.052*(leaf%3),.13+.086*((leaf+index)%4),.044,
                  'ql_grass' if (leaf+index)%5==0 else 'ql_pine' if index%2 else 'ql_bamboo')
        if index>=4:
            kit.tube([(0,0,.009),(0,0,.39)],.017,'ql_pine',3,3)
            for petal in range(4):
                folded_leaf(kit,(0,0,.39),petal*1.257,.156 if petal%2 else .084,-.017 if petal%2 else .162,.076,'ql_iris')
            kit.tube([(0,0,.39),(0,0,.475)],[.047,.018],'ql_wheat',3,3)

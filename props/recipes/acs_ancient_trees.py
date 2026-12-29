from recipes.acs_grove import *

NAME = 'acs_ancient_trees'
TEXTURE = 1536
INK_MODE = True
FOOTPRINT = (2, 2)
MAX_EAVE_OVERHANG = 0
CAGE = .009


def build(kit):
    tree(kit,'dead_phoenixwood',3.25,1.06,BARK,[])
    tree(kit,'ginkgo_big',4.12,.94,WOOD,[MOSS,OCHRE])
    tree(kit,'peach',2.38,.92,BARK,[MOSS,LIGHT])
    tree(kit,'jade',3.08,.79,JADE,[LEAF,JADE])
    tree(kit,'bone',3.54,.83,MILK,[])
    tree(kit,'lingshu',3.31,.95,WOOD,[LEAF,MOSS,LEAF])
    tree(kit,'zixiao',5.2,.92,BARK,[INK,JADE,LEAF])

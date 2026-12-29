import math
from nature_kit import prepare_export, tree

NAME = 'ct_tree_pine'
TEXTURE = 1024
INK_MODE = True
FOOTPRINT = (1, 1)
MAX_EAVE_OVERHANG = 0
CAGE = .018


def build(kit):
    for index, alias in enumerate('abc'):
        tree(kit, alias, index)
    kit.begin('stump')
    kit.tube([(0,0,0),(0,0,.09),(.015,0,.32)],[.23,.17,.145],'ql_wood_dark',12,9,subdiv_hi=1)
    kit.tube([(.015,0,.319),(.015,0,.33)],.127,'ql_wood_light',12,9)
    for angle in range(5):
        kit.tube([(0,0,.13),(.29*math.cos(angle*1.26),.29*math.sin(angle*1.26),.034)],[.092,.031],'ql_wood_dark',6,5)

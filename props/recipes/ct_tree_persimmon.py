from nature_kit import prepare_export, tree

NAME = 'ct_tree_persimmon'
TEXTURE = 1024
INK_MODE = True
FOOTPRINT = (1, 1)
MAX_EAVE_OVERHANG = 0
CAGE = .018
AO_STRENGTH = .26


def build(kit):
    for index, alias in enumerate('ab'):
        tree(kit, alias, index, autumn=True)

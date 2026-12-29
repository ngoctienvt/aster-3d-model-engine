from recipes.ct_arena import (AO_DISTANCE, AO_STRENGTH, CAGE, FOOTPRINT, INK_MODE,
                              MAX_EAVE_OVERHANG, SMOOTH_NORMALS, TEXTURE, TILE_SPAN, arena)

NAME = 'ct_arena_crane'


def build(kit):
    arena(kit, 'crane')

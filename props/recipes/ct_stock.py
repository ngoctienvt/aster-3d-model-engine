from mathutils import Matrix

NAME = 'ct_stock'
TEXTURE = 2048
INK_MODE = True
SMOOTH_NORMALS = False
CAGE = .012
AO_DISTANCE = .12
AO_STRENGTH = .32
FOOTPRINT = (1, 1)
TILE_SPAN = 1.5
GOODS = 'wood stone water rice herb ore crystal ingot meal soup salve pill talisman wood_sword steel_sword coat armor bell bait'.split()


def build(kit):
    for item in GOODS:
        for count in (1, 2, 3):
            kit.begin(f'{item}_{count}')
            for row in range(count):
                piece(kit, item, (row-(count-1)/2)*.44)


def piece(kit, item, depth):
    def block(east, height, size, mat, angle=0):
        kit.slab((east, depth, height), size, 'ql_'+mat, turn=Matrix.Rotation(angle, 4, 'Z'))

    def vessel(profile, mat, east=0, sides=7):
        kit.lathe(profile, 'ql_'+mat, center=(east, depth, 0), segs_hi=14, segs_lo=sides)

    if item == 'wood':
        for north, height in [(-.1, .094), (.1, .094), (0, .255)]:
            kit.tube([(-.36, depth+north, height), (.36, depth+north, height)], .094, 'ql_wood_light', segs_lo=6)
        for east in (-.19, .19):
            kit.tube([(east-.03, depth, .176), (east+.03, depth, .176)], .21, 'ql_sack', segs_lo=7)
    elif item in ('stone', 'ore', 'crystal'):
        material = dict(stone='stone', ore='ore', crystal='jade')[item]
        for east, height in [(-.16, .27), (.12, .43)]:
            vessel([(.132, 0), (.175, height*.58), (.018 if item == 'crystal' else .107, height if item != 'crystal' else height*1.6)], material, east, 5)
        if item == 'ore':
            block(.12, .44, (.12, .09, .064), 'iron', .35)
    elif item == 'pill':
        vessel([(.16, 0), (.21, .16), (.19, .21)], 'wood_dark')
        vessel([(.1, .21), (.138, .29), (.078, .38)], 'cinnabar')
    elif item in ('water', 'salve'):
        vessel([(.127, 0), (.208, .22), (.102, .37), (.118, .43)], 'jade' if item == 'water' else 'plaster')
        vessel([(.099, .43), (.102, .48)], dict(water='sack', salve='bamboo')[item])
    elif item in ('rice', 'herb'):
        for column in (-1, 0, 1):
            kit.tube([(0, depth, .028), (column*.21, depth, .42)], .033, 'ql_bamboo', segs_lo=4)
            vessel([(.035, .35), (.1, .46), (.018, .62)], 'wheat' if item == 'rice' else 'pine', column*.21, 4)
        vessel([(.11, .112), (.11, .2)], 'sack', sides=5)
    elif item == 'ingot':
        block(0, .1, (.56, .31, .2), 'iron')
        block(0, .21, (.44, .25, .034), 'stone')
    elif item in ('meal', 'soup', 'bait'):
        vessel([(.11, 0), (.21, .22)], 'plaster' if item != 'bait' else 'wood')
        vessel([(.19, .22), (.08 if item == 'meal' else .17, .35 if item == 'meal' else .25)], dict(meal='sack', soup='wheat', bait='cinnabar')[item])
        block(0, .35 if item == 'meal' else .26, (.13, .055, .04), 'pine', .46)
    elif item == 'talisman':
        block(0, .045, (.64, .31, .09), 'wheat')
        for east in (-.12, 0, .12):
            block(east, .1, (.034, .18, .02), 'cinnabar', .54)
    elif item.endswith('sword'):
        block(.105, .062, (.79, .113, .09), 'wood_light' if item == 'wood_sword' else 'iron')
        block(-.32, .08, (.08, .37, .16), 'gold')
        block(-.47, .06, (.22, .095, .12), 'wood_dark')
    elif item in ('coat', 'armor'):
        block(0, .116, (.54, .4, .232), 'quilt' if item == 'coat' else 'iron')
        for side in (-1, 1):
            block(side*.31, .14, (.13, .32, .22), 'sack' if item == 'coat' else 'tile')
            block(side*.079, .247, (.056, .35, .03), 'wood_dark', side*.47)
    elif item == 'bell':
        vessel([(.206, 0), (.156, .077), (.132, .32), (.064, .395)], 'gold')
        vessel([(.05, .395), (.05, .493)], 'wood_dark')

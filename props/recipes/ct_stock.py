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
                piece(kit, item, (row-(count-1)/2)*.51)


def piece(kit, item, depth):
    def block(east, height, size, mat, angle=0):
        kit.slab((east, depth, height), size, 'ql_'+mat, turn=Matrix.Rotation(angle, 4, 'Z'))

    def vessel(profile, mat, east=0, sides=7):
        kit.lathe(profile, 'ql_'+mat, center=(east, depth, 0), segs_hi=sides, segs_lo=sides)

    if item == 'wood':
        for north, height in [(-.1, .094), (.1, .094), (0, .255)]:
            kit.tube([(-.36, depth+north, height), (.36, depth+north, height)], .094, 'ql_wood_light', segs_lo=6)
        for east in (-.19, .19):
            kit.tube([(east-.03, depth, .176), (east+.03, depth, .176)], .21, 'ql_sack', segs_lo=7)
    elif item == 'rice':
        vessel([(.166,0),(.244,.152),(.186,.318),(.217,.373)],'sack',sides=8)
        vessel([(.192,.369),(.157,.433),(.051,.468)],'plaster',sides=8)
        vessel([(.202,.298),(.207,.33)],'wood_dark',sides=8)
    elif item == 'water':
        vessel([(.178,0),(.235,.302),(.223,.345),(.19,.345),(.187,.291)],'wood',sides=9)
        vessel([(.187,.288),(.19,.313)],'water',sides=9)
        vessel([(.228,.209),(.235,.25)],'iron',sides=9)
    elif item == 'stone':
        for east,height in [(-.204,.204),(.166,.309)]:
            kit.stone((east,depth,height*.56),(.428,.396,height),'ql_stone_dark',cuts=0,subdiv=1,wobble=.002)
    elif item == 'ore':
        kit.crag((0,depth,0),(.68,.45,.296),'ql_ore',sides=6,tiers=3,seed=12,wobble=.002)
        for east,height in [(-.129,.386),(.104,.49)]:
            vessel([(.137,.125),(.154,height-.086),(.065,height)],'soil',east,5)
            block(east,height,(.158,.071,.044),'iron',.65)
    elif item == 'crystal':
        material = 'jade'
        for east, height in [(-.21, .27), (.18, .52)]:
            vessel([(.132, 0), (.175, height*.58), (.018, height*1.6)], material, east, 5)
    elif item == 'pill':
        vessel([(.16, 0), (.21, .16), (.19, .21)], 'wood_dark')
        vessel([(.1, .21), (.138, .29), (.078, .38)], 'cinnabar')
    elif item == 'salve':
        vessel([(.127, 0), (.208, .22), (.102, .37), (.118, .43)], 'plaster')
        vessel([(.099, .43), (.102, .48)], 'bamboo')
    elif item == 'herb':
        for column in (-1, 0, 1):
            kit.tube([(0, depth, .028), (column*.21, depth, .42)], .033, 'ql_bamboo', segs_lo=4)
            vessel([(.035, .35), (.106, .46), (.029, .65-abs(column)*.083)], 'pine', column*.21, 4)
        vessel([(.11, .112), (.11, .2)], 'sack', sides=5)
    elif item == 'ingot':
        block(0, .1, (.56, .31, .2), 'iron')
        block(0, .21, (.44, .25, .034), 'stone')
    elif item == 'bait':
        block(0,.046,(.54,.32,.092),'wood_dark')
        for east in (-.16,0,.16):
            vessel([(.071,.09),(.084,.17),(.032,.207)],'cinnabar',east,5)
    elif item == 'soup':
        vessel([(.134,0),(.211,.17),(.214,.21)],'plaster',sides=8)
        vessel([(.182,.21),(.18,.222)],'wheat')
        for side in (-1,1):
            block(.244*side,.174,(.129,.095,.064),'wood_light')
    elif item == 'meal':
        vessel([(.11, 0), (.21, .22)], 'plaster')
        vessel([(.19, .22), (.08,.35)], 'sack')
        block(0, .35, (.13, .055, .04), 'pine', .46)
    elif item == 'talisman':
        block(0, .045, (.64, .31, .09), 'wheat')
        for east in (-.12, 0, .12):
            block(east, .1, (.034, .18, .02), 'cinnabar', .54)
    elif item == 'steel_sword':
        kit.tube([(-.29,depth,.079),(.411,depth,.079),(.621,depth,.079)],[.079,.071,.006],'ql_iron',4,4)
        block(-.31,.086,(.115,.456,.17),'gold')
        block(-.48,.069,(.24,.096,.133),'wood_dark')
        vessel([(.074,0),(.053,.155)],'jade',-.61,5)
    elif item == 'wood_sword':
        block(.105, .062, (.89, .17, .115), 'wood_light')
        block(-.32, .08, (.08, .37, .16), 'gold')
        block(-.47, .06, (.22, .095, .12), 'wood_dark')
        block(-.58, .07, (.055, .144, .14), 'gold')
    elif item == 'armor':
        vessel([(.217,0),(.224,.186),(.122,.335)],'iron',sides=8)
        for side in (-1,1):
            vessel([(.128,0),(.161,.162),(.093,.24)],'tile',.269*side,6)
        vessel([(.127,.32),(.13,.363)],'gold',sides=6)
    elif item == 'coat':
        block(0, .116, (.54, .4, .232), 'quilt')
        for side in (-1, 1):
            block(side*.31, .14, (.13, .32, .22), 'sack')
            block(side*.079, .247, (.056, .35, .03), 'wood_dark', side*.47)
    elif item == 'bell':
        vessel([(.206, 0), (.156, .077), (.132, .32), (.064, .395)], 'gold')
        vessel([(.071, .395), (.056, .515)], 'wood_dark')

from math import tau
from recipes.ct_botany import grow, blade

BARK, WOOD, LEAF, MOSS, LIGHT, MILK, RED, BLUE, JADE, OCHRE, INK = (
    'ql_'+tone for tone in 'wood_dark wood pine bamboo grass plaster cinnabar water jade wheat iron'.split())
BASE = (0, 0, 0)


def stem(kit, points, radii, color, sides=6):
    kit.tube(points, radii, color, sides, sides, subdiv_hi=1)


def mass(kit, point, radius, height, color, seed=0, aspect=1):
    kit.pine_pad(point, radius, radius*aspect, height, color, seed, 7, .001)


def bloom(kit, point, reach, colors, count=7):
    for tier in range(2):
        for index in range(count-tier):
            angle = index*tau/(count-tier)+tier*.47
            blade(kit, point, angle, reach*(1-.38*tier), reach*(.27+.39*tier),
                  reach*.235, colors[(index+tier)%len(colors)])
    mass(kit, grow(point, 0, 0, reach*.38), reach*.28, reach*.38, OCHRE)


def tree(kit, name, height, spread, bark, colors):
    kit.begin(name)
    width = height*.062
    knee = (-width*.55, .04, height*.28)
    fork = (width*.31, -.05, height*.53)
    crown = (-.08, .04, height*.81)
    stem(kit, [BASE,(0,0,.21),knee,fork,crown,(.07,0,height)],
         [width*1.62,width*1.22,width,width*.82,width*.47,.034], bark, 10)
    for index in range(6):
        yaw = index*2.4
        toe = grow(BASE, yaw, width*2.75, .038)
        stem(kit, [(0,0,width*1.8),grow(BASE,yaw,width*1.45,.18),toe],
             [width*.63,width*.47,.025],bark)
    for index in range(10):
        yaw = index*2.4+height
        start = fork if index < 6 else crown
        span = spread*(.82+.15*(index%2))*(1 if index<6 else .55 if index<9 else .14)
        level = height*(.54+.049*index)
        bend = grow(start,yaw-.31,span*.57,level-start[2]-.22)
        end = grow((0,0,level),yaw,span,.04)
        stem(kit,[start,bend,end],[width*.52,width*.32,.033],bark)
        sprig = grow(bend,yaw+1.08,.32,.52)
        stem(kit,[bend,sprig,grow(sprig,yaw+.62,.13,.13)],[.055,.031,.008],bark,5)
        if not colors:
            spike = grow(end,yaw-.36,.2,.34+index%3*.11)
            stem(kit,[end,spike,grow(spike,yaw+.4,.14,.11)],[.049,.024,.008],bark,5)
            if name == 'bone':
                blade(kit,spike,yaw+2,.17,.3,.082,RED)
                mass(kit,end,.12,.19,INK,index)
            continue
        radius = min(.55,1.44-span)*(.84+.08*(index%3))
        mass(kit,end,radius,radius*.68,colors[index%len(colors)],index,.88)
        mass(kit,grow(end,yaw+2.1,radius*.52,.12),radius*.72,radius*.58,colors[-1],index+7)
        for tip in range(3):
            direction = yaw+tip*1.91
            point = grow(end,direction,radius*.65,radius*.34)
            if name in ('huo','peach'):
                mass(kit,point,.122 if name=='huo' else .095,.2 if name=='huo' else .14,RED if name=='huo' or tip==0 else MILK,tip)
            elif name in ('jade','jin'):
                blade(kit,point,direction,.21,.39 if name=='jin' else .23,.12,MILK if name=='jin' else BLUE)
            elif name in ('lingshu','zixiao'):
                drop = grow(point,direction,.08,-.5-.11*((index+tip)%4))
                stem(kit,[point,drop],[.028,.012],LEAF,4)
                mass(kit,drop,.063,.15,BLUE if name=='lingshu' else OCHRE,tip)
            else:
                mass(kit,point,.19,.14,LIGHT if tip==1 else OCHRE,tip)

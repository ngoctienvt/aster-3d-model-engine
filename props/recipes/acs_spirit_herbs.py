from recipes.acs_grove import *

NAME = 'acs_spirit_herbs'
TEXTURE = 1024
INK_MODE = True
FOOTPRINT = (1, 1)
MAX_EAVE_OVERHANG = 0
CAGE = .009


def build(kit):
    for name in ('ginseng','lingzhi','mint','magic_herb','warm_herb','lotus','ice_flower','cotton','mushroom'):
        kit.begin(name)
        if name in ('lingzhi','mushroom'):
            for index in range(3):
                base = grow(BASE,index*2.4,.25,0)
                cap = grow(base,index*2.4,.045,.27+.14*index)
                stem(kit,[base,grow(base,0,0,.12),cap],[.12,.066,.084],MILK if name=='mushroom' else WOOD)
                mass(kit,cap,.35,.095,MILK,index,.8)
                mass(kit,grow(cap,0,0,.045),.321,.11 if name=='lingzhi' else .29,RED if name=='lingzhi' else WOOD,index,.8)
                if name=='lingzhi': mass(kit,grow(cap,0,0,.139),.2,.048,BARK,index,.75)
            continue
        if name=='lotus':
            for index in range(3): mass(kit,grow(BASE,index*2.4,.26,0),.395,.093,LEAF,index)
        if name=='ginseng':
            for side in [-1,1]: stem(kit,[(side*.21,0,.022),(side*.09,0,.22),(0,0,.41)],[.021,.117,.065],'ql_sack')
        for index in range(1 if name in ('lotus','ice_flower','ginseng') else 3):
            yaw = index*2.4
            tip = grow(BASE,yaw,.26 if index else 0,.72-.11*index if name!='lotus' else .33)
            stem(kit,[BASE,(0,0,.08),tip],[.043,.037,.023],MOSS)
            if name!='lotus':
                for tier in range(6):
                    origin = tip*(.16+tier*.127 if name!='ginseng' else .56+.04*tier)
                    blade(kit,origin,yaw+tier*2.4,.39 if name!='ginseng' else .51,.12,.109,LEAF if tier%2 else LIGHT)
            if name=='cotton':
                for bud in range(4): kit.pine_pad(grow(tip,bud*2.4,.094,.065*(bud%2)),.138,.138,.206,MILK,4,8,.001)
            elif name=='ginseng':
                for bud in range(7): mass(kit,grow(tip,bud*2.4,.113,.08*(bud%2)),.081,.13,RED,bud)
            elif name!='mint':
                reach, colors = {'lotus':(.52,[MILK,RED,MILK]),'ice_flower':(.47,[BLUE,MILK]),'magic_herb':(.28,[JADE,BLUE]),'warm_herb':(.26,[RED,OCHRE])}[name]
                bloom(kit,tip,reach,colors,6)

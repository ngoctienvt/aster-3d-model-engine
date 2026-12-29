from recipes.acs_grove import *
from math import sin, cos
from recipes.ct_botany import folded_leaf, curved_blade
import bmesh

NAME = 'acs_spirit_herbs'
TEXTURE = 1024
INK_MODE = True
FOOTPRINT = (1, 1)
MAX_EAVE_OVERHANG = 0
CAGE = .009


def lotus_pad(kit, center, index):
    mesh = bmesh.new()
    middle = mesh.verts.new(grow(center,0,0,.018))
    underside = mesh.verts.new(center)
    rim = []
    for sector in range(24):
        angle = index+sector*tau/24
        radius = .104 if sector==0 else .342+.028*sin(3*angle)
        rim.append(mesh.verts.new(grow(center,angle,radius,.054+.026*cos(4*angle))))
    for sector, point in enumerate(rim):
        mesh.faces.new((middle,rim[sector-1],point))
        mesh.faces.new((underside,point,rim[sector-1]))
    kit._finish(mesh,LEAF)


def build(kit):
    for name in ('ginseng','lingzhi','mint','magic_herb','warm_herb','lotus','ice_flower','cotton','mushroom'):
        kit.begin(name)
        if name in ('lingzhi','mushroom'):
            for index in range(3):
                base = grow(BASE,index*2.4,.23,0)
                cap = grow(base,index*2.4,.045,.215+.163*index)
                stem(kit,[base,grow(base,0,0,.12),cap],[.12,.066,.084],MILK if name=='mushroom' else WOOD)
                mass(kit,cap,.35,.095,MILK,index,.8)
                mass(kit,grow(cap,0,0,.045),.306,.134 if name=='lingzhi' else .29,RED if name=='lingzhi' else WOOD,index,.8)
                if name=='lingzhi': mass(kit,grow(cap,0,0,.139),.2,.048,BARK,index,.75)
            continue
        if name=='lotus':
            for index in range(3):
                center = grow(BASE,index*2.4,.28,.023+index*.017)
                lotus_pad(kit,center,index)
                for rib in range(6):
                    start = grow(center,0,0,.02)
                    stem(kit,[start,grow(start,index+(rib+.5)*tau/6,.263,.031+.019*cos((rib+.5)*tau/6*4+4*index))],[.009,.002],LIGHT,3)
        if name=='ginseng':
            for side in [-1,1]: stem(kit,[(side*.21,0,.022),(side*.09,0,.22),(0,0,.41)],[.021,.117,.065],'ql_sack')
        for index in range(1 if name in ('lotus','ice_flower','ginseng') else 3):
            yaw = index*2.4
            tip = grow(BASE,yaw,.26 if index else 0,.72-.11*index if name!='lotus' else .33)
            stem(kit,[BASE,(0,0,.08),tip],[.043,.037,.023],MOSS)
            if name!='lotus':
                for tier in range(6):
                    origin = tip*(.14+tier*.134 if name!='ginseng' else .56+.04*tier)
                    folded_leaf(kit,origin,yaw+tier*2.4,.38 if name!='ginseng' else .53,.075+.058*(tier%3),.115,LEAF if tier%2 else LIGHT)
            if name=='cotton':
                for bud in range(4): kit.pine_pad(grow(tip,bud*2.4,.094,.065*(bud%2)),.138,.138,.206,MILK,4,8,.001)
            elif name=='ginseng':
                for bud in range(7): mass(kit,grow(tip,bud*2.4,.113,.08*(bud%2)),.081,.13,RED,bud)
            elif name=='lotus':
                for layer, count in enumerate((8,6,5)):
                    for petal in range(count):
                        yaw = petal*tau/count+layer*.47
                        curved_blade(kit,grow(tip,yaw,.026,.024*layer),yaw,.49-.137*layer,
                                     .108+.104*layer+.025*sin(3*yaw),.178-.029*layer,MILK,True)
                mass(kit,grow(tip,0,0,.27),.104,.14,OCHRE)
            elif name!='mint':
                reach, colors = {'lotus':(.52,[MILK,RED,MILK]),'ice_flower':(.47,[BLUE,MILK]),'magic_herb':(.28,[JADE,BLUE]),'warm_herb':(.26,[RED,OCHRE])}[name]
                for layer in range(2):
                    for petal in range(6-layer):
                        folded_leaf(kit,tip,petal*tau/(6-layer)+layer*.46,reach*(1-.38*layer),
                                    reach*(.36+.38*layer),reach*.292,colors[(layer+petal)%len(colors)])
                mass(kit,grow(tip,0,0,reach*.41),reach*.24,reach*.38,OCHRE)

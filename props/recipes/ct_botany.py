from math import sin, cos, tau
from mathutils import Vector


def grow(base, angle, length, rise):
    return Vector(base)+Vector((length*cos(angle), length*sin(angle), rise))


def blade(kit, base, angle, length, rise, width, color):
    bend = grow(base, angle, length*.52, rise*.76+.18*length)
    tip = grow(base, angle+.10, length, rise)
    kit.tube([base,bend,tip],[.014,width,.006],color,3,3,subdiv_hi=1)


def herbs(kit, kind):
    wild = kind == 'ct_wild_herb'
    orchid = kind == 'ct_orchid_crop'
    for stage, alias in enumerate('abc' if wild else ('sprout','young','ripe','withered')):
        kit.begin(alias)
        scale = .84 if wild else [.38,.76,1,.83][stage]
        for plant in range(2+stage if wild else 3):
            angle = plant*2.39+stage*.81
            base = grow((0,0,.01),angle,.25,0)
            for index in range(5 if wild else 6 if stage else 3):
                reach = scale*(.29+.057*(index%3))
                height = scale*(.39 if orchid else .23)+.056*(index%2)
                color = 'ql_soil' if stage==3 else 'ql_pine' if index%2 else 'ql_bamboo'
                blade(kit,base,angle+index*2.4,reach,.056 if stage==3 else height,
                      scale*(.067 if orchid else .112),color)
            if (wild and not plant) or (not wild and stage==2):
                tip = grow(base,angle,.102,.69 if orchid else .43)
                kit.tube([base,tip],[.028,.022],'ql_bamboo',4,4)
                for petal in range(5):
                    blade(kit,tip,angle+petal*tau/5,.18 if orchid else .137,.066,
                          .082 if orchid else .072,'ql_plaster' if orchid or wild else 'ql_cinnabar')
                kit.tube([tip,grow(tip,0,0,.11)],[.057,.027],'ql_wheat',5,5)

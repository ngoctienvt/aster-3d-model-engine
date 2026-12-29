from math import sin, cos, tau
from mathutils import Vector


def grow(base, angle, length, rise):
    return Vector(base)+Vector((length*cos(angle), length*sin(angle), rise))


def blade(kit, base, angle, length, rise, width, color):
    bend = grow(base, angle, length*.52, rise*.81+.22*length)
    tip = grow(base, angle+.16, length, rise)
    kit.tube([base,bend,tip],[.014,width,.006],color,3,3,subdiv_hi=1)


def folded_leaf(kit, base, angle, length, rise, width, color):
    import bmesh
    mesh = bmesh.new()
    start = mesh.verts.new(base)
    end = mesh.verts.new(grow(base,angle+.13,length,rise))
    spine = []
    flower = color in ('ql_iris','ql_orchid','ql_plaster','ql_cinnabar')
    profile = ((.33,.56,.12),(.81,1,.63)) if flower else ((.26,.86,.54),(.62,.72,.92))
    for fraction, breadth, lift in profile:
        mid = grow(base,angle,length*fraction,rise*lift+length*(-.13 if flower else .32))
        normal = Vector((-sin(angle),cos(angle),0))
        spine.append([mesh.verts.new(mid+normal*width*breadth*side*(1 if flower else .59)+Vector((0,0,width*depth)))
                      for side,depth in ((1,.09 if flower else 0),(0,-.12 if flower else .13),(-1,0))])
    inner, outer = spine
    for index in range(3):
        prev = index-1
        mesh.faces.new((start,inner[index],inner[prev]))
        mesh.faces.new((inner[prev],inner[index],outer[index],outer[prev]))
        mesh.faces.new((outer[prev],outer[index],end))
    bmesh.ops.recalc_face_normals(mesh,faces=list(mesh.faces))
    kit._finish(mesh,color)


def herbs(kit, kind):
    wild = kind == 'ct_wild_herb'
    orchid = kind == 'ct_orchid_crop'
    for stage, alias in enumerate('abc' if wild else ('sprout','young','ripe','withered')):
        kit.begin(alias)
        scale = .84 if wild else [.38,.76,1,.83][stage]
        for plant in range(2+stage if wild else 3):
            angle = plant*2.39+stage*.81
            base = grow((0,0,.01),angle,.25,0)
            for index in range(4 if wild else 8 if stage else 4):
                reach = scale*(.32+.061*(index%3))
                height = scale*(.49 if orchid else .37 if wild else .26)+.112*(index%3)-.049*plant
                color = 'ql_soil' if stage==3 else 'ql_pine' if index%2 else 'ql_bamboo'
                folded_leaf(kit,base,angle+index*2.4,reach,.056 if stage==3 else height,
                      scale*(.065 if orchid else .061 if wild else .143),color)
            if (wild and plant<2) or (not wild and stage==2):
                tip = grow(base,angle,.102,.88-.14*plant if orchid else .63-.09*plant)
                kit.tube([base,tip],[.028,.022],'ql_bamboo',4,4)
                for petal in range(5 if orchid else 4):
                    folded_leaf(kit,tip,angle+petal*tau/(5 if orchid else 4),.18 if orchid else .146,.043+.147*(petal%2),
                          .119 if orchid else .072,'ql_orchid' if orchid else 'ql_iris' if wild else 'ql_cinnabar')
                if orchid:
                    folded_leaf(kit,tip,angle,.149,-.021,.082,'ql_plaster')
                kit.tube([tip,grow(tip,0,0,.093)],[.043,.016],'ql_wheat',3,3)

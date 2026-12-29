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
    if color == 'ql_grass':
        profile = ((.36,.77,.57),(.83,1,.94))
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


def curved_blade(kit, base, angle, reach, rise, width, tone, flower=False):
    import bmesh
    mesh = bmesh.new()
    side = Vector((-sin(angle),cos(angle),0))
    up = Vector((0,0,1))
    start = mesh.verts.new(base)
    end = mesh.verts.new(grow(base,angle,reach,rise))
    profile = ((.28,.57),(.64,1),(.91,.64)) if flower else ((.32,.87),(.72,.79))
    sections = 6 if flower else 4
    rings = []
    for fraction, span in profile:
        bend = (-.32 if flower else .59)*reach
        mid = grow(base,angle,reach*fraction,rise*fraction+bend*fraction*(1-fraction))
        tangent = Vector((reach*cos(angle),reach*sin(angle),rise+bend*(1-2*fraction)))
        normal = tangent.cross(side).normalized()
        ring = []
        for index in range(sections):
            theta = tau*index/sections
            depth = .22*sin(theta)+(.23 if flower else -.12)*cos(theta)**2
            ring.append(mesh.verts.new(mid+width*span*(side*cos(theta)+normal*depth)))
        for index in range(sections):
            if rings:
                mesh.faces.new((rings[-1][index-1],rings[-1][index],ring[index],ring[index-1]))
            else:
                mesh.faces.new((start,ring[index],ring[index-1]))
        rings.append(ring)
    for index in range(sections):
        mesh.faces.new((rings[-1][index-1],rings[-1][index],end))
    kit._finish(mesh,tone)


def herbs(kit, kind):
    wild = kind == 'ct_wild_herb'
    orchid = kind == 'ct_orchid_crop'
    for stage, alias in enumerate('abc' if wild else ('sprout','young','ripe','withered')):
        kit.begin(alias)
        if wild and alias == 'c':
            for plant in range(3):
                yaw = plant*tau/3+.37
                origin = grow((0,0,0),yaw,.194,0)
                for leaf in range(8):
                    tier = leaf%3
                    curved_blade(kit,origin,yaw+leaf*2.4,.42-.125*tier,
                                 .16+.208*tier+.043*cos(leaf+plant),.114-.012*tier,
                                 ('ql_bamboo' if leaf%2 else 'ql_pine','ql_bamboo','ql_grass')[tier])
            continue
        scale = .84 if wild else [.38,.76,1,.83][stage]
        for plant in range(2+stage if wild else 3):
            angle = plant*2.39+stage*.81
            base = grow((0,0,.01),angle,.25,0)
            for index in range(4 if wild else 8 if stage else 4):
                reach = scale*(.32+.061*(index%3)) if not wild else .24+.045*(index%3)
                height = scale*(.49 if orchid else .18 if wild else .26)+.112*(index%3)-.049*plant
                color = 'ql_soil' if stage==3 else 'ql_pine' if index%2 else 'ql_bamboo'
                folded_leaf(kit,base,angle+index*2.4,reach,.056 if stage==3 else height,
                      scale*(.065 if orchid else .061 if wild else .143),color)
            if wild:
                for leaf in range(3):
                    folded_leaf(kit,base,angle+leaf*tau/3,.29,.095,.117,'ql_grass' if leaf != 1 else 'ql_bamboo')
            elif stage==2:
                tip = grow(base,angle,.102,.88-.14*plant if orchid else .63-.09*plant)
                kit.tube([base,tip],[.028,.022],'ql_bamboo',4,4)
                if orchid:
                    for tier in range(3):
                        origin = base.lerp(tip,1-.155*tier)
                        for petal in range(3):
                            folded_leaf(kit,origin,angle+petal*tau/3+tier*1.3,.142-.018*(2-tier),
                                        .086+.042*(petal%2),.087,'ql_orchid' if petal else 'ql_iris')
                    folded_leaf(kit,tip,angle,.088,.075,.046,'ql_plaster')
                else:
                    for tier in range(3):
                        origin = base.lerp(tip,.48+.16*tier)
                        folded_leaf(kit,origin,angle+tier*2.4,.195,.105,.084,'ql_pine' if tier%2 else 'ql_bamboo')
                    for berry in range(3):
                        end = grow(tip,angle+berry*tau/3,.058,.056+.025*(berry%2))
                        kit.tube([tip,end],[.039,.026],'ql_bud',4,3)

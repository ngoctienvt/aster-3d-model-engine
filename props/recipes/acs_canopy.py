from math import tau, cos, sin
from mathutils import Vector
from nature_kit import cards
from recipes.ct_botany import grow
from recipes.acs_grove import BARK, WOOD, MOSS, MILK, JADE, RED, BLUE, OCHRE, LEAF


def bud(kit, point, size, tone, stretch=1):
    kit.lathe([(0,-size*stretch),(.85*size,-.51*size*stretch),(size,.13*size*stretch),(.62*size,.8*size*stretch),(0,size*stretch)],tone,12,6,center=point)


def frond(kit, base, angle, reach, rise, width, tone):
    path = [grow(base,angle+.14*step,reach*step,rise*step+reach*.76*step*(1-step)) for step in (0,.29,.67,1)]
    obj = kit.tube(path,[.014,width*.73,width,.008],tone,10,8,subdiv_hi=1)
    normal = Vector((-rise*cos(angle),-rise*sin(angle),reach)).normalized()
    side = Vector((-sin(angle),cos(angle),0))
    segments = 10 if kit.hi else 8
    for vert in obj.data.vertices:
        ring, slot = divmod(vert.index,segments)
        theta = tau*slot/segments
        span = (.014,width*.73,width,.008)[ring]
        vert.co = path[ring]+span*(side*cos(theta)+normal*(.19*sin(theta)+.38*cos(theta)**2))
    if kit.hi:
        kit.tube([point+normal*offset for point,offset in zip(path,[.006,width*.17,width*.23,.003])],.006,MILK,4,3)


def petal_leaf(kit, base, angle, reach, rise, width, tone, lotus=False):
    side = Vector((-sin(angle),cos(angle),0))
    steps = (0,.15,.34,.55,.73,.89,1)
    spans = (.09,.49,.85,1,.91,.57,.095) if lotus else (.09,.48,.92,1,.65,.29,.085)
    path = [grow(base,angle+.12*step,reach*step,rise*step+reach*step*(1-step)*(-.61 if lotus else 1.42)) for step in steps]
    obj = kit.tube(path,[width*span for span in spans],tone,10,6,subdiv_hi=1)
    segments = 10 if kit.hi else 6
    for vert in obj.data.vertices:
        ring, slot = divmod(vert.index,segments)
        normal = (path[min(6,ring+1)]-path[max(0,ring-1)]).cross(side).normalized()
        theta = tau*slot/segments
        vert.co = path[ring]+width*spans[ring]*(side*cos(theta)+normal*(.17*sin(theta)+(.35 if lotus else .18)*cos(theta)**2))


def crown(kit, alias, height, tone, species, bends, tiers):
    kit.begin(alias)
    tone = {'ql_wood':'ql_bark', 'ql_wood_dark':'ql_bark_ink'}.get(tone,tone)
    axis = Vector((.707,.707,0))
    up = Vector((0,0,1))
    spine = [axis*bend+up*height*level for bend,level in zip(bends,(0,.12,.31,.49,.67,.84,1))]
    girth = (.057 if alias == 'peach' else .073)*height
    sizes = [girth*factor for factor in (1.48,1,.77,.62,.47,.29,.074)]
    points, radii = spine, sizes
    if alias == 'peach':
        points, radii = [spine[0]], [sizes[0]]
        for joint in range(6):
            for weight in (.24,.76):
                points.append(spine[joint].lerp(spine[joint+1],weight))
                radii.append(sizes[joint]*(1-weight)+sizes[joint+1]*weight)
        points.append(spine[-1])
        radii.append(sizes[-1])
    trunk = kit.tube(points,radii,tone,14,9,subdiv_hi=1)
    for vert in trunk.data.vertices:
        if vert.co.z < .09: vert.co.z = 0
    for index in range(7):
        yaw = index*2.4
        toe = grow(spine[0],yaw,.45+.055*(index%4),.036)
        if alias in ('peach','huo'):
            toe = grow(spine[0],yaw+.22,.36+.09*(index*3%4),.023)
            if alias == 'peach':
                toe = grow(spine[0],yaw+.22,.35+.032*(index%4),.023)
            kit.tube([spine[1],grow(spine[0],yaw,.18,.17),grow(spine[0],yaw+.12,.31,.075),toe],[girth*.73,.13,.067,.015],tone,9,6,subdiv_hi=1)
        else: kit.tube([spine[1],grow(spine[0],yaw,.29,.115),toe],[girth*.62,.093,.033],tone,8,5)
        if kit.hi:
            kit.tube([grow(point,yaw,radius*.96,.012) for point,radius in zip(spine,sizes)],.012,BARK if tone!=BARK else WOOD,4,3)
    clusters = []
    for index,(joint,across,level,radius) in enumerate(tiers):
        yaw = .785+(0 if across>0 else tau/2)+(.34,-.37,.05,-.63,.52)[index%5]
        origin = spine[joint]
        tip = grow((0,0,height*level),yaw,abs(across),0)
        elbow = origin.lerp(tip,.55)-up*height*.055
        kit.tube([origin,elbow,tip],[sizes[joint]*.72,.067,.024],tone,9,6,subdiv_hi=1)
        if alias in ('jade','zixiao'):
            inward = axis * (1 if across > 0 else -1)
            for step, scale in ((-.28,.79),(.12,1.04),(.54,.94),(.91,.74)):
                pad = tip-inward*step+up*(.11+.065*sin(index+step*4))
                if alias == 'jade':
                    pad = tip - inward*step*.41 + up*(.17+.72*(step+.28))
                    scale *= .93-.38*(step+.28)
                else:
                    pad += inward*.12 - up*.14
                    scale *= .86
                clusters.append((pad,radius*scale,12))
        elif alias=='peach': clusters.append((tip,radius*.68,9))
        elif species is not None: clusters.append((tip,radius,15 if alias in ('huo','peach') else 19))
        for side in (-1,1):
            branch = elbow.lerp(tip,.48)
            end = grow(branch,yaw+side*1.35,.28+.07*(index%3),.18 if species is not None else .39)
            hook = grow(end,yaw+side*.83,.17,.13 if alias!='bone' else .36)
            kit.tube([elbow,branch,end,hook],[.052,.043,.025,.007],tone,7,4,subdiv_hi=1)
            if species is None:
                spur = grow(end,yaw+2,.14,.19)
                kit.tube([end,spur],[.029,.005],tone,6,4)
                if alias=='bone': bud(kit,branch,.068,RED)
                continue
            if alias in ('jade','zixiao'):
                clusters.append((hook-up*.105,radius*(.69 if side<0 else .81),9))
            elif alias=='peach': clusters.append((hook,radius*.39,5))
            else: clusters.append((hook,radius*.69,10))
            if alias in ('huo','peach'):
                fruit = grow(tip,yaw+side*1.22,.36,-.34)
                kit.tube([tip,fruit],[.016,.008],BARK,4,3)
                bud(kit,fruit,.135 if alias=='huo' else .092,RED if alias=='huo' else MILK)
                if alias=='peach':
                    flower = grow(hook,yaw+side,.14,.19)
                    kit.tube([hook,flower],[.018,.008],BARK,5,4)
                    clusters.append((flower,.84,0))
                    clusters.append((end+up*.12,.72,0))
                    clusters.append((branch+up*.15,.64,0))
                    clusters.append((grow(flower,yaw+side*1.1,.28,-.14),.56,0))
            if alias == 'jade':
                frond(kit,hook,yaw+side,.13,.21,.106,JADE)
            if alias in ('lingshu','zixiao'):
                drop = grow(hook,yaw,.055,-.5-.16*(index%3))
                kit.tube([hook,drop],[.023,.009],LEAF,5,4)
                bud(kit,drop,.078,BLUE if alias=='lingshu' else OCHRE,1.67)
    if clusters:
        if alias in ('jade','zixiao'):
            for shift in ((-.22,0,.22) if alias == 'jade' else (-.43,0,.37)):
                clusters.append((spine[-1]+axis*shift+up*((.8-abs(shift)*2.6) if alias=='jade' else -abs(shift)*.28),.62-abs(shift)*.36,11))
        elif alias == 'peach': clusters.append((spine[-1],tiers[-1][-1]*.73,9))
        else: clusters.append((spine[-1],tiers[-1][-1],20))
        cards(kit,alias,species,clusters,len(tiers)+int(height*11),limit=1.49)

import os
from pathlib import Path
from math import cos, sin
from random import Random

from mathutils import Vector


def prepare_export(low, join):
    for alias in list(low):
        if not alias.endswith('_sprays'):
            continue
        name = alias.removesuffix('_sprays')
        foliage = low.pop(alias)
        material = foliage.data.materials[0]
        graph = material.node_tree
        shader = next(node for node in graph.nodes if node.type == 'BSDF_PRINCIPLED')
        threshold = graph.nodes.new('ShaderNodeMath')
        threshold.operation = 'GREATER_THAN'
        threshold.inputs[1].default_value = .36
        graph.links.new(shader.inputs['Alpha'].links[0].from_socket, threshold.inputs[0])
        graph.links.new(threshold.outputs[0], shader.inputs['Alpha'])
        low[name] = join([low[name], foliage], name)
    for obj in low.values():
        mesh = obj.data
        wind = mesh.color_attributes.new(name='Wind', type='BYTE_COLOR', domain='POINT')
        for vertex in mesh.vertices:
            weight = min(1, max(0, (vertex.co.z-.32)/2.15))**1.4
            wind.data[vertex.index].color = (1, 1, 1-.25*weight, 1)
    return dict(export_vertex_color='ACTIVE')


def cards(kit, alias, species, clusters, seed, limit=.745):
    folder = Path(os.environ.get('PROP_OUT', Path(__file__).parent/'out'))
    atlas = folder/'sprays.png'
    if not atlas.is_file():
        raise FileNotFoundError('Run nature_atlas.render(PROP_OUT) before building trees')
    kit.begin(alias+'_sprays', direct_tex=str(atlas), alpha=True, cull=False)
    rng = Random(seed)
    if alias == 'huo':
        species = 3
    for center, radius, count in clusters:
        if species == 1 and alias in ('a','b','c') and count == 0:
            tip, heading = center
            for offset, slope in ((-.64,.72),(.06,1.01),(.76,.55)):
                yaw = heading+offset
                pos = Vector(tip)+Vector((cos(yaw)*cos(slope),sin(yaw)*cos(slope),-sin(slope)))*radius*.41
                card = kit.leaf_card(pos,radius,radius*.86,(.75,.25,1,.5),'spray',yaw=yaw,roll=slope,
                                     arch=.042,droop=.014,normal_center=tip)
                for vertex in card.data.vertices:
                    for axis in (0,1):
                        value = vertex.co[axis]
                        if abs(value) > .6:
                            vertex.co[axis] = (.6+.14*(1-.5**((abs(value)-.6)*10)))*(1 if value>0 else -1)
            continue
        if alias == 'peach' and count == 0:
            center = Vector(center)
            for axis in (0,1):
                bound = limit-radius*.74
                center[axis] = max(-bound,min(bound,center[axis]))
            for angle in (center.z*3,center.z*3+1.67):
                kit.leaf_card(center, radius, radius, (.75,.75,1,1), 'spray', yaw=angle,
                              pitch=.18 if angle == center.z*3 else -.69, arch=.024, droop=.016, normal_center=Vector(center)-Vector((0,0,.2)))
            continue
        count = max(2, round(count*.76))
        for index in range(count):
            angle = index*2.4+seed
            spread = radius*(index/count)**.5*(.25 if species == 1 else .47)
            pos = Vector(center)+Vector((cos(angle)*spread, sin(angle)*spread, radius*(.12-.22*index/count)))
            column = (1, 0, 2, 0, 1, 2, 1, 0)[index%8]
            pos.z += radius * (-.17, 0, .15)[column]
            if species == 2 and alias in ('a','b') and (column == 0 or index%3 == 0):
                column = 3
            rect = (column/4, species/4, (column+1)/4, (species+1)/4)
            width = radius*rng.uniform(1.03,1.24)
            tilt = (.24, .86, .52, .63)[species]
            if species == 0:
                width *= 1.18
                pos.z -= radius*.04
            card = kit.leaf_card(pos, width, width, rect, 'spray', yaw=angle, pitch=rng.uniform(-tilt,tilt),
                                 roll=rng.uniform(-tilt,tilt), arch=radius*.11, droop=radius*.12, normal_center=center)
            for vertex in card.data.vertices:
                for axis in (0,1):
                    value = vertex.co[axis]
                    if abs(value) > limit-.075:
                        vertex.co[axis] = (limit-.075+.075*(1-.5**((abs(value)-limit+.075)*16)))*(1 if value > 0 else -1)


def tree(kit, alias, variant, autumn=False):
    kit.begin(alias)
    angle = (.785, 3.6, 1.04)[variant]
    lateral = Vector((cos(angle),sin(angle),0))
    depth = Vector((-sin(angle),cos(angle),0))
    height = ((1.38,1.55) if autumn else (1.55,1.32,1.84))[variant]
    def place(across, back, level):
        return lateral*across+depth*back+Vector((0,0,height*level))
    spine = [(0,0,0),(-.106,.01,.19),(-.177,.04,.35),(.04,.02,.51),(.24,.03,.68),(.11,0,.92)] if autumn else [(-.39,0,0),(-.42,.02,.18),(-.32,0,.36),(.045,.04,.51),(.16,0,.69),(.47,.03,.9)]
    joints = [place(*point) for point in spine]
    sizes = [.152,.111,.093,.072,.049,.019]
    path, radii = [joints[0]], [sizes[0]]
    for index in range(1,len(joints)-1):
        for neighbor in (index-1,index+1):
            path.append(joints[index].lerp(joints[neighbor],.26))
            radii.append(.74*sizes[index]+.26*sizes[neighbor])
    path.append(joints[-1])
    radii.append(sizes[-1])
    trunk = kit.tube(path,radii,'ql_bark',12,7,subdiv_hi=1)
    for vertex in trunk.data.vertices:
        if vertex.co.z < .065:
            vertex.co.z = 0
    for index, yaw in enumerate((.36,2.74,4.24)):
        ray = Vector((cos(yaw),sin(yaw),0))
        kit.tube([path[0].lerp(path[1],.52),path[0]+ray*.13+Vector((0,0,.07)),path[0]+ray*(.23+.032*index)+Vector((0,0,.025))],[.085,.061,.024],'ql_bark',7,4)
        if kit.hi:
            kit.tube([point+ray*size*.98 for point,size in zip(path,radii)],.009,'ql_bark_ink',4,3)
    if not autumn and kit.hi:
        for side in (-1,1):
            for offset in (-.52,0,.52):
                normal = depth*side*cos(offset)+lateral*sin(offset)
                kit.tube([point+normal*size*.93 for point,size in zip(path,radii)],[size*.1 for size in radii],'ql_iron',5,3)
    boughs = [(2,-.51,.08,.68),(2,-.29,-.26,.84),(3,.24,-.26,.77),(3,.52,.055,.78),(4,-.18,.24,.93),(4,.19,.18,.99)] if autumn else [(2,-.62,.06,.5),(3,.62,.09,.54),(3,.34,-.18,.59),(4,-.36,.11,.75),(4,-.02,.06,.77),(4,.48,.015,.91)]
    clusters = []
    for tier,(joint,across,back,level) in enumerate(boughs):
        tip = place(across,back,level)
        base = path[2*joint-1]
        elbow = base.lerp(tip,.59)-Vector((0,0,.082))
        if autumn:
            bend = base.lerp(elbow,.54) + depth*(.094 if tier%2 else -.094) - Vector((0,0,.065))
            kit.tube([base,bend,elbow,tip],[.063,.047,.032,.014],'ql_bark_ink',7,4)
        else:
            kit.tube([base,elbow,tip],[.055,.033,.014],'ql_bark_ink',7,4)
        fork = elbow.lerp(tip,.58) + depth*(.16 if tier%2 else -.16) + Vector((0,0,.06))
        kit.tube([elbow,fork],[.024,.007],'ql_bark_ink',5,3)
        clusters.append((tip,.365 if autumn else (.35,.37,.3,.42,.34,.44)[tier],6 if autumn else 11))
        clusters.append((fork,.295 if autumn else .26,2 if autumn else 5))
        if autumn:
            for side in ((-1,1) if tier in (0,3,4) else (1,)):
                offset = (.17,.10,-.11,.21,-.15,.12)[tier] * side
                lift = (.036,.071,-.02,-.06,.055,.013)[tier] + side*.034
                fruit = tip - lateral*across*.19 + lateral*side*.144 + depth*offset + Vector((0,0,lift-.084))
                kit.tube([tip,fruit+Vector((0,0,.042))],[.014,.008],'ql_bark_ink',4,3)
                berry = kit.lathe([(0,-.088),(.081,-.071),(.108,-.014),(.103,.041),(.068,.077),(0,.086)],'ql_kaki',16,5,center=fruit)
                for face in berry.data.polygons:
                    face.use_smooth = True
    cards(kit,alias,2 if autumn else 0,clusters,variant+13)

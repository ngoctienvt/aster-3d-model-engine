from math import sin, cos

NAME = 'ct_border'
TEXTURE = 512
INK_MODE = True
SMOOTH_NORMALS = True
CAGE = 0.008
AO_DISTANCE = .32
AO_STRENGTH = .39
FOOTPRINT = (6, 4)
MAX_EAVE_OVERHANG = 0


def build(kit):
    kit.begin('border')
    for index in range(13):
        along = (index-6)*.548
        height = .47+.33*(1+sin(index*1.31))+.19*cos(index*2.4)
        kit.crag((along,.83+.28*cos(index*2),0),(1.52,.96+.62*height,height),
                 'ql_river_crag' if index%3 else 'ql_stone_dark',sides=7,tiers=4,
                 lean=(.26*sin(index),.11),tilt_top=.57,seed=index+7,wobble=.002)
        kit.crag((along,1.62,0),(1.47,1.27,height+.27),'ql_stone_dark',sides=6,tiers=3,seed=index,wobble=.002)
    for index, (along,height,span) in enumerate([(-3.1,1.74,.76),(-2.17,2.46,1.12),(-.73,1.28,.68),(.66,2.13,1.23),(1.65,1.41,.74),(2.85,2.35,1.01)]):
        root = (along,1.55,.13)
        elbow = (along-.28,1.42,height*.64)
        kit.tube([root,elbow,(along+.14,1.59,height)],[.158,.102,.04],'ql_wood_dark',6,6)
        for tier in range(4):
            side = (-1)**tier
            east = along+side*span*(.62-.153*tier)
            back = 1.53+.29*sin(tier*2+index)
            level = height*(.65+.12*tier)
            kit.tube([elbow,(east,back,level)],[.074,.029],'ql_wood_dark',4,4)
            for tuft in range(3):
                angle = tuft*2.4+index+tier
                kit.pine_pad((east+.36*span*cos(angle),back+.31*sin(angle),level+.084*tuft),
                             span*(.49+.12*cos(angle)),.41+.1*sin(angle),.145+.044*(tuft%2),
                             'ql_bamboo' if tuft==2 and tier%2 else 'ql_pine',index+tuft,7,.003)


def prepare_export(low, join):
    import bpy
    from math import pi

    bank = low['border']
    bank.data.color_attributes.new(name='Wash', type='FLOAT_COLOR', domain='POINT')
    for entry in bank.data.color_attributes['Wash'].data:
        entry.color = (1, 1, 1, 1)
    points, faces, colors = [], [], []
    left, right = -4.0534586906433105, 4.139151096343994
    for layer in range(3):
        for column in range(49):
            fraction = column / 48
            along = left + (right-left)*fraction
            phase = along*1.67 + layer*2.3
            height = .64 + layer*.38 + .14*sin(phase) + .08*sin(phase*.57)
            depth = .20 + .28*layer + .18*cos(phase*.77)
            width = (.31 + .12*sin(phase*1.38))*(.08 + .92*sin(pi*fraction)**.4)
            for row in range(7):
                across = (row-3)/3
                points.append((along, depth+width*across, height+width*across*.81))
                opacity = (.61-.085*layer)*(1-across**2)**2*sin(pi*fraction)**.6
                colors.append((.69,.88,.81,opacity*(.79+.21*cos(phase*2))))
                if column and row:
                    end = len(points)-1
                    faces.append((end-8,end-1,end,end-7))
    mesh = bpy.data.meshes.new('Wash')
    mesh.from_pydata(points, [], faces)
    wash = mesh.color_attributes.new(name='Wash', type='FLOAT_COLOR', domain='POINT')
    for entry, color in zip(wash.data, colors):
        entry.color = color
    material = bpy.data.materials.new('QingluMist')
    material.use_nodes = True
    shader = material.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (1, 1, 1, 1)
    shader.inputs['Alpha'].default_value = .91
    shader.inputs['Roughness'].default_value = 1
    material.surface_render_method = 'BLENDED'
    material.use_backface_culling = False
    mesh.materials.append(material)
    ribbon = bpy.data.objects.new('Wash', mesh)
    bpy.context.scene.collection.objects.link(ribbon)
    low['border'] = join([bank, ribbon], 'border')
    return dict(export_vertex_color='ACTIVE')

from math import cos, sin, pi
from random import Random
from pathlib import Path

import bpy
from mathutils import Vector


def petal(start, end, width, lift, cup, color, vein):
    axis = end-start
    side = Vector((-axis.y, axis.x, 0)).normalized()
    vertices, faces = [], []
    for row in range(9):
        fraction = row/8
        arc = sin(pi*fraction)
        mid = start + axis*fraction + Vector((0, 0, lift*arc))
        for offset in (-1, -.055, .055, 1):
            vertices.append(mid + side*offset*width*(.012+arc**.77) + Vector((0, 0, cup*abs(offset)*arc)))
        if row:
            for column in range(3):
                base = (row-1)*4+column
                faces.append((base, base+4, base+5, base+1))
    mesh = bpy.data.meshes.new('Blade')
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(color)
    mesh.materials.append(vein)
    for face in mesh.polygons:
        face.material_index = int(face.index%3 == 1)
    bpy.context.collection.objects.link(bpy.data.objects.new('Blade', mesh))


def pigment(code):
    material = bpy.data.materials.new(code)
    material.diffuse_color = [pow(int(code[index:index+2], 16)/255, 2.2) for index in (0, 2, 4)] + [1]
    return material


def render(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.color_type = 'MATERIAL'
    scene.display.shading.light = 'FLAT'
    scene.render.film_transparent = True
    scene.view_settings.view_transform = 'Standard'
    scene.render.resolution_x = scene.render.resolution_y = 2048
    scene.render.resolution_percentage = 100
    scene.render.image_settings.color_mode = 'RGBA'
    bpy.ops.object.camera_add(location=(0, 0, 6))
    scene.camera = bpy.context.object
    scene.camera.data.type = 'ORTHO'
    scene.camera.data.ortho_scale = 4
    rng = Random(7103)
    for species, palette in enumerate(('0f1934 11223c 2c4d78 6087a9 96b4c4', '203f37 305e4d 487859 679359 98ad70', '865323 e39722 f6b534 ffda65 ffe190', '712225 b32a1c ed4822 ff862b ffd168')):
        colors = list(map(pigment, palette.split()))
        for variant in range(4):
            center = Vector((variant-1.5, species-1.5, 0))
            if species == 1 and variant == 3:
                start = center + Vector((-.41,0,0))
                petal(start,center+Vector((.28,0,0)),.012,.015,.004,colors[0],colors[1])
                for index, offset in enumerate((.23,-.32,.21,-.27,.14,-.18,.02)):
                    base = start+Vector((index*.073,0,.02))
                    tip = center+Vector((.08+.059*index,offset,.045))
                    petal(base,tip,.034,.039,.015,colors[(0,1,2,1,0,2,1)[index]],colors[4])
                continue
            if species == 3 and variant == 3:
                pink, blush, gold = map(pigment, ('e8b4b0', 'bd526b', 'ffaf09'))
                for bloom in range(9):
                    angle = bloom*2.4
                    origin = center + Vector((cos(angle),sin(angle),0))*(.112*bloom**.5)
                    origin.z = bloom*.055
                    for index in range(6):
                        yaw = angle+index*pi/3
                        radial = Vector((cos(yaw),sin(yaw),0))
                        petal(origin,origin+radial*(.108+.012*(bloom%3)),.06,.014,.004,pink,blush)
                    petal(origin+Vector((-.024,0,.03)),origin+Vector((.024,0,.03)),.021,.002,.001,gold,gold)
                continue
            if species == 2 and variant == 3:
                colors = list(map(pigment, ('493b22','594524','83622e','bc8637','e0b95f')))
            for spray in range((8, 2, 5, 5)[species]):
                angle = (spray-3.5)*.39+variant if species == 0 else spray*2.4+variant
                origin = center + Vector((cos(angle), sin(angle), 0))*rng.uniform(.06,.215)
                origin.z = spray*.035
                petal(center, origin, .009, .006, .003, colors[0], colors[0])
                for leaf in range((10, 5, 4, 5)[species]):
                    yaw = angle + ((leaf-2)*.42 if species == 1 else rng.uniform(-1.9, 1.9))
                    tip = origin+Vector((cos(yaw), sin(yaw), .12))*rng.uniform(.29 if species == 1 else .12, (.295,.41,.275,.28)[species])
                    for dim in (0,1):
                        tip[dim] = center[dim]+max(-.44,min(.44,tip[dim]-center[dim]))
                    width = (.032,.06,.078,.071)[species]*rng.uniform(.75,1.18)
                    petal(origin, tip, width, .028, .016, colors[variant+1 if variant<3 else 2], colors[min(4,variant+2)])
    scene.render.filepath = str(Path(folder)/'sprays.png')
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    import os
    folder = Path(os.environ.get('PROP_OUT', Path(__file__).parent/'out'))
    folder.mkdir(parents=True, exist_ok=True)
    render(folder)

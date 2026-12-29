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
    scene.display.shading.light = 'STUDIO'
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
    for species, palette in enumerate(('162d50 1b467a 286599 488baa 92bbba', '203f37 305e4d 487859 679359 98ad70', '865323 e39722 f6b534 ffda65 ffe190')):
        colors = list(map(pigment, palette.split()))
        for variant in range(4):
            center = Vector((variant-1.5, species-1.5, 0))
            for spray in range((11, 2, 6)[species]):
                angle = spray*2.4+variant
                origin = center + Vector((cos(angle), sin(angle), 0))*rng.uniform(.06,.215)
                origin.z = spray*.035
                petal(center, origin, .009, .006, .003, colors[0], colors[0])
                for leaf in range((21, 5, 5)[species]):
                    yaw = angle + ((leaf-2)*.42 if species == 1 else rng.uniform(-1.9, 1.9))
                    tip = origin+Vector((cos(yaw), sin(yaw), .12))*rng.uniform(.29 if species == 1 else .12, (.25,.41,.235)[species])
                    for dim in (0,1):
                        tip[dim] = center[dim]+max(-.44,min(.44,tip[dim]-center[dim]))
                    width = (.014,.045,.057)[species]*rng.uniform(.75,1.18)
                    petal(origin, tip, width, .028, .016, colors[rng.randint(1,3)], colors[4])
    scene.render.filepath = str(Path(folder)/'sprays.png')
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    import os
    folder = Path(os.environ.get('PROP_OUT', Path(__file__).parent/'out'))
    folder.mkdir(parents=True, exist_ok=True)
    render(folder)

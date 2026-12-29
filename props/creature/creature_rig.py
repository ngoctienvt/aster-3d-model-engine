import bpy
import bmesh
from mathutils import Vector
import json
import sys
from pathlib import Path


def rig(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    data = json.loads((folder/'loft.json').read_text())
    skeleton = bpy.data.armatures.new('Sky')
    armature = bpy.data.objects.new('Sky',skeleton)
    bpy.context.collection.objects.link(armature)
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode='EDIT')
    for key,(parent,point) in data['joints'].items():
        bone = skeleton.edit_bones.new(key)
        bone.head = point
        bone.tail = Vector(point)+Vector((0,.1,0))
        if parent:bone.parent = skeleton.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    mesh = bpy.data.meshes.new('Contour')
    mesh.from_pydata(data.pop('points'),[],data['faces'])
    shell = bpy.data.objects.new('Flight',mesh)
    bpy.context.collection.objects.link(shell)
    shell.modifiers.new('Skin','ARMATURE').object = armature
    groups = [shell.vertex_groups.new(name=key) for key in data['joints']]
    for index,weights in enumerate(data.pop('weights')):
        for joint,weight in weights:
            groups[joint].add([index],weight,'REPLACE')
    layer = mesh.uv_layers.new(name='Brush')
    for face,coords in zip(mesh.polygons,data['uv']):
        face.use_smooth = True
        for loop,pair in zip(face.loop_indices,coords):layer.data[loop].uv = pair
    surface = bmesh.new()
    surface.from_mesh(mesh)
    assert all(edge.is_manifold for edge in surface.edges)
    bmesh.ops.recalc_face_normals(surface,faces=list(surface.faces))
    surface.to_mesh(mesh)
    surface.free()
    mesh.update()
    data['joints'] = {bone.name:[bone.parent.name if bone.parent else None,list(bone.head_local)] for bone in skeleton.bones}
    data['points'] = [list(vertex.co) for vertex in mesh.vertices]
    data['normals'] = [list(vertex.normal) for vertex in mesh.vertices]
    data['faces'] = [list(face.vertices) for face in mesh.polygons]
    data['uv'] = [[list(mesh.uv_layers.active.data[loop].uv) for loop in face.loop_indices] for face in mesh.polygons]
    data['weights'] = [[[skeleton.bones.find(groups[group.group].name),group.weight] for group in vertex.groups] for vertex in mesh.vertices]
    assert all(abs(sum(pair[1] for pair in row)-1)<.0001 for row in data['weights'])
    (folder/'skin.json').write_text(json.dumps(data))
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/'model.blend'),compress=True)


for path in Path(sys.argv[-1]).glob('*_lod_*'):rig(path)

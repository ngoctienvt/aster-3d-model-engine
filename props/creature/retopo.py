"""Dense surface -> light mesh with UVs: blender -b --factory-startup -P retopo.py -- OUT_DIR TRIANGLES"""
import sys
import bmesh
import bpy
import numpy as np
from mathutils import Matrix
from mathutils.kdtree import KDTree

out, tris = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
d = np.load(out + '/dense.npz')
mesh = bpy.data.meshes.new('skin')
mesh.from_pydata(d['v'].tolist(), [], d['f'].tolist())
obj = bpy.data.objects.new('skin', mesh)
bpy.context.collection.objects.link(obj)
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
# QuadriFlow rejects very short edges, so work at 100x size on an even voxel skin.
mesh.transform(Matrix.Scale(100, 4))
mesh.remesh_voxel_size, mesh.remesh_voxel_adaptivity = .8, 0
bpy.ops.object.voxel_remesh()
print('FLOW', bpy.ops.object.quadriflow_remesh(mode='FACES', target_faces=int(tris) // 2, use_mesh_symmetry=True))
mesh = obj.data
mesh.transform(Matrix.Scale(.01, 4))
# Texture sheets follow body parts; specks are absorbed by their neighbours.
step = 4                                       # A quarter of the dense points is plenty for labels.
tree = KDTree(len(d['v'][::step]))
for i, p in enumerate(d['v'][::step]):
    tree.insert(p, i * step)
tree.balance()
bm = bmesh.new()
bm.from_mesh(mesh)
print('OPEN', sum(len(e.link_faces) != 2 for e in bm.edges))
bm.faces.ensure_lookup_table()
label = [int(d['region'][tree.find(f.calc_center_median())[1]]) for f in bm.faces]
near = [[o.index for e in f.edges for o in e.link_faces if o is not f] for f in bm.faces]
for _ in range(6):
    label = [max(set(k := [label[i], *(label[j] for j in near[i])]), key=lambda t: (k.count(t), t == label[i])) for i in range(len(label))]
while True:
    seen, small = [False] * len(label), None
    for i in range(len(label)):
        if seen[i]:
            continue
        group, seen[i] = [i], True
        for a in group:
            for b in near[a]:
                if not seen[b] and label[b] == label[a]:
                    seen[b] = True
                    group.append(b)
        if len(group) < 40 and (small is None or len(group) < len(small)):
            small = group
    if small is None:
        break
    ring = [label[b] for a in small for b in near[a] if label[b] != label[a]]
    for a in small:
        label[a] = max(set(ring), key=ring.count)
for e in bm.edges:
    e.seam = len({label[f.index] for f in e.link_faces}) > 1
bm.to_mesh(mesh)
bm.free()
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.unwrap(method='MINIMUM_STRETCH', iterations=20, margin=0.)
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', shape_method='CONCAVE', margin_method='FRACTION', margin=.003)
bpy.ops.object.mode_set(mode='OBJECT')
v = np.array([p.co for p in mesh.vertices])
sizes = np.array([len(p.vertices) for p in mesh.polygons])
loops = np.array([l.vertex_index for l in mesh.loops])
uv = np.array([l.uv for l in mesh.uv_layers.active.data])
np.savez(out + '/light.npz', v=v, sizes=sizes, loops=loops, uv=uv)
print('LIGHT', len(v), len(sizes), 'tris', int((sizes - 2).sum()))

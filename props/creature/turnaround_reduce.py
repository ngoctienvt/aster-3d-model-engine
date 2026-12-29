import json, bpy, numpy as np, pathlib, bmesh
for folder in pathlib.Path(__import__('sys').argv[-1]).glob('*/dense.npz'):
    source=np.load(folder)
    young=folder.parent.name.startswith('Mini')
    info=json.loads(folder.with_name('sheet.json').read_text())
    limits=info.get('limits',[5900,1500] if young else [14800,3900])
    for lod,limit in zip(('near','far'),limits):
        mesh=bpy.data.meshes.new('body')
        emphasis=np.array([info.get('far_depth_scale',1.),1.,1.]) if lod=='far' else np.ones(3)
        mesh.from_pydata((source['v']*emphasis).tolist(),[],source['f'].tolist())
        obj=bpy.data.objects.new('body',mesh)
        bpy.context.collection.objects.link(obj)
        bpy.context.view_layer.objects.active=obj
        mod=obj.modifiers.new('reduce','DECIMATE');mod.ratio=limit/len(mesh.polygons);mod.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=mod.name)
        for vertex in mesh.vertices:
            vertex.co.x/=float(emphasis[0])
        edit=bmesh.new();edit.from_mesh(mesh);bmesh.ops.recalc_face_normals(edit,faces=list(edit.faces));edit.to_mesh(mesh);edit.free();mesh.update()
        np.savez(folder.parent/(lod+'.npz'),points=[list(point.co) for point in mesh.vertices],normals=[list(point.normal) for point in mesh.vertices],faces=[list(face.vertices) for face in mesh.polygons])
        print(folder,lod,len(mesh.polygons),flush=True)
        bpy.data.objects.remove(obj,do_unlink=True)

"""Recipe to game asset: make source and light mesh, unwrap, bake PBR maps, export GLB.

blender -b --factory-startup -P props/forge.py -- chest [texture size]
"""
import importlib
import json
import math
import os
import sys
import time
from pathlib import Path
import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from kit import Kit          # noqa: E402
import materials             # noqa: E402

CAGE = .013


def select(objects, active=None):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active or objects[0]


def join(objects, name):
    select(objects)
    if len(objects) > 1:
        bpy.ops.object.join()
    obj = bpy.context.object
    obj.name = obj.data.name = name
    return obj


def open_edges(objects):
    total = 0
    for o in objects:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        total += sum(not e.is_manifold for e in bm.edges)
        bm.free()
    return total


def cull_hidden(objects):
    """Drop light-mesh faces buried inside another piece of the same part."""
    solids = []
    for o in objects:
        co = np.array([v.co for v in o.data.vertices])
        tree = BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons])
        solids.append((co.min(0), co.max(0), tree))

    def inside(p, k):
        lo, hi, tree = solids[k]
        if (np.array(p) < lo).any() or (np.array(p) > hi).any():
            return False
        ray, hits, at = Vector((.3713, .5571, .7429)).normalized(), 0, p
        while hits < 64:
            hit = tree.ray_cast(at, ray)[0]
            if hit is None:
                break
            hits += 1
            at = hit + ray * 1e-5
        return hits % 2 == 1
    removed = 0
    for i, o in enumerate(objects):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        gone = []
        for f in bm.faces:
            c = f.calc_center_median()
            spots = [c.lerp(v.co, .97) + f.normal * .0004 for v in f.verts] + [c + f.normal * .0004]
            if any(k != i and all(inside(p, k) for p in spots) for k in range(len(objects))):
                gone.append(f)
        removed += len(gone)
        bmesh.ops.delete(bm, geom=gone, context='FACES')
        bm.to_mesh(o.data)
        bm.free()
    return removed


def dump(objects, file):
    """Positions and triangles in world space for the offline silhouette check."""
    points, faces, at = [], [], 0
    for o in objects:
        m = o.data
        m.calc_loop_triangles()
        p = np.empty(len(m.vertices) * 3, np.float32)
        f = np.empty(len(m.loop_triangles) * 3, np.int32)
        m.vertices.foreach_get('co', p)
        m.loop_triangles.foreach_get('vertices', f)
        points.append(p.reshape(-1, 3))
        faces.append(f.reshape(-1, 3) + at)
        at += len(m.vertices)
    np.savez_compressed(file, points=np.concatenate(points), faces=np.concatenate(faces))
    return int(sum(len(f) for f in faces))


def unwrap(objects, size, mark_sharp=True, angle=66):
    for o in objects:
        select([o])
        mod = o.modifiers.new('tri', 'TRIANGULATE')
        mod.keep_custom_normals = True
        bpy.ops.object.modifier_apply(modifier='tri')
    select(objects)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0., correct_aspect=True)
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', shape_method='CONVEX', margin_method='FRACTION', margin=6 / size)
    # Hard shading only where the UV map is split, so the normal map has no seams.
    bpy.ops.mesh.mark_sharp(clear=True)
    if mark_sharp:
        bpy.ops.uv.seams_from_islands(mark_seams=False, mark_sharp=True)
    bpy.ops.object.mode_set(mode='OBJECT')


def image(name, size, linear=True):
    img = bpy.data.images.new(name, size, size, alpha=False, float_buffer=False)
    if linear:
        img.colorspace_settings.name = 'Non-Color'
    return img


def use_gpu(scene):
    # The very first GPU run compiles kernels for a few minutes, later runs reuse them.
    # PROP_DEVICE=CPU avoids that wait and is quick enough for 512 px previews.
    if os.environ.get('PROP_DEVICE') == 'CPU':
        return
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        found = False
        for d in prefs.devices:
            d.use = d.type == kind
            found |= d.use
        if found:
            scene.cycles.device = 'GPU'
            return


def bake(pairs, shows, size, cage):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    use_gpu(scene)
    scene.cycles.use_denoising = False
    scene.world = scene.world or bpy.data.worlds.new('World')
    if hasattr(scene.world, 'light_settings'):
        scene.world.light_settings.distance = .22
    canvas = bpy.data.materials.new('bake')
    canvas.use_nodes = True
    slot = canvas.node_tree.nodes.new('ShaderNodeTexImage')
    canvas.node_tree.nodes.active = slot
    maps = {}
    for name, kind, samples in (('color', 'EMIT', 12), ('surface', 'EMIT', 8),
                                ('normal', 'NORMAL', 8), ('ao', 'AO', 64)):
        start = time.time()
        img = maps[name] = image(name, size // 2 if kind == 'AO' else size, name != 'color')
        slot.image = img
        scene.cycles.samples = samples
        for show in shows.values():
            show(name if kind == 'EMIT' else None)
        for i, (low, sources) in enumerate(pairs):
            for l, s in pairs:
                for o in [l, *s]:
                    o.hide_render = l is not low
            low.data.materials.clear()
            low.data.materials.append(canvas)
            select([low, *sources], low)
            bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=cage,
                                max_ray_distance=cage * 2.6, use_clear=i == 0, margin=8)
        print(f'BAKE {name} {time.time() - start:.1f}s', flush=True)
    maps['ao'].scale(size, size)      # Soft by nature, so half resolution is enough.
    return maps


def pixels(img):
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(-1, 4)


def material(name, maps, size, folder, ao_tint=None, ao_strength=0.0):
    orm = image(name + '_orm', size)
    data = pixels(maps['surface'])
    ao = pixels(maps['ao'])[:, 0:1]
    data[:, 0] = ao[:, 0]
    orm.pixels.foreach_set(data.ravel())
    if ao_tint is not None and ao_strength > 0.0:
        col = pixels(maps['color']).copy()
        t = np.clip((ao - .10) / .85, 0., 1.)
        t = t * t * (3. - 2. * t)
        shade = (1. - ao_strength) + ao_strength * t
        tint = np.array([ao_tint], dtype=np.float32)
        col[:, :3] = np.clip(col[:, :3] * (tint + (1. - tint) * t) * shade, 0., 1.)
        maps['color'].pixels.foreach_set(col.ravel())
    maps['color'].name, maps['normal'].name = name + '_color', name + '_normal'
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    t = mat.node_tree
    bsdf = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')

    def tex(img):
        img.filepath_raw = str(folder / f'{img.name}.png')
        img.file_format = 'PNG'
        img.save()
        n = t.nodes.new('ShaderNodeTexImage')
        n.image = img
        return n.outputs[0]
    t.links.new(tex(maps['color']), bsdf.inputs['Base Color'])
    split = t.nodes.new('ShaderNodeSeparateColor')
    t.links.new(tex(orm), split.inputs[0])
    t.links.new(split.outputs[1], bsdf.inputs['Roughness'])
    t.links.new(split.outputs[2], bsdf.inputs['Metallic'])
    bump = t.nodes.new('ShaderNodeNormalMap')
    t.links.new(tex(maps['normal']), bump.inputs['Color'])
    t.links.new(bump.outputs[0], bsdf.inputs['Normal'])
    group = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
    group.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    node = t.nodes.new('ShaderNodeGroup')
    node.node_tree = group
    t.links.new(split.outputs[0], node.inputs['Occlusion'])
    return mat


def uv_triangles(objects):
    out = []
    for o in objects:
        m = o.data
        uv = np.empty(len(m.loops) * 2, np.float32)
        m.uv_layers.active.data.foreach_get('uv', uv)
        out.append(uv.reshape(-1, 3, 2))
    return np.concatenate(out)


def hinge(spec, parts):
    obj = parts[spec['part']]
    bpy.context.scene.render.fps = 30
    for frame, share in ((0, 0.), (8, .08), (24, 1.03), (30, 1.)):
        obj.rotation_euler[spec['axis']] = math.radians(spec['degrees'] * share)
        obj.keyframe_insert('rotation_euler', frame=frame)
    obj.animation_data.action.name = spec['clip']
    bpy.context.scene.frame_end = 30
    bpy.context.scene.frame_set(0)


def bake_ink(pairs, shows, size, cage, ao_distance=.45):
    """Fast ink-wash bake: color + AO only, composited into a single painterly albedo map."""
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    use_gpu(scene)
    scene.cycles.use_denoising = False
    scene.world = scene.world or bpy.data.worlds.new('World')
    if hasattr(scene.world, 'light_settings'):
        scene.world.light_settings.distance = ao_distance
    canvas = bpy.data.materials.new('bake')
    canvas.use_nodes = True
    slot = canvas.node_tree.nodes.new('ShaderNodeTexImage')
    canvas.node_tree.nodes.active = slot
    maps = {}
    for name, kind, samples in (('color', 'EMIT', 12), ('ao', 'AO', 48)):
        start = time.time()
        img = maps[name] = image(name, size // 2 if kind == 'AO' else size, name != 'color')
        slot.image = img
        scene.cycles.samples = samples
        for show in shows.values():
            show('color' if kind == 'EMIT' else None)
        for i, (low, sources) in enumerate(pairs):
            for l, s in pairs:
                for o in [l, *s]:
                    o.hide_render = l is not low
            low.data.materials.clear()
            low.data.materials.append(canvas)
            select([low, *sources], low)
            bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=cage,
                                max_ray_distance=cage * 4.5, use_clear=i == 0, margin=8)
        print(f'BAKE {name} {time.time() - start:.1f}s', flush=True)
    maps['ao'].scale(size, size)
    return maps


def material_ink(name, maps, size, folder, ao_strength=.42):
    """Compact game material: albedo PNG with ink-tinted AO composited in, no normal/ORM maps."""
    col = pixels(maps['color']).copy()
    ao = pixels(maps['ao'])[:, 0:1]
    # Smooth ink-wash crevice darkening: keep highlights clean, tint deep crevices cool-warm ink.
    t = np.clip((ao - .12) / .82, 0., 1.)
    t = t * t * (3. - 2. * t)
    shade = (1. - ao_strength) + ao_strength * t
    if name.startswith('ct_'):
        foliage = (col[:, 1:2] > col[:, 0:1] * 1.08) & (col[:, 1:2] > col[:, 2:3] * 1.28)
        shade = np.where(foliage, .65 + .35 * shade, shade)
    tint = np.array([[.82, .81, .86]], dtype=np.float32)
    col[:, :3] = np.clip(col[:, :3] * (tint + (1. - tint) * t) * shade, 0., 1.)
    out = image(name + '_color', size, linear=False)
    out.pixels.foreach_set(col.ravel())
    out.filepath_raw = str(folder / f'{name}_color.png')
    out.file_format = 'PNG'
    out.save()
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    t_tree = mat.node_tree
    bsdf = next(n for n in t_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Roughness'].default_value = 1.0
    n = t_tree.nodes.new('ShaderNodeTexImage')
    n.image = out
    t_tree.links.new(n.outputs[0], bsdf.inputs['Base Color'])
    return mat


def material_direct(name, tex_path, alpha=False):
    """Secondary material pointing directly to a painted PNG (e.g. alpha foliage atlas)."""
    img = bpy.data.images.load(str(tex_path), check_existing=True)
    img.pack()
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = not alpha
    t_tree = mat.node_tree
    bsdf = next(n for n in t_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Roughness'].default_value = 1.0
    n = t_tree.nodes.new('ShaderNodeTexImage')
    n.image = img
    t_tree.links.new(n.outputs['Color'], bsdf.inputs['Base Color'])
    if alpha:
        t_tree.links.new(n.outputs['Alpha'], bsdf.inputs['Alpha'])
        if hasattr(mat, 'blend_method'):
            mat.blend_method = 'CLIP'
        if hasattr(mat, 'alpha_threshold'):
            mat.alpha_threshold = 0.4
    return mat


def material_solid(name, spec):
    """Named lightweight material for emissive/glow parts (e.g. lantern-glow)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value = spec['color']
    bsdf.inputs['Roughness'].default_value = spec.get('roughness', 0.9)
    if 'emission' in spec:
        bsdf.inputs['Emission Color'].default_value = spec['emission']
        bsdf.inputs['Emission Strength'].default_value = spec.get('strength', 1.0)
    return mat


def bbox(objects):
    pts = [o.matrix_world @ v.co for o in objects for v in o.data.vertices]
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    return [round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3), round(max(zs) - min(zs), 3)], round(min(zs), 4)


def main(name, size=None):
    clock = time.time()
    recipe = importlib.import_module('recipes.' + name)
    size = size or recipe.TEXTURE
    ink_mode = getattr(recipe, 'INK_MODE', False)
    semi_pbr_mode = getattr(recipe, 'STYLIZED_PBR_MODE', False)
    folder = Path(os.environ.get('PROP_OUT', HERE / 'out')) / name
    folder.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if 'cycles' not in bpy.context.preferences.addons:
        bpy.ops.preferences.addon_enable(module='cycles')
    detailed, light = Kit(True), Kit(False)
    recipe.build(detailed)
    recipe.build(light)
    library = materials.library()
    for part in detailed.parts.values():
        if part.get('direct_tex') or part.get('solid_mat'):
            continue
        for o in part['objects']:
            o.data.materials.append(library[o['mat']][0])
    source = [o for p in detailed.parts.values() for o in p['objects']]
    report = {'name': name, 'source_triangles': dump(source, folder / 'source.npz')}
    cull_parts = [p for p in light.parts.values() if p.get('cull', True) and not p.get('direct_tex')]
    report['open_edges'] = open_edges(o for p in cull_parts for o in p['objects'])
    report['hidden_faces_removed'] = sum(cull_hidden(p['objects']) for p in cull_parts)
    low = {k: join(p['objects'], k) for k, p in light.parts.items()}
    baked_keys = [k for k, p in light.parts.items() if not p.get('direct_tex') and not p.get('solid_mat')]
    direct_keys = [k for k, p in light.parts.items() if p.get('direct_tex')]
    solid_keys = [k for k, p in light.parts.items() if p.get('solid_mat')]
    if baked_keys:
        mark_sharp = not ((ink_mode or semi_pbr_mode) and getattr(recipe, 'SMOOTH_NORMALS', True))
        unwrap([low[k] for k in baked_keys], size, mark_sharp=mark_sharp, angle=getattr(recipe, 'UV_ANGLE', 66))
    for k in direct_keys + solid_keys:
        select([low[k]])
        mod = low[k].modifiers.new('tri', 'TRIANGULATE')
        mod.keep_custom_normals = True
        bpy.ops.object.modifier_apply(modifier='tri')
    report['triangles'] = dump(list(low.values()), folder / 'game.npz')
    if baked_keys:
        np.save(folder / 'uv.npy', uv_triangles([low[k] for k in baked_keys]))
    report['shape_s'] = round(time.time() - clock, 1)
    mat_count = 0
    if baked_keys:
        pairs = [(low[k], [join(detailed.parts[k]['objects'], k + '_source')]) for k in baked_keys]
        cage = getattr(recipe, 'CAGE', CAGE)
        if hasattr(recipe, 'paint_static'):
            texture = recipe.paint_static(low, folder, size)
            mat = material_direct(name, texture)
        elif ink_mode:
            maps = bake_ink(pairs, {k: v[1] for k, v in library.items()}, size, cage,
                            ao_distance=getattr(recipe, 'AO_DISTANCE', .45))
            mat = material_ink(name, maps, size, folder, ao_strength=getattr(recipe, 'AO_STRENGTH', .42))
        elif semi_pbr_mode:
            maps = bake(pairs, {k: v[1] for k, v in library.items()}, size, cage)
            mat = material(name, maps, size, folder,
                           ao_tint=getattr(recipe, 'AO_TINT', (.74, .80, .94)),
                           ao_strength=getattr(recipe, 'AO_STRENGTH', .26))
        else:
            maps = bake(pairs, {k: v[1] for k, v in library.items()}, size, cage)
            mat = material(name, maps, size, folder)
        mat_count += 1
        for k in baked_keys:
            low[k].data.materials.clear()
            low[k].data.materials.append(mat)
    for k in direct_keys:
        p = light.parts[k]
        dmat = material_direct(p.get('mat_name') or f'{name}_{k}', p['direct_tex'], alpha=p.get('alpha', False))
        mat_count += 1
        low[k].data.materials.clear()
        low[k].data.materials.append(dmat)
    for k in solid_keys:
        p = light.parts[k]
        smat = material_solid(p.get('mat_name') or f'{name}_{k}', p['solid_mat'])
        mat_count += 1
        low[k].data.materials.clear()
        low[k].data.materials.append(smat)
    report['bake_s'] = round(time.time() - clock - report['shape_s'], 1)
    for key, obj in low.items():
        pivot = light.parts[key]['pivot']
        obj.data.transform(Matrix.Translation(-pivot))
        obj.location = pivot
    if hasattr(recipe, 'HINGE'):
        hinge(recipe.HINGE, low)
    if ink_mode or semi_pbr_mode:
        dims, min_z = bbox(list(low.values()))
        report['bbox'] = dims
        report['min_z'] = min_z
        report['part_bboxes'] = {k: bbox([obj])[0] for k, obj in low.items()}
    if hasattr(recipe, 'FOOTPRINT'):
        report['footprint'] = list(recipe.FOOTPRINT)
        report['tile_span'] = float(getattr(recipe, 'TILE_SPAN', 1.5))
        report['max_eave_overhang'] = float(getattr(recipe, 'MAX_EAVE_OVERHANG', 0.375))
    markers = []
    for label, position in getattr(recipe, 'MARKERS', {}).items():
        marker = bpy.data.objects.new(label, None)
        marker.location = position
        bpy.context.scene.collection.objects.link(marker)
        markers.append(marker)
    export_options = {}
    if hasattr(recipe, 'prepare_export'):
        export_options = recipe.prepare_export(low, join)
    select(list(low.values()) + markers)
    bpy.ops.export_scene.gltf(filepath=str(folder / f'{name}.glb'), use_selection=True,
                              export_tangents=not ink_mode,
                              export_animation_mode='ACTIONS', export_yup=True, **export_options)
    report.update(parts=list(low), texture=size, materials=mat_count, total_s=round(time.time() - clock, 1),
                  glb_mb=round((folder / f'{name}.glb').stat().st_size / 1e6, 2))
    (folder / 'report.json').write_text(json.dumps(report, indent=1))
    print('PROP', json.dumps(report))


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]
    main(args[0], int(args[1]) if len(args) > 1 else None)

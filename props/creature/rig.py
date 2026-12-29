"""Skin, skeleton and clips -> GLB: blender -b --factory-startup -P rig.py -- OUT_DIR"""
import importlib
import inspect
import json
import os
import re
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).parent))
sys.dont_write_bytecode = True

out = Path(sys.argv[sys.argv.index('--') + 1])
info = json.loads((out / 'rig.json').read_text())
name = info['name']
body_type = info.get('body', 'quadruped')
motion_mod = info.get('motion_module', 'motion')
motion = importlib.import_module(motion_mod)
game_out = os.environ.get('GAME_OUT', '')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps = motion.FPS
g = np.load(out / 'game.npz')


def skeleton():
    data = bpy.data.armatures.new(name + '_rig')
    obj = bpy.data.objects.new(name + '_rig', data)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    for bone, parent, a, b in info['bones']:
        e = data.edit_bones.new(bone)
        e.head, e.tail = a, b
        if parent:
            e.parent = data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    return obj


def picture(label, file, maps=None):
    mat = bpy.data.materials.new(label)
    mat.use_nodes = True
    mat.use_backface_culling = True
    t = mat.node_tree
    bsdf = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Roughness'].default_value = .85
    tex = t.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(str(file))
    if out.name.endswith('_far') and tex.image.size[0] > 512:
        tex.image.scale(512, 512)
        tex.image.pack()
    t.links.new(tex.outputs[0], bsdf.inputs['Base Color'])
    if maps:
        def plain(tag):
            node = t.nodes.new('ShaderNodeTexImage')
            node.image = bpy.data.images.load(str(maps[tag]))
            if out.name.endswith('_far') and node.image.size[0] > 512:
                node.image.scale(512, 512)
                node.image.pack()
            node.image.colorspace_settings.name = 'Non-Color'
            return node.outputs[0]
        bump, split = t.nodes.new('ShaderNodeNormalMap'), t.nodes.new('ShaderNodeSeparateColor')
        if 'normal' in maps and Path(maps['normal']).is_file():
            t.links.new(plain('normal'), bump.inputs['Color'])
            t.links.new(bump.outputs[0], bsdf.inputs['Normal'])
        if 'orm' in maps and Path(maps['orm']).is_file():
            t.links.new(plain('orm'), split.inputs[0])
            t.links.new(split.outputs[1], bsdf.inputs['Roughness'])
            t.links.new(split.outputs[2], bsdf.inputs['Metallic'])
        if 'emit' in maps and Path(maps['emit']).is_file():
            etex = t.nodes.new('ShaderNodeTexImage')
            etex.image = bpy.data.images.load(str(maps['emit']))
            t.links.new(etex.outputs[0], bsdf.inputs['Emission Color'])
            bsdf.inputs['Emission Strength'].default_value = 1.0
    return mat


def skin(arm):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(g['v'].tolist(), [], g['f'].tolist())
    mesh.uv_layers.new(name='UVMap').data.foreach_set('uv', g['uv'].astype(np.float32).ravel())
    mesh.polygons.foreach_set('material_index', g['m'].astype(np.int32))
    mesh.shade_smooth()
    mesh.normals_split_custom_set_from_vertices(g['n'].tolist())
    skin_label = 'ink-creature' if game_out else (name + '_skin')
    eye_label = 'ink-creature-eye' if game_out else (name + '_eye')
    skin_maps = {k: out / f'{name}_{k}.png' for k in ('normal', 'orm') if (out / f'{name}_{k}.png').is_file()}
    if (out / f'{name}_emit.png').is_file():
        skin_maps['emit'] = out / f'{name}_emit.png'
    mesh.materials.append(picture(skin_label, out / f'{name}_color.png', skin_maps))
    if info.get('has_eye', True) and (out / f'{name}_eye.png').is_file():
        eye_maps = {'orm': out / f'{name}_eye_orm.png'}
        if (out / f'{name}_eye_emit.png').is_file():
            eye_maps['emit'] = out / f'{name}_eye_emit.png'
        mesh.materials.append(picture(eye_label, out / f'{name}_eye.png', eye_maps))
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for i, row in enumerate(info['bones']):
        group = obj.vertex_groups.new(name=row[0])
        for v in np.nonzero(g['w'][:, i] > .002)[0]:
            group.add([int(v)], float(g['w'][v, i]), 'REPLACE')
    if arm:
        obj.parent = arm
        obj.modifiers.new('rig', 'ARMATURE').object = arm
    return obj


def rx(deg):
    return Matrix.Rotation(np.radians(deg), 4, 'X')


def about(point, turn):
    return Matrix.Translation(point) @ turn @ Matrix.Translation(-point)


def pitch(m):
    """Turn of a matrix around the side axis, in degrees."""
    return np.degrees(np.arctan2(m[2][1], m[1][1]))


def swing(a, b):
    """Degrees around X that take direction a to b in the side plane."""
    return np.degrees(np.arctan2(a[1] * b[2] - a[2] * b[1], a[1] * b[1] + a[2] * b[2]))


def two_bone(h, k, a, goal):
    """Rest joints and a goal in the parent space -> turns of both bones, keeping the rest bend."""
    l1, l2 = (k - h).yz.length, (a - k).yz.length
    reach = goal - h
    d = min(max(reach.yz.length, abs(l1 - l2) + .004), (l1 + l2) * .9985)
    bend = np.sign((k - h)[1] * (a - k)[2] - (k - h)[2] * (a - k)[1])
    inner = np.degrees(np.arccos(np.clip((l1**2 + d**2 - l2**2) / (2 * l1 * d), -1, 1)))
    first = swing(k - h, reach) - bend * inner
    k2 = h + (rx(first) @ (k - h))
    end = h + reach * (d / reach.yz.length)
    return first, swing(rx(first) @ (a - k), end - k2)


def spring(seen, loop, rate=2.8, damping=.30, limit=24.):
    """Soft parts trail behind their parent: a damped spring driven by its turning and bouncing."""
    n, dt, sub = len(seen), 1 / motion.FPS, 8
    if loop:
        pull = [np.array(seen[(i + 1) % (n - 1)]) - 2 * np.array(seen[i % (n - 1)]) + np.array(seen[(i - 1) % (n - 1)]) for i in range(n)]
    else:
        pull = [seen[min(i + 1, n - 1)] - 2 * seen[i] + seen[max(i - 1, 0)] for i in range(n)]
    pull = np.array(pull) / dt**2
    push = -pull[:, :3]
    push[:, 0] += 5. * pull[:, 3]
    a, s, w, out = np.zeros(3), np.zeros(3), 2 * np.pi * rate, []
    for i in (list(range(n - 1)) * 5 + [0] if loop else range(n)):
        out.append(np.radians(limit) * np.tanh(a / np.radians(limit)))
        for _ in range(sub):
            s = s + (push[i] - w * w * a - 2 * damping * w * s) * dt / sub
            a = a + s * dt / sub
    return out[-n:]


def shorter(clip, share):
    """The same clip with every body shift and foot travel scaled; turns and timing stay."""
    def played(t):
        now = clip(t)
        feet = {leg: (a * share, h * share, toe) for leg, (a, h, toe) in now.get('feet', {}).items()}
        return {**now, 'hips': tuple(x * share for x in now.get('hips', (0, 0, 0))), 'feet': feet}
    return played


def frames(rows, clip, count, loop, allowed=12.):
    """Frames whose planted feet stay put. Short legs cannot follow a long lunge, so travel shrinks until they can."""
    for share in (1., .92, .84, .76, .68, .60):
        out, slip = posed(rows, clip if share == 1. else shorter(clip, share), count, loop)
        if slip <= allowed:
            break
    print('FEET', clip.__name__, 'planted foot error mm', round(slip, 1), 'travel', share)
    return out


def posed(rows, clip, count, loop):
    """Local turn and shift of every bone for each frame, and the worst planted foot error in mm."""
    head = {r[0]: Vector(r[2]) for r in rows}
    parent = {r[0]: r[1] for r in rows}
    is_quad = motion_mod == 'motion'
    takes_info = len(inspect.signature(clip).parameters) >= 2
    slide, rows_out, drive = [], [], {b: [] for b in info.get('springs', ())}
    for f in range(count + 1):
        phase = (f % count if loop else f) / count
        now = clip(phase, info) if takes_info else clip(phase)
        if 'neck2' in head and 'neck' in now['turn']:              # A long neck shares its turn between two bones.
            half = tuple(x * .5 for x in now['turn']['neck'])
            now = {**now, 'turn': {**now['turn'], 'neck': half, 'neck2': half}}
        turn, place, D, local, shift = now['turn'], now.get('feet', {}), {}, {}, {}
        for r in rows:
            b = r[0]
            t, move = Matrix.Identity(4), Vector((0, 0, 0))
            up = D[parent[b]] if parent[b] else Matrix.Identity(4)
            if b == 'hips':
                move = Vector(now.get('hips', (0, 0, 0)))
            if b == 'jaw' and is_quad:
                t = rx(-info['jaw_open'] * (1.09 - turn.get('jaw', 0.)))
            elif b[:3] == 'lid':
                s = 1 if b.endswith('L') else -1
                o = info['lid_out']
                move = Vector((o[0] * s, o[1], o[2])) * -.03 * (1 - now.get('blink', 0.))
            elif b in turn:
                x, y, z = (np.radians(v) for v in turn[b])
                x *= info.get('tail_scale', 1.) if b[:4] == 'tail' else 1.
                t = Matrix.Rotation(z, 4, 'Z') @ Matrix.Rotation(y, 4, 'Y') @ Matrix.Rotation(x, 4, 'X')
            elif b.startswith('tail') and is_quad:
                m = re.search(r'(\d+)', b)
                base_tail = f'tail{m.group(1)}' if m else ''
                if base_tail in turn:
                    x, y, z = (np.radians(v) for v in turn[base_tail])
                    x *= info.get('tail_scale', 1.)
                    fan = 1.0 if b.endswith('.L') else (-1.0 if b.endswith('.R') else 0.0)
                    t = Matrix.Rotation(z + fan * 0.06 * x, 4, 'Z') @ Matrix.Rotation(y, 4, 'Y') @ Matrix.Rotation(x, 4, 'X')
            elif is_quad and b[:-2] in ('arm', 'thigh'):
                front, tag = b.startswith('arm'), b[-2:]
                chain = ('arm', 'fore', 'hand') if front else ('thigh', 'shin', 'hock', 'foot')
                ahead, high, toe = place.get(('front' if front else 'hind') + tag, (0, 0, 0))
                sole = head[chain[-1] + tag]
                spot = sole + Vector((0, ahead, high + .06 * np.sin(np.radians(max(toe, 0)))))
                base = pitch(up)
                if front:
                    a, b2 = two_bone(head[b], head['fore' + tag], sole, up.inverted() @ spot)
                    local.update({b: rx(a), 'fore' + tag: rx(b2), 'hand' + tag: rx(toe - base - a - b2)})
                else:
                    lean = .55 * toe + 60 * ahead
                    ankle = spot + rx(lean) @ (head['hock' + tag] - sole)
                    a, b2 = two_bone(head[b], head['shin' + tag], head['hock' + tag], up.inverted() @ ankle)
                    local.update({b: rx(a), 'shin' + tag: rx(b2), 'hock' + tag: rx(lean - base - a - b2), 'foot' + tag: rx(toe - lean)})
                t = local[b]
            t = local.get(b, t)
            local[b], shift[b] = t, move
            D[b] = up @ Matrix.Translation(move) @ about(head[b], t)
            if is_quad and b[:-2] in ('hand', 'foot'):
                want = place.get(('front' if b.startswith('hand') else 'hind') + b[-2:], (0, 0, 0))
                if want[1] == 0 and want[2] == 0:
                    got = D[b] @ head[b]
                    slide.append(np.hypot(got[1] - head[b][1] - want[0], got[2] - head[b][2]))
            if b in drive:
                e = up.to_3x3().to_euler('XYZ')
                drive[b].append((e.x, e.y, e.z, (up @ head[b])[2]))
        rows_out.append((f, local, shift))
    for b, seen in drive.items():
        for (_, local, _), bend in zip(rows_out, spring(np.array(seen), loop)):
            x, y, z = bend
            local[b] = Matrix.Rotation(z, 4, 'Z') @ Matrix.Rotation(y, 4, 'Y') @ Matrix.Rotation(x, 4, 'X') @ local[b]
    return rows_out, max(slide, default=0) * 1000


def antler_sweep(phase):
    wind = motion.bump(phase, 0, .43, .49, .708)
    strike = motion.bump(phase, .49, .708, .76, 1)
    swing = strike - .84 * wind
    return dict(hips=(0, .035 * wind - .045 * strike, -.04 * wind - .056 * strike),
                turn={'hips': (2 * strike, 0, 0), 'chest': (4 * strike, -6 * swing, 3 * swing),
                      'neck': (19 * strike + 9 * wind, 0, 48 * swing), 'head': (-9 * strike, 9 * swing, 11 * swing)})


def hoof_stomp(phase):
    lift = motion.bump(phase, .08, .45, .59, .765)
    land = motion.bump(phase, .59, .765, .81, 1)
    return dict(hips=(0, .045 * lift - .035 * land, -.015 * lift - .065 * land),
                turn={'hips': (-8 * lift + 3 * land, 0, 0), 'chest': (-7 * lift + 5 * land, 0, 0),
                      'neck': (-13 * lift + 22 * land, 0, 0), 'head': (9 * lift, 0, 0)},
                feet={leg: (-.074 * lift, .26 * lift, 27 * lift) for leg in ('front.L', 'front.R')})


def animate(arm):
    rest = {b.name: b.matrix_local.to_3x3() for b in arm.data.bones}
    arm.animation_data_create()
    for p in arm.pose.bones:
        p.rotation_mode = 'QUATERNION'
    if game_out:
        gmap = info.get('game_clips') or {
            'stand': 'Idle',
            'walk': 'Walk',
            'attack': 'Attack' if 'Attack' in motion.LIBRARY else 'Bite',
            'spell': 'Spell' if 'Spell' in motion.LIBRARY else 'Howl',
            'death': 'Death',
        }
        plan = [(gname, motion.LIBRARY[src]) for gname, src in gmap.items() if src and src in motion.LIBRARY]
    else:
        plan = [(c, motion.LIBRARY[c]) for c in (info.get('clips') or motion.CLIPS)]
    if name == 'boss_stone_deer' and not game_out:
        plan.extend([('Sweep', (antler_sweep, 48, False)), ('Stomp', (hoof_stomp, 60, False))])
    for label, (clip, count, loop) in plan:
        act_name = label if game_out else (label + ('-loop' if loop else ''))
        act = bpy.data.actions.new(act_name)
        act.use_fake_user = True
        arm.animation_data.action = act
        last = {}
        for f, local, shift in frames(info['bones'], clip, count, loop):
            for b, t in local.items():
                p, R = arm.pose.bones[b], rest[b]
                q = (R.inverted() @ t.to_3x3() @ R).to_quaternion()
                if b in last and q.dot(last[b]) < 0:
                    q = Quaternion(-c for c in q)
                last[b] = p.rotation_quaternion = q
                p.keyframe_insert('rotation_quaternion', frame=f)
                if b == 'hips' or b[:3] == 'lid':
                    p.location = R.inverted() @ shift[b]
                    p.keyframe_insert('location', frame=f)


arm = skeleton() if body_type != 'static' else None
body = skin(arm)
limit = int(os.environ.get('ATELIER_TRI_LIMIT', '0'))
if limit and len(body.data.polygons) > limit:
    bpy.context.view_layer.objects.active = body
    reduction = body.modifiers.new('budget', 'DECIMATE')
    reduction.ratio = (limit - 8) / len(body.data.polygons)
    reduction.use_collapse_triangulate = True
    bpy.ops.object.modifier_move_to_index(modifier=reduction.name, index=0)
    bpy.ops.object.modifier_apply(modifier=reduction.name)
if arm:
    animate(arm)
for o in ([arm, body] if arm else [body]):
    o.select_set(True)
dest = Path(game_out) if game_out else (out / f'{name}.glb')
dest.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(dest), use_selection=True, export_animation_mode='ACTIONS',
                          export_yup=True, export_force_sampling=True, export_optimize_animation_size=True, export_def_bones=False)
print('RIG', json.dumps({'file': str(dest), 'triangles': len(body.data.polygons), 'bones': len(info['bones']), 'clips': [a.name for a in bpy.data.actions],
                         'glb_mb': round(dest.stat().st_size / 1e6, 2)}))

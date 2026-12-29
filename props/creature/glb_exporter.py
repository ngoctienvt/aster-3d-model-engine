"""Universal glTF 2.0 (.glb + .clips.json) exporter for Aster Atelier high-craft anime creatures.

Exports full 4-map 2D anime texture atlases (color, emit, orm, normal at 1024px or 2048px),
smooth 4-bone skinned `body` & `ice` meshes, rigid pivoted `ATTACHMENTS`, declarative `SOCKETS`,
and 30 FPS + exact subframe combat animations.
"""
from __future__ import annotations
import io
import json
import struct
from pathlib import Path
import numpy as np
from PIL import Image
from surface_anime import atlas, bake_textured


def _compute_tangents(v: np.ndarray, n: np.ndarray, uv: np.ndarray, indices: np.ndarray) -> np.ndarray:
    """Compute orthogonalized glTF VEC4 tangents `(tx, ty, tz, sign)` per vertex."""
    tris = indices.reshape(-1, 3)
    v0, v1, v2 = v[tris[:, 0]], v[tris[:, 1]], v[tris[:, 2]]
    uv0, uv1, uv2 = uv[tris[:, 0]], uv[tris[:, 1]], uv[tris[:, 2]]
    e1, e2 = v1 - v0, v2 - v0
    du1, dv1 = uv1[:, 0] - uv0[:, 0], uv1[:, 1] - uv0[:, 1]
    du2, dv2 = uv2[:, 0] - uv0[:, 0], uv2[:, 1] - uv0[:, 1]
    det = du1 * dv2 - du2 * dv1
    inv = np.where(np.abs(det) > 1e-10, 1.0 / np.where(np.abs(det) > 1e-10, det, 1.0), 0.0)
    t_tri = (e1 * dv2[:, None] - e2 * dv1[:, None]) * inv[:, None]
    b_tri = (e2 * du1[:, None] - e1 * du2[:, None]) * inv[:, None]

    tan1 = np.zeros_like(v, dtype=np.float64)
    tan2 = np.zeros_like(v, dtype=np.float64)
    for c in range(3):
        np.add.at(tan1, tris[:, c], t_tri)
        np.add.at(tan2, tris[:, c], b_tri)

    # Gram-Schmidt orthogonalize against vertex normal
    n_unit = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-8)
    t = tan1 - n_unit * np.einsum('ij,ij->i', n_unit, tan1)[:, None]
    t_norm = np.linalg.norm(t, axis=1, keepdims=True)
    # Fallback perpendicular tangent where UV is degenerate
    fallback_ref = np.where(np.abs(n_unit[:, 0:1]) < 0.9, [1.0, 0.0, 0.0], [0.0, 1.0, 0.0])
    fb = np.cross(n_unit, fallback_ref)
    fb /= np.maximum(np.linalg.norm(fb, axis=1, keepdims=True), 1e-8)
    t_unit = np.where(t_norm > 1e-6, t / np.maximum(t_norm, 1e-8), fb)
    handed = np.where(np.einsum('ij,ij->i', np.cross(n_unit, t_unit), tan2) < 0.0, -1.0, 1.0)
    return np.column_stack([t_unit, handed]).astype(np.float32)


def export_glb(
    name: str,
    parts: dict[str, list[tuple]],
    folder: Path,
    rest: dict[str, tuple[str | None, tuple[float, float, float]]],
    motion,
    *,
    tex_size: int = 1024,
    sockets: list[tuple[str, str, list[float]]] = (),
    attachments: dict[str, tuple[str, bool]] | None = None,
    ice_parts: set[str] | None = None,
    emissive_factor: tuple[float, float, float] = (0.72, 0.54, 0.98),
    has_metal: bool = False,
    extra_meta: dict | None = None,
) -> Path:
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    attachments = attachments or {}
    ice_parts = {'ice'} if ice_parts is None else set(ice_parts)

    nodes, meshes, views, access, clips, images, materials = [], [], [], [], [], [], []
    raw = bytearray()
    bones = list(rest.keys())
    bone_index = {b: i for i, b in enumerate(bones)}

    def blob(data: bytes) -> int:
        views.append(dict(buffer=0, byteOffset=len(raw), byteLength=len(data)))
        raw.extend(data)
        raw.extend(bytes(-len(raw) % 4))
        return len(views) - 1

    def pack(a, kind: int = 5126, bounds: bool = False) -> int:
        a = np.asarray(a, dtype={5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}[kind])
        if not np.isfinite(a).all():
            raise ValueError('Nonfinite accessor value')
        width = a.shape[1] if a.ndim > 1 else 1
        desc = dict(
            bufferView=blob(a.tobytes()),
            count=len(a),
            componentType=kind,
            type={1: 'SCALAR', 2: 'VEC2', 3: 'VEC3', 4: 'VEC4', 16: 'MAT4'}[width],
        )
        if bounds:
            desc.update(
                min=a.reshape(-1, width).min(0).tolist(),
                max=a.reshape(-1, width).max(0).tolist(),
            )
        access.append(desc)
        return len(access) - 1

    def add_child(parent_bone: str, node: dict) -> int:
        idx = len(nodes)
        nodes[bone_index[parent_bone]].setdefault('children', []).append(idx)
        nodes.append(node)
        return idx

    # 1. Skeleton nodes + inverse bind matrices
    inv = []
    for b, (parent, point) in rest.items():
        pt = np.asarray(point, dtype=np.float64)
        bind = np.eye(4)
        bind[:3, 3] = -pt
        inv.append(bind.T.ravel())
        if parent:
            parent_pt = np.asarray(rest[parent][1], dtype=np.float64)
            add_child(parent, dict(name=b, translation=(pt - parent_pt).tolist()))
        else:
            nodes.append(dict(name=b))
    skin = dict(joints=list(range(len(bones))), skeleton=0, inverseBindMatrices=pack(inv))

    # 2. Sockets
    for label, parent_bone, offset in sockets:
        sname = label if label.startswith('socket_') else f'socket_{label}'
        add_child(parent_bone, dict(name=sname, translation=[float(x) for x in offset]))

    # 3. 2D 4-map anime texture atlas (0=color, 1=emit, 2=orm, 3=normal)
    for label, img_arr in atlas(tex_size=tex_size):
        buf = io.BytesIO()
        Image.fromarray(img_arr).save(buf, 'PNG', optimize=True)
        images.append(dict(name=label, mimeType='image/png', bufferView=blob(buf.getvalue())))

    # Material 0: 'body' | Material 1: 'ice' (exact names expected by Three.js creature-material.ts)
    materials.append(dict(
        name='body',
        pbrMetallicRoughness=dict(
            baseColorTexture=dict(index=0),
            roughnessFactor=1.0,
            metallicFactor=1.0 if has_metal else 0.0,
            metallicRoughnessTexture=dict(index=2),
        ),
        normalTexture=dict(index=3, scale=0.85),
        emissiveTexture=dict(index=1),
        emissiveFactor=list(emissive_factor),
    ))
    materials.append(dict(
        name='ice',
        pbrMetallicRoughness=dict(
            baseColorTexture=dict(index=0),
            roughnessFactor=1.0,
            metallicFactor=0.0,
            metallicRoughnessTexture=dict(index=2),
        ),
        normalTexture=dict(index=3, scale=0.75),
        emissiveTexture=dict(index=1),
        emissiveFactor=list(emissive_factor),
    ))

    # 4. Build skinned & attachment meshes
    shells = []
    root_mesh_nodes = []
    total_tris = 0

    for pname, solids in parts.items():
        if not solids:
            continue
        shells.append((pname, len(solids)))
        is_attach = pname in attachments
        is_ice = attachments[pname][1] if is_attach else (pname in ice_parts)
        v, normals, uv, joints, weights = bake_textured(solids, is_ice, bone_index)

        keys = np.column_stack([
            np.round(v, 5), np.round(normals, 4), np.round(uv, 4),
            joints.astype(np.float64), np.round(weights, 3),
        ])
        _, pick, indices = np.unique(keys, axis=0, return_index=True, return_inverse=True)
        v, normals, uv = v[pick], normals[pick], uv[pick]
        joints, weights = joints[pick], weights[pick]

        idx_type = 5123 if len(v) <= 65535 else 5125
        idx_arr = indices.ravel()
        index_acc = pack(idx_arr, idx_type)
        views[access[index_acc]['bufferView']]['target'] = 34963
        tangents = _compute_tangents(v, normals, uv, idx_arr)
        attrs = dict(NORMAL=pack(normals), TANGENT=pack(tangents), TEXCOORD_0=pack(uv))

        mesh_idx = len(meshes)
        if is_attach:
            attach_bone = attachments[pname][0]
            centre = (v.min(0) + v.max(0)) / 2.0
            bone_pos = np.asarray(rest[attach_bone][1], dtype=np.float64)
            add_child(attach_bone, dict(name=pname, mesh=mesh_idx, translation=(centre - bone_pos).tolist()))
            v = v - centre
        else:
            attrs['JOINTS_0'] = pack(joints, 5121)
            attrs['WEIGHTS_0'] = pack(weights, 5126)
            node_idx = len(nodes)
            nodes.append(dict(name=pname, mesh=mesh_idx, skin=0))
            root_mesh_nodes.append(node_idx)

        attrs['POSITION'] = pack(v, bounds=True)
        for attr in attrs.values():
            views[access[attr]['bufferView']]['target'] = 34962

        meshes.append(dict(
            name=pname,
            primitives=[dict(indices=index_acc, attributes=attrs, material=1 if is_ice else 0)],
        ))
        total_tris += len(indices) // 3

    # 5. Animations (30 Hz + exact contact/load keyframes)
    events = {}
    hit_map = getattr(motion, 'HIT', {})
    load_map = getattr(motion, 'LOAD', {})
    loop_set = getattr(motion, 'LOOP', set())

    for clip_name, end in motion.DURATION.items():
        times = list(np.arange(0.0, end - 1e-6, 1.0 / motion.FPS)) + [float(end)]
        if clip_name in hit_map:
            events[clip_name] = dict(
                load=float(load_map[clip_name]),
                contact=float(hit_map[clip_name]),
                end=float(end),
            )
            times = sorted(set(round(t, 6) for t in times + list(events[clip_name].values())))
        else:
            times = sorted(set(round(t, 6) for t in times))

        poses = [motion.pose(clip_name, t) for t in times]
        clock = pack(times, bounds=True)
        channels, samplers = [], []

        for i, b in enumerate(bones[1:], 1):
            for k, path in enumerate(['translation', 'rotation']):
                values = np.array([row[b][k] for row in poses], dtype=np.float64)
                rest_val = nodes[i]['translation'] if k == 0 else [0.0, 0.0, 0.0, 1.0]
                if np.allclose(values, rest_val, atol=1e-6):
                    continue
                if k == 1:
                    for j in range(1, len(values)):
                        if float(values[j - 1] @ values[j]) < 0.0:
                            values[j] *= -1.0
                channels.append(dict(sampler=len(samplers), target=dict(node=i, path=path)))
                samplers.append(dict(input=clock, output=pack(values)))

        clips.append(dict(
            name=clip_name,
            channels=channels,
            samplers=samplers,
            extras=dict(loop=clip_name in loop_set),
        ))

    # 6. Serialize GLB + clips.json
    doc = dict(
        asset=dict(version='2.0', generator='Aster Atelier'),
        scene=0,
        scenes=[dict(nodes=[0, *root_mesh_nodes])],
        nodes=nodes,
        skins=[skin],
        meshes=meshes,
        materials=materials,
        accessors=access,
        images=images,
        textures=[dict(source=i, sampler=0) for i in range(len(images))],
        samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)],
        animations=clips,
        buffers=[dict(byteLength=len(raw))],
        bufferViews=views,
        extras=dict(shells=dict(shells), tex_size=tex_size),
    )
    data = json.dumps(doc, separators=(',', ':')).encode()
    data += b' ' * (-len(data) % 4)
    glb = (
        struct.pack('<4sIII4s', b'glTF', 2, 28 + len(data) + len(raw), len(data), b'JSON')
        + data
        + struct.pack('<I4s', len(raw), b'BIN\0')
        + raw
    )
    out_glb = folder / f'{name}.glb'
    out_glb.write_bytes(glb)

    meta = dict(
        name=name,
        events=events,
        walk_speed=float(getattr(motion, 'WALK_SPEED', 1.0)),
        run_speed=float(getattr(motion, 'RUN_SPEED', getattr(motion, 'WALK_SPEED', 1.0))),
        clips=list(motion.DURATION.keys()),
        loop=sorted(loop_set),
        sockets=[s if s.startswith('socket_') else f'socket_{s}' for s, _, _ in sockets],
        attachments=list(attachments.keys()),
        triangles=int(total_tris),
        bones=len(bones),
        tex_size=tex_size,
        bytes=len(glb),
    )
    if extra_meta:
        meta.update(extra_meta)
    (folder / f'{name}.clips.json').write_text(json.dumps(meta, indent=2) + '\n', encoding='utf8')
    print(f'GLB {name}: {len(glb):,} bytes | {total_tris:,} tris | {len(bones)} bones | {len(clips)} clips | tex={tex_size}px | {sum(c for _, c in shells)} solids')
    return out_glb

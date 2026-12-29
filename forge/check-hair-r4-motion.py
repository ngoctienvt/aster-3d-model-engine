"""Phase 5 supplementary motion & proximity audit (cheek, neck, shoulder, back + rapid head-turn stress).

Complements forge/check-hair-contact.py (vertex-in-body ray test) by also measuring closest
hair-to-body and hair-to-face vertex/triangle clearance on extreme frames and synthetic +-45 deg turns,
excluding intentional scalp/root attachment vertices near the cranium.
"""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / 'forge') not in sys.path:
    sys.path.insert(0, str(ROOT / 'forge'))

from anime_run import safe_name
from hairdeck_eval import audit_hair_glb, compare_identity
from hairdeck_source import PIECE
from rig import NAMES
from verify import decode


def _skin_mesh(v, j, w, mat):
    t = np.einsum('nj,njkl->nkl', w, mat[j])
    return np.einsum('nij,nj->ni', t[:, :3, :3], v) + t[:, :3, 3]


def _pose_matrices(doc, acc, channels, frame, extra_rot=None):
    joints = doc['skins'][0]['joints']
    nodes = doc['nodes']
    inv = acc(doc['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    parents = {child: key for key in joints for child in nodes[key].get('children', []) if child in joints}
    pos = np.stack([np.array(nodes[i].get('translation', [0., 0., 0.])) for i in joints]).astype('float64')
    angles = np.tile([0., 0., 0., 1.], (len(joints), 1))
    scales = np.stack([np.array(nodes[i].get('scale', [1., 1., 1.])) for i in joints])
    for i, attr, vals in channels:
        (pos if attr == 'translation' else angles)[i] = vals[frame]
    if extra_rot:
        for bone_name, rotvec in extra_rot.items():
            idx = NAMES.index(bone_name)
            q = Rotation.from_quat(angles[idx]) * Rotation.from_rotvec(rotvec)
            angles[idx] = q.as_quat()
    mat = np.tile(np.eye(4), (len(joints), 1, 1))
    mat[:, :3, :3] = Rotation.from_quat(angles).as_matrix() * scales[:, None, :]
    mat[:, :3, 3] = pos
    for i in joints:
        if i in parents:
            mat[i] = mat[parents[i]] @ mat[i]
    return mat @ inv


def audit_motion(glb_path):
    glb_path = Path(glb_path)
    doc, acc = decode(glb_path)

    def get_mesh(name):
        m = next(x for x in doc['meshes'] if x['name'] == name)
        vs, js, ws, fs = [], [], [], []
        off = 0
        for p in m['primitives']:
            vp = acc(p['attributes']['POSITION'])
            vs.append(vp)
            js.append(acc(p['attributes']['JOINTS_0']))
            ws.append(acc(p['attributes']['WEIGHTS_0']))
            fs.append(acc(p['indices']).reshape(-1, 3) + off)
            off += len(vp)
        return np.vstack(vs), np.vstack(js), np.vstack(ws), np.vstack(fs)

    body = get_mesh('body')
    head = get_mesh('anime')
    hair = get_mesh(PIECE)

    # Identify non-scalp hair vertices below the cranium (y_bind < 1.56 m) for cheek/neck/shoulder/back audit
    hair_prim = next(x for x in doc['meshes'] if x['name'] == PIECE)['primitives'][0]
    uv2 = acc(hair_prim['attributes']['TEXCOORD_2']) if 'TEXCOORD_2' in hair_prim['attributes'] else None
    is_card = (uv2[:, 1] >= -0.5) if uv2 is not None else np.ones(len(hair[0]), dtype=bool)
    bind_y = hair[0][:, 1]
    bind_z = hair[0][:, 2]
    # Regions in bind space (metres):
    # - cheek_jaw: front sidelocks y in [1.47, 1.59], z > 0.02
    # - neck_shoulder: front/side locks y in [1.38, 1.50], z > -0.05
    # - back_tail: rear ponytail fall y < 1.50, z <= -0.05
    masks = {
        'cheek_jaw': is_card & (bind_y >= 1.47) & (bind_y <= 1.59) & (bind_z > 0.02),
        'neck_shoulder': is_card & (bind_y >= 1.38) & (bind_y <= 1.50) & (bind_z > -0.05),
        'back_tail': is_card & (bind_y < 1.50) & (bind_z <= -0.05),
    }

    # Check skin weight bone assignment breakdown (Mane/Ends vs Head/Neck/Chest)
    j_main = hair[1][np.arange(len(hair[0])), hair[2].argmax(axis=1)]
    bone_counts = {NAMES[int(b)]: int(c) for b, c in zip(*np.unique(j_main, return_counts=True))}

    # Measure minimum clearance & triangle-center proximity across extreme frames + synthetic rapid head turn
    # Using signed-normal penetration proxy against nearest body/face surface vertex
    def body_normals(verts, faces):
        a, b, c = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
        fn = np.cross(b - a, c - a)
        vn = np.zeros_like(verts)
        for k in range(3):
            np.add.at(vn, faces[:, k], fn)
        return vn / np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-10)

    report = {'bone_counts': bone_counts, 'clips': {}, 'synthetic_stress': {}}
    sample_frames = (0, 12, 24, 36)
    for clip in doc['animations']:
        channels = []
        for row in clip['channels']:
            s = clip['samplers'][row['sampler']]
            channels.append((row['target']['node'], row['target']['path'], acc(s['output'])))
        clip_res = {}
        for rname, rmask in masks.items():
            worst_pen_mm = 0.0
            min_clear_mm = 999.0
            worst_frame = 0
            if rmask.any():
                for fr in sample_frames:
                    mat = _pose_matrices(doc, acc, channels, fr)
                    hv = _skin_mesh(hair[0], hair[1], hair[2], mat)[rmask]
                    target = head if rname == 'cheek_jaw' else body
                    tv = _skin_mesh(target[0], target[1], target[2], mat)
                    tn = body_normals(tv, target[3])
                    tree = cKDTree(tv)
                    dists, idxs = tree.query(hv, k=1)
                    signed = np.einsum('ij,ij->i', hv - tv[idxs], tn[idxs]) * 1000.0
                    # Only count vertices within 8 mm of surface whose signed projection is inward
                    near = (dists * 1000.0) < 8.0
                    pen = float(np.max(np.where(near & (signed < 0), -signed, 0.0)))
                    clr = float(dists.min() * 1000.0)
                    if pen > worst_pen_mm:
                        worst_pen_mm = pen
                        worst_frame = fr
                    min_clear_mm = min(min_clear_mm, clr)
            clip_res[rname] = {
                'vertices_checked': int(rmask.sum()),
                'min_dist_mm': round(min_clear_mm, 2) if rmask.any() else None,
                'max_surface_overlap_mm': round(worst_pen_mm, 2),
                'worst_frame': worst_frame,
            }
        report['clips'][clip['name']] = clip_res

    # Synthetic controlled rapid-turn stress test (+-45 deg Head yaw, +-15 deg Neck yaw)
    idle_clip = next(c for c in doc['animations'] if c['name'] == 'Idle')
    idle_ch = [(r['target']['node'], r['target']['path'], acc(idle_clip['samplers'][r['sampler']]['output']))
               for r in idle_clip['channels']]
    for label, yaw_deg in (('turn_left_45', 45.0), ('turn_right_45', -45.0)):
        rad = np.radians(yaw_deg)
        mat = _pose_matrices(doc, acc, idle_ch, 0, extra_rot={'Head': [0.0, rad * 0.72, 0.0], 'Neck': [0.0, rad * 0.28, 0.0]})
        hv_all = _skin_mesh(hair[0], hair[1], hair[2], mat)
        bv = _skin_mesh(body[0], body[1], body[2], mat)
        bn = body_normals(bv, body[3])
        tree = cKDTree(bv)
        stress = {}
        for rname in ('neck_shoulder', 'back_tail'):
            rmask = masks[rname]
            hv = hv_all[rmask]
            dists, idxs = tree.query(hv, k=1)
            signed = np.einsum('ij,ij->i', hv - bv[idxs], bn[idxs]) * 1000.0
            near = (dists * 1000.0) < 8.0
            pen = float(np.max(np.where(near & (signed < 0), -signed, 0.0)))
            stress[rname] = {'min_dist_mm': round(float(dists.min() * 1000.0), 2), 'max_surface_overlap_mm': round(pen, 2)}
        report['synthetic_stress'][label] = stress
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('name', type=safe_name)
    args = p.parse_args()
    glb = ROOT / 'results' / args.name / 'v1' / 'character.glb'
    _, same = compare_identity(glb)
    mesh = audit_hair_glb(glb)
    motion = audit_motion(glb)
    out = {'name': args.name, 'identity_same_as_r3': same, 'mesh_audit': mesh, 'motion_audit': motion}
    dest = glb.with_name('hair-motion-audit.json')
    dest.write_text(json.dumps(out, indent=2), encoding='utf8')
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()

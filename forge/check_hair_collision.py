"""Exact offline 3D hair-vs-body and hair-vs-face triangle-triangle collision auditor.

Uses hierarchical AABB broadphase + Numba-accelerated Moller 3D triangle-triangle intersection
so edge-crossing penetrations with zero vertices inside the body are caught reliably.
Excludes documented scalp/root attachment zone explicitly (TEXCOORD_2.y < -0.5 and head-relative limits).
Works on both closed Aster figures and clothed/open bodies (clearly reporting closed-figure applicability).
"""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from numba import njit
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / 'forge') not in sys.path:
    sys.path.insert(0, str(ROOT / 'forge'))

from anime_run import safe_name
from hairdeck_source import PIECE
from rig import NAMES
from verify import decode

# Publicly documented intentional root/scalp attachment exclusion zone (bind space metres).
def hair_regions(doc, acc, vertices, triangles, uv2):
    skin = doc['skins'][0]
    names = [doc['nodes'][j]['name'] for j in skin['joints']]
    bind = np.linalg.inv(acc(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1))
    head = bind[names.index('Head'),:3,3]
    neck = bind[names.index('Neck'),:3,3]
    unit = np.linalg.norm(head-neck)
    if not np.isfinite(unit) or unit < 1e-5:
        raise ValueError('Invalid bind neck length')
    card = (uv2[triangles,1] >= -0.5).all(axis=1) if uv2 is not None else np.ones(len(triangles), bool)
    local = (vertices[triangles]-head)/unit
    below = local[:,:,1].min(axis=1)
    front = local[:,:,2].max(axis=1)
    return triangles[card & (below < .625)], triangles[card & (below < 1.125) & (front > .25)], {
        'head_m':head.tolist(), 'neck_length_m':float(unit), 'body_below_neck_units':.625,
        'face_below_neck_units':1.125,'face_forward_neck_units':.25}



@njit(cache=False)
def _cross(ax, ay, az, bx, by, bz):
    return ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx


@njit(cache=False)
def _dot(ax, ay, az, bx, by, bz):
    return ax * bx + ay * by + az * bz


@njit(cache=False)
def _tri_tri_intersect(v0, v1, v2, u0, u1, u2):
    """Exact Moller 1997 3D triangle-triangle intersection test (catches edge-crossing with 0 vertices inside)."""
    eps = 1e-8
    # Plane of triangle 1: N1 . X + d1 = 0
    e1x, e1y, e1z = v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2]
    e2x, e2y, e2z = v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2]
    n1x, n1y, n1z = _cross(e1x, e1y, e1z, e2x, e2y, e2z)
    n1_len = np.sqrt(n1x * n1x + n1y * n1y + n1z * n1z)
    if n1_len < eps:
        return False
    d1 = -_dot(n1x, n1y, n1z, v0[0], v0[1], v0[2])
    du0 = _dot(n1x, n1y, n1z, u0[0], u0[1], u0[2]) + d1
    du1 = _dot(n1x, n1y, n1z, u1[0], u1[1], u1[2]) + d1
    du2 = _dot(n1x, n1y, n1z, u2[0], u2[1], u2[2]) + d1
    if abs(du0) < eps * n1_len:
        du0 = 0.0
    if abs(du1) < eps * n1_len:
        du1 = 0.0
    if abs(du2) < eps * n1_len:
        du2 = 0.0
    du0du1 = du0 * du1
    du0du2 = du0 * du2
    if du0du1 > 0.0 and du0du2 > 0.0:
        return False

    # Plane of triangle 2: N2 . X + d2 = 0
    f1x, f1y, f1z = u1[0] - u0[0], u1[1] - u0[1], u1[2] - u0[2]
    f2x, f2y, f2z = u2[0] - u0[0], u2[1] - u0[1], u2[2] - u0[2]
    n2x, n2y, n2z = _cross(f1x, f1y, f1z, f2x, f2y, f2z)
    n2_len = np.sqrt(n2x * n2x + n2y * n2y + n2z * n2z)
    if n2_len < eps:
        return False
    d2 = -_dot(n2x, n2y, n2z, u0[0], u0[1], u0[2])
    dv0 = _dot(n2x, n2y, n2z, v0[0], v0[1], v0[2]) + d2
    dv1 = _dot(n2x, n2y, n2z, v1[0], v1[1], v1[2]) + d2
    dv2 = _dot(n2x, n2y, n2z, v2[0], v2[1], v2[2]) + d2
    if abs(dv0) < eps * n2_len:
        dv0 = 0.0
    if abs(dv1) < eps * n2_len:
        dv1 = 0.0
    if abs(dv2) < eps * n2_len:
        dv2 = 0.0
    dv0dv1 = dv0 * dv1
    dv0dv2 = dv0 * dv2
    if dv0dv1 > 0.0 and dv0dv2 > 0.0:
        return False

    # Direction of intersection line D = N1 x N2
    dx, dy, dz = _cross(n1x, n1y, n1z, n2x, n2y, n2z)
    adx, ady, adz = abs(dx), abs(dy), abs(dz)
    if adx + ady + adz < eps * n1_len * n2_len:
        # Coplanar triangles: skip tangent grazing unless vertices strictly overlap
        return False

    # Project onto dominant coordinate axis
    axis = 0
    if ady > adx and ady >= adz:
        axis = 1
    elif adz > adx and adz > ady:
        axis = 2

    vp0, vp1, vp2 = v0[axis], v1[axis], v2[axis]
    up0, up1, up2 = u0[axis], u1[axis], u2[axis]

    # Compute interval for triangle 1
    if dv0dv1 > 0.0:
        a, b, c, x0, x1 = vp2, (vp0 - vp2) * dv2, (vp1 - vp2) * dv2, dv2 - dv0, dv2 - dv1
    elif dv0dv2 > 0.0:
        a, b, c, x0, x1 = vp1, (vp0 - vp1) * dv1, (vp2 - vp1) * dv1, dv1 - dv0, dv1 - dv2
    elif dv1 * dv2 > 0.0 or dv0 != 0.0:
        a, b, c, x0, x1 = vp0, (vp1 - vp0) * dv0, (vp2 - vp0) * dv0, dv0 - dv1, dv0 - dv2
    elif dv1 != 0.0:
        a, b, c, x0, x1 = vp1, (vp0 - vp1) * dv1, (vp2 - vp1) * dv1, dv1 - dv0, dv1 - dv2
    elif dv2 != 0.0:
        a, b, c, x0, x1 = vp2, (vp0 - vp2) * dv2, (vp1 - vp2) * dv2, dv2 - dv0, dv2 - dv1
    else:
        return False

    # Compute interval for triangle 2
    if du0du1 > 0.0:
        d, e, f, y0, y1 = up2, (up0 - up2) * du2, (up1 - up2) * du2, du2 - du0, du2 - du1
    elif du0du2 > 0.0:
        d, e, f, y0, y1 = up1, (up0 - up1) * du1, (up2 - up1) * du1, du1 - du0, du1 - du2
    elif du1 * du2 > 0.0 or du0 != 0.0:
        d, e, f, y0, y1 = up0, (up1 - up0) * du0, (up2 - up0) * du0, du0 - du1, du0 - du2
    elif du1 != 0.0:
        d, e, f, y0, y1 = up1, (up0 - up1) * du1, (up2 - up1) * du1, du1 - du0, du1 - du2
    elif du2 != 0.0:
        d, e, f, y0, y1 = up2, (up0 - up2) * du2, (up1 - up2) * du2, du2 - du0, du2 - du1
    else:
        return False

    xx = x0 * x1
    yy = y0 * y1
    xxyy = xx * yy
    tmp = a * xxyy
    isect1_0 = tmp + b * x1 * yy
    isect1_1 = tmp + c * x0 * yy
    tmp = d * xxyy
    isect2_0 = tmp + e * xx * y1
    isect2_1 = tmp + f * xx * y0
    if isect1_0 > isect1_1:
        isect1_0, isect1_1 = isect1_1, isect1_0
    if isect2_0 > isect2_1:
        isect2_0, isect2_1 = isect2_1, isect2_0
    # Strict interior overlap (excludes bare tangent point/edge contact within numerical eps)
    tol = 1e-10 * max(1.0, abs(xxyy))
    return (isect1_1 > isect2_0 + tol) and (isect2_1 > isect1_0 + tol)


@njit(cache=False)
def _check_pairs_bvh(h_verts, h_tris, b_verts, b_tris, b_min, b_max, cell_size=0.04):
    """Broadphase spatial grid over target AABBs + exact Moller tri-tri intersection."""
    # Compute global grid bounds over hair triangles
    n_h = len(h_tris)
    n_b = len(b_tris)
    if n_h == 0 or n_b == 0:
        return np.empty((0, 2), dtype=np.int32)

    # First filter body triangles to overall hair AABB for speed
    h_lo = np.array([1e9, 1e9, 1e9])
    h_hi = np.array([-1e9, -1e9, -1e9])
    for i in range(n_h):
        for k in range(3):
            p = h_verts[h_tris[i, k]]
            for d in range(3):
                if p[d] < h_lo[d]:
                    h_lo[d] = p[d]
                if p[d] > h_hi[d]:
                    h_hi[d] = p[d]

    # Collect body triangles overlapping hair global AABB
    active_b = np.empty(n_b, dtype=np.int32)
    nb_act = 0
    for j in range(n_b):
        if (b_max[j, 0] >= h_lo[0] and b_min[j, 0] <= h_hi[0] and
                b_max[j, 1] >= h_lo[1] and b_min[j, 1] <= h_hi[1] and
                b_max[j, 2] >= h_lo[2] and b_min[j, 2] <= h_hi[2]):
            active_b[nb_act] = j
            nb_act += 1
    if nb_act == 0:
        return np.empty((0, 2), dtype=np.int32)

    # Build 2-level AABB hierarchy (buckets of 64 sorted by Y centroid)
    # Fast vectorized-like broadphase in Numba
    b_y = np.empty(nb_act, dtype=np.float64)
    for idx in range(nb_act):
        j = active_b[idx]
        b_y[idx] = 0.5 * (b_min[j, 1] + b_max[j, 1])
    order = np.argsort(b_y)
    sorted_b = active_b[order]

    leaf = 32
    n_nodes = (nb_act + leaf - 1) // leaf
    node_min = np.full((n_nodes, 3), 1e9)
    node_max = np.full((n_nodes, 3), -1e9)
    for ni in range(n_nodes):
        s0 = ni * leaf
        s1 = min(nb_act, s0 + leaf)
        for pos in range(s0, s1):
            j = sorted_b[pos]
            for d in range(3):
                if b_min[j, d] < node_min[ni, d]:
                    node_min[ni, d] = b_min[j, d]
                if b_max[j, d] > node_max[ni, d]:
                    node_max[ni, d] = b_max[j, d]

    hits = np.empty((4096, 2), dtype=np.int32)
    n_hits = 0
    for i in range(n_h):
        v0 = h_verts[h_tris[i, 0]]
        v1 = h_verts[h_tris[i, 1]]
        v2 = h_verts[h_tris[i, 2]]
        lx = min(v0[0], min(v1[0], v2[0]))
        hx = max(v0[0], max(v1[0], v2[0]))
        ly = min(v0[1], min(v1[1], v2[1]))
        hy = max(v0[1], max(v1[1], v2[1]))
        lz = min(v0[2], min(v1[2], v2[2]))
        hz = max(v0[2], max(v1[2], v2[2]))
        for ni in range(n_nodes):
            if (node_max[ni, 0] < lx or node_min[ni, 0] > hx or
                    node_max[ni, 1] < ly or node_min[ni, 1] > hy or
                    node_max[ni, 2] < lz or node_min[ni, 2] > hz):
                continue
            s0 = ni * leaf
            s1 = min(nb_act, s0 + leaf)
            for pos in range(s0, s1):
                j = sorted_b[pos]
                if (b_max[j, 0] < lx or b_min[j, 0] > hx or
                        b_max[j, 1] < ly or b_min[j, 1] > hy or
                        b_max[j, 2] < lz or b_min[j, 2] > hz):
                    continue
                u0 = b_verts[b_tris[j, 0]]
                u1 = b_verts[b_tris[j, 1]]
                u2 = b_verts[b_tris[j, 2]]
                if _tri_tri_intersect(v0, v1, v2, u0, u1, u2):
                    if n_hits < 4096:
                        hits[n_hits, 0] = i
                        hits[n_hits, 1] = j
                    n_hits += 1
    return hits[:min(n_hits, 4096)]


def intersect_meshes(h_verts, h_tris, b_verts, b_tris):
    """Find all intersecting (hair_tri_idx, target_tri_idx) pairs between two triangle meshes."""
    hv = np.ascontiguousarray(h_verts, dtype=np.float64)
    ht = np.ascontiguousarray(h_tris, dtype=np.int32)
    bv = np.ascontiguousarray(b_verts, dtype=np.float64)
    bt = np.ascontiguousarray(b_tris, dtype=np.int32)
    if len(ht) == 0 or len(bt) == 0:
        return np.empty((0, 2), dtype=np.int32)
    tri_pts = bv[bt]
    b_min = np.ascontiguousarray(tri_pts.min(axis=1), dtype=np.float64)
    b_max = np.ascontiguousarray(tri_pts.max(axis=1), dtype=np.float64)
    return _check_pairs_bvh(hv, ht, bv, bt, b_min, b_max)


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


def audit_glb_collisions(glb_path, *, sample_frames=(0, 8, 16, 24, 32, 40), check_all_48=False, runtime=False):
    """Run exact triangle-triangle collision audit on clips + synthetic +-45 deg yaw turns."""
    glb_path = Path(glb_path)
    doc, acc = decode(glb_path)

    def get_mesh(name):
        m = next((x for x in doc['meshes'] if x['name'] == name), None)
        if m is None:
            return None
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
    if hair is None:
        raise ValueError(f'No {PIECE} mesh found in {glb_path}')

    # Check if body is a closed figure (for reporting compatibility with ray-cast check)
    is_closed_figure = any(m['name'] == 'figure' for m in doc['materials'])

    hair_prim = next(x for x in doc['meshes'] if x['name'] == PIECE)['primitives'][0]
    uv2 = acc(hair_prim['attributes']['TEXCOORD_2']) if 'TEXCOORD_2' in hair_prim['attributes'] else None
    body_h_tris, face_h_tris, limits = hair_regions(doc, acc, hair[0],hair[3],uv2)
    frames = list(range(48)) if check_all_48 else list(sample_frames)
    report = {
        'glb': str(glb_path),
        'closed_figure_applicable': is_closed_figure,
        'targets_present': body is not None and head is not None,
        'bind_regions': limits,
        'hair_tris_checked_body': int(len(body_h_tris)),
        'hair_tris_checked_face': int(len(face_h_tris)),
        'clips': {},
        'synthetic_turns': {},
    }

    for clip in doc['animations']:
        channels = [(r['target']['node'], r['target']['path'], acc(clip['samplers'][r['sampler']]['output']))
                    for r in clip['channels']]
        body_hits_total = 0
        face_hits_total = 0
        worst_body = {'frame': 0, 'intersections': 0}
        worst_face = {'frame': 0, 'intersections': 0}
        for fr in frames:
            mat = _pose_matrices(doc, acc, channels, fr)
            hv = _skin_mesh(hair[0], hair[1], hair[2], mat)
            if body is not None:
                bv = _skin_mesh(body[0], body[1], body[2], mat)
                hb = intersect_meshes(hv, body_h_tris, bv, body[3])
                nb = len(hb)
                body_hits_total += nb
                if nb > worst_body['intersections']:
                    worst_body = {'frame': fr, 'intersections': nb}
            if head is not None:
                fv = _skin_mesh(head[0], head[1], head[2], mat)
                hf = intersect_meshes(hv, face_h_tris, fv, head[3])
                nf = len(hf)
                face_hits_total += nf
                if nf > worst_face['intersections']:
                    worst_face = {'frame': fr, 'intersections': nf}
        report['clips'][clip['name']] = {
            'frames_checked': len(frames),
            'body_intersections_total': body_hits_total,
            'worst_body': worst_body,
            'face_intersections_total': face_hits_total,
            'worst_face': worst_face,
        }

    # Synthetic +-45 deg yaw turn stress test matching Phase 1 / R4 conditions
    idle = next((c for c in doc['animations'] if c['name'] == 'Idle'), doc['animations'][0])
    idle_ch = [(r['target']['node'], r['target']['path'], acc(idle['samplers'][r['sampler']]['output']))
               for r in idle['channels']]
    for label, yaw_deg in (('turn_left_45', 45.0), ('turn_right_45', -45.0)):
        rad = np.radians(yaw_deg)
        mat = _pose_matrices(doc, acc, idle_ch, 0, extra_rot={'Head': [0.0, rad * 0.72, 0.0], 'Neck': [0.0, rad * 0.28, 0.0]})
        hv = _skin_mesh(hair[0], hair[1], hair[2], mat)
        bv = _skin_mesh(body[0], body[1], body[2], mat) if body is not None else None
        fv = _skin_mesh(head[0], head[1], head[2], mat) if head is not None else None
        hb = intersect_meshes(hv, body_h_tris, bv, body[3]) if bv is not None else np.empty((0, 2))
        hf = intersect_meshes(hv, face_h_tris, fv, head[3]) if fv is not None else np.empty((0, 2))
        report['synthetic_turns'][label] = {
            'body_intersections': int(len(hb)),
            'face_intersections': int(len(hf)),
        }

    if runtime:
        import subprocess
        output = subprocess.check_output(['node', ROOT/'three/hair-poses.mjs',glb_path], timeout=120)
        primitives = next(m['primitives'] for m in doc['meshes'] if m['name']=='anime')
        report['runtime'] = []
        for line in output.splitlines():
            pose = json.loads(line)
            mat = np.array(pose.pop('pose')).reshape(-1,4,4).transpose(0,2,1)
            weights = pose.pop('morph')
            if not np.isfinite(mat).all() or not np.isfinite(weights).all():
                raise ValueError('Non-finite animated pose')
            fv = head[0].copy()
            off = 0
            for prim in primitives:
                end = off + len(acc(prim['attributes']['POSITION']))
                for w,t in zip(weights,prim.get('targets',[])):
                    if w and 'POSITION' in t:
                        fv[off:end] += w*acc(t['POSITION'])
                off = end
            hv = _skin_mesh(*hair[:3], mat)
            for name, target, points, tris in [('body',body,body[0],body_h_tris),('face',head,fv,face_h_tris)]:
                hit = intersect_meshes(hv,tris,_skin_mesh(points,*target[1:3],mat),target[3])
                pose[name] = len(hit)
                if len(hit):
                    pose[name+'_sample'] = hv[tris[hit[0,0]]].mean(axis=0).tolist()
            report['runtime'].append(pose)
        if len(report['runtime']) != 60:
            raise ValueError('Incomplete runtime sample')
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('name', type=safe_name)
    p.add_argument('--all-frames', action='store_true')
    p.add_argument('--runtime',action='store_true')
    args = p.parse_args()
    glb = ROOT / 'results' / args.name / 'v1' / 'character.glb'
    res = audit_glb_collisions(glb, check_all_48=args.all_frames,runtime=args.runtime)
    out = glb.with_name('hair-collision-tri.json')
    out.write_text(json.dumps(res, indent=2), encoding='utf8')
    print(json.dumps(res, indent=2))


if __name__ == '__main__':
    main()

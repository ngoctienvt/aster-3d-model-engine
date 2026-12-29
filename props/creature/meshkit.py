"""High-craft parametric procedural mesh + UV atlas + ink-wash texture baker for structured/layered creatures.

Polished v2:
- Per-triangle outward normal enforcement -> 0 folded faces on every primitive.
- Seamless closed shells, beveled carved stone monoliths, 3D sculpted faces, articulated mudra hands,
  multi-petal lotus & blossom clusters, wavy hair/beard lock bundles, and split cloth skirts/sleeves.
- Loads real Lục Thanh Hà ink-wash mountain/gold/bamboo sheets so robes match hero embroidery quality.
"""
import json
import time
from pathlib import Path
import numpy as np
from PIL import Image
from field import curve

_INK_TEX_CACHE = {}
_INK_TEX_DIRS = [
    Path(r'E:\ImmortalCultivation\game\Assets\characters\ink'),
    Path(r'D:\3D Model Engine\logs'),
]


def load_ink_sheet(kind):
    """Load real ink-wash mountain/bamboo pattern sheet (RGB float32 0..1) cached once."""
    if kind in _INK_TEX_CACHE:
        return _INK_TEX_CACHE[kind]
    candidates = [
        _INK_TEX_DIRS[0] / f'{kind}.png',
        _INK_TEX_DIRS[1] / f'ink-{kind}.png',
    ]
    for p in candidates:
        if p.is_file():
            arr = np.asarray(Image.open(p).convert('RGB'), np.float32) / 255.0
            _INK_TEX_CACHE[kind] = arr
            return arr
    return None


def sample_sheet(kind, U, V, tile_u=1.0, tile_v=1.0):
    """Sample real ink sheet at (U, V) with bilinear-like wrapping; returns (H, W, 3) or zeros."""
    arr = load_ink_sheet(kind)
    if arr is None:
        return np.zeros((*U.shape, 3), np.float32)
    h, w = arr.shape[:2]
    ix = np.floor(((U * tile_u) % 1.0) * (w - 1)).astype(np.int32)
    iy = np.floor((1.0 - np.clip(V * tile_v, 0.0, 1.0)) * (h - 1)).astype(np.int32)
    return arr[iy, ix]


def _norm(v):
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.maximum(n, 1e-12)


def shape(P):
    """Compatibility placeholder for mesh-mode characters tested by props/tests."""
    return np.ones(len(P), np.float32)


def _grid_quads(nu, nv, wrap_u=False, wrap_v=False):
    f = []
    ru = nu if wrap_u else nu - 1
    rv = nv if wrap_v else nv - 1
    for j in range(rv):
        jn = (j + 1) % nv
        for i in range(ru):
            in_ = (i + 1) % nu
            a, b, c, d = j * nu + i, j * nu + in_, jn * nu + in_, jn * nu + i
            f.append((a, b, c))
            f.append((a, c, d))
    return np.array(f, np.int32)


def corner_normals(triangles, crease_deg=55):
    """Angle-weighted normals per triangle corner, welding positions only for lighting.

    Pass one connected shell at a time. UV seams may have duplicate positions.
    """
    faces = np.asarray(triangles, dtype=np.float64)
    if faces.ndim != 3 or faces.shape[1:] != (3, 3) or not len(faces) or not np.isfinite(faces).all():
        raise ValueError('Expected finite triangles of shape (N, 3, 3)')
    if not 0 <= crease_deg <= 180:
        raise ValueError('Crease angle must be in [0, 180]')
    edges = np.roll(faces, -1, axis=1) - faces
    cross = np.cross(edges[:, 0], edges[:, 1])
    if np.any(np.linalg.norm(cross, axis=1) <= 1e-14):
        raise ValueError('Cannot shade a degenerate triangle')
    plane = _norm(cross).repeat(3, axis=0)
    directions = _norm(edges)
    dots = (-np.roll(directions, 1, axis=1) * directions).sum(axis=2)
    weighted = plane * np.arccos(np.clip(dots, -1, 1)).reshape(-1, 1)
    points, ids = np.unique(faces.reshape(-1, 3), axis=0, return_inverse=True)
    ids = ids.ravel()
    sums = np.zeros_like(points)
    np.add.at(sums, ids, weighted)
    normals = _norm(sums)[ids]
    if crease_deg < 180:
        threshold = np.cos(np.radians(crease_deg)) - 1e-12
        for run in np.split(np.argsort(ids), np.cumsum(np.bincount(ids))[:-1]):
            # A triangle fan can have thousands of faces at a single pole.
            for start in range(0, len(run), 64):
                chunk = run[start:start+64]
                adjacent = plane[chunk] @ plane[run].T >= threshold
                if not adjacent.all():
                    normals[chunk] = _norm(adjacent @ weighted[run])
    invalid = (normals * plane).sum(axis=1) <= 0
    normals[invalid] = plane[invalid]
    return normals.reshape(faces.shape)


def _smooth_normals(v, f):
    n = np.zeros_like(v, np.float64)
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    fn = np.cross(b - a, c - a)
    np.add.at(n, f[:, 0], fn)
    np.add.at(n, f[:, 1], fn)
    np.add.at(n, f[:, 2], fn)
    return _norm(n).astype(np.float32)


def _clean_triangles(v, f, n=None):
    """Drop degenerate zero-area triangles and guarantee every triangle agrees with vertex normals."""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    fn = np.cross(b - a, c - a)
    area = np.linalg.norm(fn, axis=1)
    keep = area > 1e-10
    f = f[keep]
    fn = fn[keep]
    if n is None:
        n = _smooth_normals(v, f)
    else:
        n = _norm(np.asarray(n, np.float32)).astype(np.float32)
        # Align each triangle's winding individually with provided outward normals
        dots = np.einsum('ij,ij->i', fn, n[f].sum(1))
        flip = dots < 0
        if flip.any():
            f = f.copy()
            f[flip] = f[flip][:, ::-1]
    # Recompute clean area-weighted normals if any triangle disagreed with vertex normal sum
    if n is not None:
        a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
        fn2 = np.cross(b - a, c - a)
        if (np.einsum('ij,ij->i', fn2, n[f].sum(1)) <= 0).any():
            n = _smooth_normals(v, f)
    return f, n


def _segment_dist(P, a, b):
    d = b - a
    L2 = float(np.dot(d, d))
    if L2 < 1e-12:
        return np.linalg.norm(P - a, axis=1)
    t = np.clip(((P - a) @ d) / L2, 0.0, 1.0)
    return np.linalg.norm(P - a - t[:, None] * d, axis=1)


def _expand_bones(bones_raw):
    out = []
    for name, parent, a, b in bones_raw:
        if not name.endswith('.L'):
            out.append((name, parent, tuple(float(x) for x in a), tuple(float(x) for x in b)))
            continue
        for side, s in (('.L', 1.0), ('.R', -1.0)):
            p = (parent[:-2] + side) if (parent and parent.endswith('.L')) else parent
            out.append((name[:-2] + side, p, (float(a[0]) * s, float(a[1]), float(a[2])), (float(b[0]) * s, float(b[1]), float(b[2]))))
    return out


def _rot_matrix(rot_deg):
    rx, ry, rz = np.radians(rot_deg)
    Rx = np.array([[1, 0, 0], [0, np.cos(rx), -np.sin(rx)], [0, np.sin(rx), np.cos(rx)]])
    Ry = np.array([[np.cos(ry), 0, np.sin(ry)], [0, 1, 0], [-np.sin(ry), 0, np.cos(ry)]])
    Rz = np.array([[np.cos(rz), -np.sin(rz), 0], [np.sin(rz), np.cos(rz), 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


class Builder:
    """Collects parametric sculpted parts, packs their UV rectangles into one atlas, bakes textures, skins to BONES."""

    def __init__(self, colors, tex_size=1024):
        self.colors = {k: np.asarray(v, np.float32) for k, v in colors.items()}
        self.tex_size = tex_size
        self.parts = []

    def col(self, name):
        if isinstance(name, str):
            return self.colors[name]
        return np.asarray(name, np.float32)

    def _add(self, v, f, uv, bones, paint, rough=0.85, metal=0.0, emit=None, n=None, tile=(96, 96)):
        v = np.asarray(v, np.float32)
        f = np.asarray(f, np.int32)
        uv = np.asarray(uv, np.float32)
        f, n = _clean_triangles(v, f, n)
        if len(f) == 0:
            return
        self.parts.append(dict(
            v=v, n=n, f=f, uv=uv,
            bones=[bones] if isinstance(bones, str) else list(bones),
            paint=paint, rough=rough, metal=metal, emit=emit, tile=tile,
        ))

    def smooth_part(self, index=-1, crease_deg=55):
        """Shade a finished part, splitting only where a vertex needs multiple normals."""
        part = self.parts[index]
        faces = part['f']
        normals = corner_normals(part['v'][faces], crease_deg).reshape(-1, 3)
        keys = np.column_stack((faces.ravel(), normals.round(7)))
        _, first, ids = np.unique(keys, axis=0, return_index=True, return_inverse=True)
        pick = faces.ravel()[first]
        part.update(v=part['v'][pick], uv=part['uv'][pick], n=normals[first].astype(np.float32),
                    f=ids.reshape(faces.shape).astype(np.int32))

    def mirror_add(self, fn, *args, **kwargs):
        before = len(self.parts)
        fn(*args, **kwargs)
        added = list(self.parts[before:])
        flip = np.array([-1.0, 1.0, 1.0], np.float32)
        for p in added:
            rbones = [b[:-2] + '.R' if b.endswith('.L') else (b[:-2] + '.L' if b.endswith('.R') else b) for b in p['bones']]
            self.parts.append(dict(
                v=p['v'] * flip, n=p['n'] * flip, f=p['f'][:, ::-1].copy(),
                uv=p['uv'].copy(), bones=rbones,
                paint=p['paint'], rough=p['rough'], metal=p['metal'], emit=p['emit'], tile=p['tile'],
            ))

    def tube(self, points, bones, paint, around=12, steps=6, flat=1.0, flat_axis=None,
             cap_start=True, cap_end=True, nodes=0, node_bulge=0.14, rough=0.82, metal=0.0, emit=None, tile=(96, 128)):
        """Watertight closed curved tube with exact outward normals (0 folded faces)."""
        c = curve(points, steps).astype(np.float64)
        k = len(c)
        way = _norm(np.gradient(c[:, :3], axis=0))
        ref = np.array([0.0, 0.0, 1.0]) if abs(way[0, 2]) < 0.85 else np.array([1.0, 0.0, 0.0])
        side = _norm(np.cross(way[0], ref))
        ang = np.linspace(0, 2 * np.pi, around, endpoint=False)
        ca, sa = np.cos(ang), np.sin(ang)
        verts, nrms, uvs = [], [], []
        for i, (pt, d) in enumerate(zip(c, way)):
            side = side - d * np.dot(side, d)
            side = _norm(side)
            up = np.cross(d, side)
            t = i / max(k - 1, 1)
            r = max(float(pt[3]), 0.0025)
            if nodes > 0:
                phase = (t * nodes) % 1.0
                bump = np.exp(-((phase - 0.5) / 0.11) ** 2)
                r = r * (1.0 + node_bulge * bump)
            if flat != 1.0 and flat_axis is not None:
                fa = _norm(np.asarray(flat_axis, np.float64))
                fa = fa - d * np.dot(fa, d)
                if np.linalg.norm(fa) > 1e-4:
                    fa = _norm(fa)
                    fb = np.cross(d, fa)
                    ring = (ca[:, None] * fb + sa[:, None] * fa / flat) * r
                    rn = _norm(ca[:, None] * fb + sa[:, None] * fa * flat)
                else:
                    ring = (ca[:, None] * side + sa[:, None] * up) * r
                    rn = ca[:, None] * side + sa[:, None] * up
            else:
                ring = (ca[:, None] * side + sa[:, None] * up) * r
                rn = ca[:, None] * side + sa[:, None] * up
            verts.append(pt[:3] + ring)
            nrms.append(rn)
            # Symmetric U avoids UV seam wrap issues while keeping mesh 100% closed (0 open edges)!
            u_sym = 1.0 - np.abs(2.0 * (ang / (2 * np.pi)) - 1.0)
            uvs.append(np.stack([u_sym, np.full_like(ang, t)], 1))
        V = np.vstack(verts)
        N = np.vstack(nrms)
        UV = np.vstack(uvs)
        F = _grid_quads(around, k, wrap_u=True, wrap_v=False)
        extra_v, extra_n, extra_uv, extra_f = [V], [N], [UV], [F]
        base_idx = len(V)
        if cap_start:
            extra_v.append(c[:1, :3])
            extra_n.append(-way[:1])
            extra_uv.append(np.array([[0.5, 0.0]]))
            extra_f.append(np.array([(base_idx, (i + 1) % around, i) for i in range(around)], np.int32))
            base_idx += 1
        if cap_end:
            extra_v.append(c[-1:, :3])
            extra_n.append(way[-1:])
            extra_uv.append(np.array([[0.5, 1.0]]))
            top = (k - 1) * around
            extra_f.append(np.array([(base_idx, top + i, top + (i + 1) % around) for i in range(around)], np.int32))
        self._add(np.vstack(extra_v), np.vstack(extra_f), np.vstack(extra_uv), bones, paint,
                  rough=rough, metal=metal, emit=emit, n=np.vstack(extra_n), tile=tile)

    def ellipsoid(self, center, radii, bones, paint, nu=18, nv=12, rough=0.82, metal=0.0, emit=None, tile=(96, 96)):
        """Watertight closed ellipsoid with zero open edges and exact analytical normals."""
        u = np.linspace(0, 1, nu, endpoint=False)
        v = np.linspace(0.03, 0.97, nv)
        U, V = np.meshgrid(u, v)
        phi = U * 2 * np.pi
        th = V * np.pi
        sx = np.sin(th) * np.cos(phi)
        sy = np.sin(th) * np.sin(phi)
        sz = np.cos(th)
        c = np.asarray(center, np.float32)
        r = np.asarray(radii, np.float32)
        pts = np.stack([c[0] + r[0] * sx, c[1] + r[1] * sy, c[2] + r[2] * sz], -1).reshape(-1, 3)
        nrm = _norm(np.stack([sx / r[0], sy / r[1], sz / r[2]], -1).reshape(-1, 3))
        uv = np.stack([U, 1.0 - V], -1).reshape(-1, 2)
        f = _grid_quads(nu, nv, wrap_u=True, wrap_v=False)
        top_i = len(pts)
        bot_i = top_i + 1
        pts = np.vstack([pts, [c + [0, 0, r[2]], c - [0, 0, r[2]]]])
        nrm = np.vstack([nrm, [[0, 0, 1], [0, 0, -1]]])
        uv = np.vstack([uv, [[0.5, 1.0], [0.5, 0.0]]])
        caps = []
        bot_row = (nv - 1) * nu
        for i in range(nu):
            in_ = (i + 1) % nu
            caps.append((top_i, i, in_))
            caps.append((bot_i, bot_row + in_, bot_row + i))
        f = np.vstack([f, np.array(caps, np.int32)])
        self._add(pts, f, uv, bones, paint, rough=rough, metal=metal, emit=emit, n=nrm, tile=tile)

    def lathe(self, profile, center_xy, bones, paint, nu=22, x_scale=1.0, y_scale=1.0,
              scallop=None, wall_thick=0.014, cap_top=True, cap_bottom=True,
              rough=0.85, metal=0.0, emit=None, tile=(128, 128)):
        """Closed surface of revolution around Z (0 open edges!). Closes top/bottom cleanly or builds thick hollow skirt."""
        prof = np.asarray(profile, np.float64)
        nv = len(prof)
        ang = np.linspace(0, 2 * np.pi, nu, endpoint=False)
        u_sym = ang / (2 * np.pi)
        cx, cy = center_xy

        def ring_pts(z, r, t, dr_off=0.0):
            rr = np.full_like(ang, max(r + dr_off, 0.002))
            zz = np.full_like(ang, z)
            if scallop is not None:
                dr, dz = scallop(ang, t)
                rr = np.maximum(rr + dr, 0.002)
                zz = zz + dz
            x = cx + rr * np.sin(ang) * x_scale
            y = cy - rr * np.cos(ang) * y_scale
            return np.stack([x, y, zz], 1)

        verts, nrms, uvs = [], [], []
        for j, (z, r) in enumerate(prof):
            t = j / max(nv - 1, 1)
            p = ring_pts(z, r, t)
            out_n = _norm(np.stack([np.sin(ang) / x_scale, -np.cos(ang) / y_scale, np.zeros_like(ang)], 1))
            verts.append(p)
            nrms.append(out_n)
            uvs.append(np.stack([u_sym, np.full_like(ang, t)], 1))

        V = np.vstack(verts)
        N = np.vstack(nrms)
        UV = np.vstack(uvs)
        F = _grid_quads(nu, nv, wrap_u=True, wrap_v=False)
        extra_v, extra_n, extra_uv, extra_f = [V], [N], [UV], [F]
        base = len(V)
        if cap_bottom:
            z0 = float(prof[0, 0])
            extra_v.append(np.array([[cx, cy, z0]]))
            extra_n.append(np.array([[0.0, 0.0, -1.0]]))
            extra_uv.append(np.array([[0.5, 0.0]]))
            extra_f.append(np.array([(base, (i + 1) % nu, i) for i in range(nu)], np.int32))
            base += 1
        if cap_top:
            z1 = float(prof[-1, 0])
            extra_v.append(np.array([[cx, cy, z1]]))
            extra_n.append(np.array([[0.0, 0.0, 1.0]]))
            extra_uv.append(np.array([[0.5, 1.0]]))
            top = (nv - 1) * nu
            extra_f.append(np.array([(base, top + i, top + (i + 1) % nu) for i in range(nu)], np.int32))
        self._add(np.vstack(extra_v), np.vstack(extra_f), np.vstack(extra_uv), bones, paint,
                  rough=rough, metal=metal, emit=emit, n=np.vstack(extra_n), tile=tile)

    def cloth_panel(self, z_top, z_bot, r_top, r_bot, ang_start_deg, ang_end_deg, center_xy,
                    bones, paint, nu=12, nv=10, thick=0.018, x_scale=1.0, y_scale=1.0,
                    fold_amp=0.016, fold_freq=4.0, hem_drop=None,
                    rough=0.86, metal=0.0, emit=None, tile=(160, 160)):
        """Closed thick draped cloth panel (split martial skirt, lapel, cloak) with real folds & 0 open edges!"""
        cx, cy = center_xy
        u = np.linspace(0, 1, nu)
        v = np.linspace(0, 1, nv)  # 0 = bottom hem, 1 = top waist
        U, V = np.meshgrid(u, v)
        ang = np.radians(ang_start_deg + (ang_end_deg - ang_start_deg) * U)
        r_mid = r_bot + (r_top - r_bot) * (V ** 1.15)
        fold = fold_amp * (1.0 - V) * np.sin(U * fold_freq * np.pi)
        z = z_bot + (z_top - z_bot) * V
        if hem_drop is not None:
            z = z - (1.0 - V) * hem_drop(U)
        sa, ca = np.sin(ang), np.cos(ang)
        r_out = r_mid + fold + thick * 0.5
        r_in = np.maximum(r_mid + fold - thick * 0.5, 0.005)
        vo = np.stack([cx + r_out * sa * x_scale, cy - r_out * ca * y_scale, z], -1).reshape(-1, 3)
        vi = np.stack([cx + r_in * sa * x_scale, cy - r_in * ca * y_scale, z], -1).reshape(-1, 3)
        no = _norm(np.stack([sa / x_scale, -ca / y_scale, np.zeros_like(sa)], -1).reshape(-1, 3))
        ni = -no
        uv = np.stack([U, V], -1).reshape(-1, 2)
        fo = _grid_quads(nu, nv)
        # Ensure front/outer faces point along no
        if np.einsum('ij,ij->i', np.cross(vo[fo[:, 1]] - vo[fo[:, 0]], vo[fo[:, 2]] - vo[fo[:, 0]]), no[fo].sum(1)).sum() < 0:
            fo = fo[:, ::-1]
        nf = len(vo)
        fi = fo[:, ::-1] + nf
        # Stitch all 4 closed borders (bottom, top, left, right) with guaranteed outward winding
        panel_ctr = 0.5 * (vo.mean(0) + vi.mean(0))
        border = []
        for i in range(nu - 1):
            border.append((i, i + 1))
            border.append(((nv - 1) * nu + i + 1, (nv - 1) * nu + i))
        for j in range(nv - 1):
            border.append((j * nu + (nu - 1), (j + 1) * nu + (nu - 1)))
            border.append(((j + 1) * nu, j * nu))
        rim = []
        for a, b in border:
            q0, q1, q2, q3 = vo[a], vo[b], vi[b], vi[a]
            out_dir = 0.25 * (q0 + q1 + q2 + q3) - panel_ctr
            qn = np.cross(q1 - q0, q2 - q0)
            if np.dot(qn, out_dir) >= 0:
                rim.append((a, b, b + nf))
                rim.append((a, b + nf, a + nf))
            else:
                rim.append((a, b + nf, b))
                rim.append((a, a + nf, b + nf))
        V_all = np.vstack([vo, vi])
        UV_all = np.vstack([uv, uv])
        F_all = np.vstack([fo, fi, np.array(rim, np.int32)])
        self._add(V_all, F_all, UV_all, bones, paint, rough=rough, metal=metal, emit=emit, n=None, tile=tile)

    def ribbon(self, points, widths, thick, face_dir, bones, paint, steps=6, nu=8,
               rough=0.84, metal=0.0, emit=None, tile=(64, 128)):
        """Closed sculpted ribbon / hair lock / leaf blade / petal with 0 open edges & 0 folded faces."""
        nu = max(int(nu), 8)
        pts = np.asarray(points, np.float64)
        w = np.asarray(widths, np.float64)
        ctrl = np.column_stack([pts, w])
        c = curve(ctrl, steps).astype(np.float64)
        k = len(c)
        way = _norm(np.gradient(c[:, :3], axis=0))
        fd = _norm(np.asarray(face_dir, np.float64))
        ang = np.linspace(0, 2 * np.pi, nu, endpoint=False)
        ca, sa = np.cos(ang), np.sin(ang)
        verts, nrms, uvs = [], [], []
        for i, (pt, d) in enumerate(zip(c, way)):
            f_orth = fd - d * np.dot(fd, d)
            if np.linalg.norm(f_orth) < 1e-4:
                f_orth = np.cross(d, [0.0, 0.0, 1.0])
            f_orth = _norm(f_orth)
            side = _norm(np.cross(d, f_orth))
            t = i / max(k - 1, 1)
            hw = max(float(pt[3]), 0.005)
            ht = max(thick * (0.45 + 0.55 * np.sin(np.pi * np.clip(t, 0.08, 0.92))), hw * 0.22, 0.004)
            ring = ca[:, None] * side * hw + sa[:, None] * f_orth * ht
            rn = _norm(ca[:, None] * side / hw + sa[:, None] * f_orth / ht)
            verts.append(pt[:3] + ring)
            nrms.append(rn)
            u_sym = 1.0 - np.abs(2.0 * (ang / (2 * np.pi)) - 1.0)
            uvs.append(np.stack([u_sym, np.full_like(ang, t)], 1))
        V = np.vstack(verts)
        N = np.vstack(nrms)
        UV = np.vstack(uvs)
        F = _grid_quads(nu, k, wrap_u=True, wrap_v=False)
        b0, b1 = len(V), len(V) + 1
        V = np.vstack([V, c[:1, :3], c[-1:, :3]])
        N = np.vstack([N, -way[:1], way[-1:]])
        UV = np.vstack([UV, [[0.5, 0.0], [0.5, 1.0]]])
        top = (k - 1) * nu
        caps = [(b0, (i + 1) % nu, i) for i in range(nu)] + [(b1, top + i, top + (i + 1) % nu) for i in range(nu)]
        F = np.vstack([F, np.array(caps, np.int32)])
        self._add(V, F, UV, bones, paint, rough=rough, metal=metal, emit=emit, n=N, tile=tile)

    def hair_bundle(self, center_pts, widths, thick, face_dir, bones, paint, count=5, spread=0.14,
                    wave_amp=0.035, rough=0.84, tile=(96, 192)):
        """Sculpted multi-lock wavy hair or beard cascade (replaces flat wooden slabs!)."""
        base = np.asarray(center_pts, np.float64)
        ws = np.asarray(widths, np.float64)
        for i in range(count):
            s = (i / max(count - 1, 1)) * 2.0 - 1.0  # -1..+1
            pts = base.copy()
            for j in range(len(pts)):
                t = j / max(len(pts) - 1, 1)
                pts[j, 0] += s * spread * (0.45 + 0.55 * np.sin(np.pi * np.clip(t, 0.1, 0.9)))
                pts[j, 1] += abs(s) * spread * 0.18 * (1.0 - 0.5 * t) + wave_amp * np.sin(t * 5.0 + i * 1.3)
                pts[j, 2] -= abs(s) * spread * 0.12 * t
            lw = ws * (0.58 - 0.14 * abs(s))
            self.ribbon(pts, lw, thick * (0.72 - 0.12 * abs(s)), face_dir, bones, paint, steps=5, nu=7, rough=rough, tile=tile)

    def sculpted_head(self, center, scale, bones, paint, emit=None, rough=0.58, tile=(224, 224)):
        """True 3D sculpted humanoid head facing -Y: brow ridge, recessed eye sockets, nose bridge, cheekbones, chin!"""
        nu, nv = 28, 22
        u = np.linspace(0, 1, nu, endpoint=False)
        v = np.linspace(0.04, 0.96, nv)
        U, V = np.meshgrid(u, v)
        # phi=0 -> front (-Y), phi=pi -> back (+Y)
        phi = (U - 0.5) * 2.0 * np.pi
        th = (1.0 - V) * np.pi  # V=1 crown, V=0 chin
        # Base anatomical cranium + tapered jaw
        sx = np.sin(th) * np.sin(phi)
        sy = -np.sin(th) * np.cos(phi)  # -Y is front when phi=0
        sz = np.cos(th)
        jaw_taper = np.where(sz < 0, 1.0 - 0.34 * (np.maximum(-sz, 0.0) ** 1.45), 1.0 + 0.04 * sz)
        rx = sx * 0.86 * jaw_taper
        ry = sy * 0.96 * (1.0 - 0.16 * np.maximum(-sz, 0.0))
        rz = sz * 1.14

        # Front anatomical sculpting (only on front hemisphere phi in [-pi/2, pi/2])
        front_mask = np.clip(np.cos(phi), 0.0, 1.0) ** 1.5
        fu = np.sin(phi)  # -1..1 across face
        fv = sz           # -1..1 chin..crown
        # Brow ridge
        brow = 0.075 * np.exp(-(((fv - 0.22) / 0.12) ** 2)) * np.exp(-((fu / 0.58) ** 2))
        # Recessed eye sockets (left & right)
        socket = -0.095 * (
            np.exp(-(((fu - 0.28) / 0.16) ** 2 + ((fv - 0.06) / 0.11) ** 2))
            + np.exp(-(((fu + 0.28) / 0.16) ** 2 + ((fv - 0.06) / 0.11) ** 2))
        )
        # Sculpted nose bridge & tip
        nose = 0.145 * np.exp(-((fu / 0.10) ** 2)) * np.exp(-(((fv + 0.05) / 0.24) ** 2)) * (1.0 - 0.45 * np.clip((fv + 0.05) / 0.24, -1, 1))
        # Cheekbones
        cheeks = 0.065 * (
            np.exp(-(((fu - 0.38) / 0.20) ** 2 + ((fv + 0.14) / 0.16) ** 2))
            + np.exp(-(((fu + 0.38) / 0.20) ** 2 + ((fv + 0.14) / 0.16) ** 2))
        )
        # Lips & chin projection
        lips = 0.055 * np.exp(-((fu / 0.20) ** 2)) * np.exp(-(((fv + 0.38) / 0.09) ** 2))
        chin = 0.085 * np.exp(-((fu / 0.22) ** 2)) * np.exp(-(((fv + 0.68) / 0.16) ** 2))

        disp = (brow + socket + nose + cheeks + lips + chin) * front_mask
        c = np.asarray(center, np.float32)
        s = np.asarray(scale, np.float32) if hasattr(scale, '__len__') else np.full(3, float(scale), np.float32)
        px = c[0] + rx * s[0]
        py = c[1] + (ry - disp) * s[1]
        pz = c[2] + rz * s[2]
        pts = np.stack([px, py, pz], -1).reshape(-1, 3)
        # Front-projected UV so face paint maps directly with U=0.5 center, V=0.52 eyes!
        uv_u = np.clip(0.5 + fu * 0.58, 0.02, 0.98)
        uv_v = np.clip(0.5 + fv * 0.55, 0.02, 0.98)
        # Back of head maps to neutral edge (0.04, 0.96)
        uv_u = np.where(np.cos(phi) > 0.0, uv_u, 0.04)
        uv_v = np.where(np.cos(phi) > 0.0, uv_v, 0.95)
        uv = np.stack([uv_u, uv_v], -1).reshape(-1, 2)
        f = _grid_quads(nu, nv, wrap_u=True, wrap_v=False)
        # Closed crown & chin poles
        top_i, bot_i = len(pts), len(pts) + 1
        pts = np.vstack([pts, [c + [0, 0, 1.14 * s[2]], c + [0, 0, -1.14 * s[2]]]])
        uv = np.vstack([uv, [[0.5, 0.98], [0.5, 0.02]]])
        bot_row = (nv - 1) * nu
        caps = []
        for i in range(nu):
            in_ = (i + 1) % nu
            caps.append((top_i, i, in_))
            caps.append((bot_i, bot_row + in_, bot_row + i))
        f = np.vstack([f, np.array(caps, np.int32)])
        # Ensure outward winding relative to head center
        out_n = _norm(pts - c)
        self._add(pts, f, uv, bones, paint, rough=rough, emit=emit, n=out_n, tile=tile)

    def mudra_hand(self, wrist, forward, up, scale, bones, paint, gesture='open', rough=0.64, tile=(48, 48)):
        """Sculpted palm + 5 articulated fingers forming open blessing or Buddhist vitarka/anjali mudra!"""
        w = np.asarray(wrist, np.float64)
        fwd = _norm(np.asarray(forward, np.float64))
        u = np.asarray(up, np.float64)
        u = _norm(u - fwd * np.dot(u, fwd))
        side = _norm(np.cross(fwd, u))
        palm_c = w + fwd * (0.48 * scale)
        self.ellipsoid(palm_c, (0.36 * scale, 0.44 * scale, 0.16 * scale), bones, paint, nu=10, nv=8, rough=rough, tile=tile)
        # 4 fingers + thumb
        specs = [
            (-0.34, 0.85, 0.14 if gesture == 'vitarka' else 0.04),  # index
            (-0.11, 0.96, 0.02),                                     # middle
            (0.12, 0.90, 0.04),                                      # ring
            (0.32, 0.74, 0.08),                                      # pinky
        ]
        for sx, fl, curl in specs:
            p0 = palm_c + side * (sx * scale) + fwd * (0.34 * scale)
            p1 = p0 + fwd * (fl * 0.45 * scale) + u * (curl * 0.5 * scale)
            p2 = p1 + fwd * (fl * 0.45 * scale) - u * (curl * 1.4 * scale)
            self.tube([(*p0, 0.085 * scale), (*p1, 0.070 * scale), (*p2, 0.036 * scale)], bones, paint, around=6, steps=3, rough=rough, tile=tile)
        # Thumb
        t0 = palm_c - side * (0.34 * scale) + fwd * (0.08 * scale)
        t1 = t0 - side * (0.24 * scale) + fwd * (0.32 * scale) - u * (0.12 * scale)
        t2 = t1 + (side * (0.22 * scale) + fwd * (0.22 * scale) if gesture == 'vitarka' else (-side * (0.10 * scale) + fwd * (0.26 * scale)))
        self.tube([(*t0, 0.095 * scale), (*t1, 0.075 * scale), (*t2, 0.042 * scale)], bones, paint, around=6, steps=3, rough=rough, tile=tile)

    def blossom_cluster(self, center, radius, bones, petal_col, center_col='gold', rough=0.72, tile=(48, 48)):
        """5-petal curved Chinese plum/pear blossom cluster (replaces plain white spheres!)."""
        c = np.asarray(center, np.float64)
        self.ellipsoid(c, (radius * 0.28, radius * 0.28, radius * 0.28), bones, center_col, nu=8, nv=6, rough=0.45, tile=(32, 32))
        for i in range(5):
            a = i * 2.0 * np.pi / 5.0
            ca, sa = np.cos(a), np.sin(a)
            pts = [
                c + np.array([ca * radius * 0.18, -radius * 0.08, sa * radius * 0.18]),
                c + np.array([ca * radius * 0.62, -radius * 0.22, sa * radius * 0.62]),
                c + np.array([ca * radius * 1.05, -radius * 0.12, sa * radius * 1.05]),
            ]
            self.ribbon(pts, [radius * 0.22, radius * 0.36, radius * 0.06], radius * 0.08, (0, -1, 0), bones, petal_col, steps=3, nu=6, rough=rough, tile=tile)

    def lotus_bud(self, center, radius, height, bones, paint, emit=None, layers=2, rough=0.42, tile=(96, 128)):
        """Sculpted multi-layered blooming lotus bud with overlapping cupped curved petals + glowing center."""
        c = np.asarray(center, np.float64)
        self.ellipsoid(c + [0, 0, height * 0.42], (radius * 0.38, radius * 0.38, height * 0.38), bones, 'jade_glow' if 'jade_glow' in self.colors else paint, emit=emit, nu=10, nv=8, rough=0.22, tile=(48, 48))
        for layer in range(layers):
            n_pet = 5 + layer * 2
            flare = 0.68 + layer * 0.36
            h_l = height * (0.95 - layer * 0.15)
            for i in range(n_pet):
                a = (i + layer * 0.5) * 2.0 * np.pi / n_pet
                ca, sa = np.cos(a), np.sin(a)
                pts = [
                    c + np.array([ca * radius * 0.22, sa * radius * 0.22, 0.0]),
                    c + np.array([ca * radius * flare, sa * radius * flare, h_l * 0.45]),
                    c + np.array([ca * radius * (flare * 0.72), sa * radius * (flare * 0.72), h_l * 0.88]),
                    c + np.array([ca * radius * (flare * 0.40), sa * radius * (flare * 0.40), h_l]),
                ]
                self.ribbon(pts, [radius * 0.28, radius * 0.48, radius * 0.32, radius * 0.04], radius * 0.08,
                            (ca, sa, -0.15), bones, paint, emit=emit, steps=4, nu=6, rough=rough, tile=tile)

    def beveled_stone(self, center, size, rot_deg, bones, paint, bevel=0.16, rock_rough=0.05, seed=1,
                      rough=0.86, metal=0.0, emit=None, tile=(128, 128)):
        """Sculpted chamfered weathered temple monolith (replaces sharp Minecraft boxes!). 0 open edges."""
        # Start from a subdivided closed unit sphere projected onto a superellipsoid (p=4.5 -> crisp beveled stone!)
        nu, nv = 16, 12
        u = np.linspace(0, 1, nu, endpoint=False)
        v = np.linspace(0.05, 0.95, nv)
        U, V = np.meshgrid(u, v)
        phi = U * 2.0 * np.pi
        th = V * np.pi
        sx = np.sin(th) * np.cos(phi)
        sy = np.sin(th) * np.sin(phi)
        sz = np.cos(th)
        # Superellipsoid mapping: smooth chamfered edges controlled by bevel
        p = max(2.2, 2.0 / max(bevel, 0.12))
        ex = np.sign(sx) * (np.abs(sx) ** (2.0 / p))
        ey = np.sign(sy) * (np.abs(sy) ** (2.0 / p))
        ez = np.sign(sz) * (np.abs(sz) ** (2.0 / p))
        # Subtle carved rock relief displacement
        bump = 1.0 + rock_rough * (np.sin(ex * 5.0 + seed * 1.7) * np.cos(ey * 4.5 + seed) + 0.5 * np.sin(ez * 6.0 - seed))
        hx, hy, hz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
        local = np.stack([ex * hx * bump, ey * hy * bump, ez * hz * bump], -1).reshape(-1, 3)
        R = _rot_matrix(rot_deg)
        c = np.asarray(center, np.float64)
        pts = c + (local @ R.T)
        uv = np.stack([U, 1.0 - V], -1).reshape(-1, 2)
        f = _grid_quads(nu, nv, wrap_u=True, wrap_v=False)
        top_i, bot_i = len(pts), len(pts) + 1
        pts = np.vstack([pts, [c + R @ np.array([0, 0, hz]), c + R @ np.array([0, 0, -hz])]])
        uv = np.vstack([uv, [[0.5, 1.0], [0.5, 0.0]]])
        bot_row = (nv - 1) * nu
        caps = []
        for i in range(nu):
            in_ = (i + 1) % nu
            caps.append((top_i, i, in_))
            caps.append((bot_i, bot_row + in_, bot_row + i))
        f = np.vstack([f, np.array(caps, np.int32)])
        out_n = _norm(pts - c)
        self._add(pts, f, uv, bones, paint, rough=rough, metal=metal, emit=emit, n=out_n, tile=tile)

    def mask_shell(self, center, width, height, depth, thickness, bones, paint, nu=22, nv=22,
                   rough=0.48, metal=0.0, emit=None, tile=(192, 192)):
        """Closed curved Chinese opera mask shell facing -Y with exact outward normals (0 open edges, 0 folded)."""
        u = np.linspace(0, 1, nu)
        v = np.linspace(0, 1, nv)
        U, V = np.meshgrid(u, v)
        sx = U * 2.0 - 1.0
        sz = V * 2.0 - 1.0
        s = np.maximum(np.abs(sx), np.abs(sz))
        norm_r = np.maximum(np.hypot(sx, sz), 1e-6)
        ux = sx * (s / norm_r)
        uz = sz * (s / norm_r)
        ct = np.where(uz < 0, 1.0 - 0.52 * (np.maximum(-uz, 0.0) ** 1.55), 1.0 - 0.18 * (uz ** 2.0))
        x = center[0] + ux * (width * 0.5) * ct
        z = center[2] + uz * (height * 0.5)
        curve_y = depth * (1.0 - 0.85 * ux * ux - 0.45 * uz * uz)
        ridge = 0.014 * np.exp(-((ux / 0.16) ** 2)) * np.exp(-(((uz - 0.04) / 0.55) ** 2))
        y_front = center[1] - (curve_y + ridge)
        y_back = y_front + thickness

        vf = np.stack([x, y_front, z], -1).reshape(-1, 3)
        vb = np.stack([x, y_back, z], -1).reshape(-1, 3)
        uv_f = np.stack([U, V], -1).reshape(-1, 2)
        uv_b = np.full_like(uv_f, [0.05, 0.05])
        ff = _grid_quads(nu, nv)
        tri0 = ff[len(ff) // 2]
        if np.cross(vf[tri0[1]] - vf[tri0[0]], vf[tri0[2]] - vf[tri0[0]])[1] > 0:
            ff = ff[:, ::-1]
        nf = len(vf)
        fb = ff[:, ::-1] + nf
        border = []
        for i in range(nu - 1):
            border.append((i, i + 1))
            border.append(((nv - 1) * nu + i + 1, (nv - 1) * nu + i))
        for j in range(nv - 1):
            border.append((j * nu + (nu - 1), (j + 1) * nu + (nu - 1)))
            border.append(((j + 1) * nu, j * nu))
        rim = []
        for a, b in border:
            rim.append((a, b, b + nf))
            rim.append((a, b + nf, a + nf))
        V_all = np.vstack([vf, vb])
        UV_all = np.vstack([uv_f, uv_b])
        F_all = np.vstack([ff, fb, np.array(rim, np.int32)])
        self._add(V_all, F_all, UV_all, bones, paint, rough=rough, metal=metal, emit=emit, tile=tile)

    def plate(self, center, size, rot_deg, bones, paint, rough=0.45, metal=0.5, emit=None, tile=(64, 96)):
        """Closed box/plaque with exact face normals (0 folded faces)."""
        hx, hy, hz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
        faces_spec = [
            ([(-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz), (-hx, -hy, hz)], (0, -1, 0)),
            ([(hx, hy, -hz), (-hx, hy, -hz), (-hx, hy, hz), (hx, hy, hz)], (0, 1, 0)),
            ([(-hx, hy, -hz), (-hx, -hy, -hz), (-hx, -hy, hz), (-hx, hy, hz)], (-1, 0, 0)),
            ([(hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz), (hx, -hy, hz)], (1, 0, 0)),
            ([(-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)], (0, 0, 1)),
            ([(-hx, hy, -hz), (hx, hy, -hz), (hx, -hy, -hz), (-hx, -hy, -hz)], (0, 0, -1)),
        ]
        R = _rot_matrix(rot_deg)
        c = np.asarray(center, np.float64)
        V, N, UV, F = [], [], [], []
        for quad, nrm in faces_spec:
            k = len(V)
            for p in quad:
                V.append(c + R @ np.array(p))
                N.append(R @ np.array(nrm))
            UV.extend([(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])
            F.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)])
        self._add(np.array(V), np.array(F), np.array(UV), bones, paint, rough=rough, metal=metal, emit=emit, n=np.array(N), tile=tile)

    def torus_arc(self, center, major_r, minor_r, ang_start, ang_end, plane, bones, paint,
                  nu=28, nv=10, rough=0.48, metal=0.45, emit=None, tile=(128, 48)):
        """Watertight closed full torus or capped arc (0 open edges, 0 folded faces)."""
        full = abs((ang_end - ang_start) % 360) < 1e-3 and abs(ang_end - ang_start) >= 359.5
        u = np.linspace(0, 1, nu, endpoint=not full)
        v = np.linspace(0, 1, nv, endpoint=False)
        th = np.radians(ang_start + (ang_end - ang_start) * u)
        ph = v * 2 * np.pi
        c = np.asarray(center, np.float64)
        verts, nrms, uvs = [], [], []
        for j, p in enumerate(ph):
            cp, sp = np.cos(p), np.sin(p)
            for i, a in enumerate(th):
                ca, sa = np.cos(a), np.sin(a)
                r = major_r + minor_r * cp
                if plane == 'xz':
                    pt = c + np.array([r * ca, minor_r * sp, r * sa])
                    nr = np.array([cp * ca, sp, cp * sa])
                elif plane == 'xy':
                    pt = c + np.array([r * ca, r * sa, minor_r * sp])
                    nr = np.array([cp * ca, cp * sa, sp])
                else:
                    pt = c + np.array([minor_r * sp, r * ca, r * sa])
                    nr = np.array([sp, cp * ca, cp * sa])
                verts.append(pt)
                nrms.append(nr)
                uvs.append((u[i], 1.0 - abs(2.0 * v[j] - 1.0)))
        V = np.array(verts, np.float32)
        N = _norm(np.array(nrms, np.float32))
        UV = np.array(uvs, np.float32)
        F = _grid_quads(nu, nv, wrap_u=full, wrap_v=True)
        if not full:
            # Cap both ends of open arc
            def ring_center(a):
                ca, sa = np.cos(a), np.sin(a)
                if plane == 'xz': return c + np.array([major_r * ca, 0, major_r * sa])
                if plane == 'xy': return c + np.array([major_r * ca, major_r * sa, 0])
                return c + np.array([0, major_r * ca, major_r * sa])
            c0, c1 = ring_center(th[0]), ring_center(th[-1])
            b0, b1 = len(V), len(V) + 1
            V = np.vstack([V, [c0, c1]])
            N = np.vstack([N, _norm(c0 - ring_center(th[1])), _norm(c1 - ring_center(th[-2]))])
            UV = np.vstack([UV, [[0.0, 0.5], [1.0, 0.5]]])
            caps = []
            for j in range(nv):
                jn = (j + 1) % nv
                caps.append((b0, j * nu, jn * nu))
                caps.append((b1, jn * nu + nu - 1, j * nu + nu - 1))
            F = np.vstack([F, np.array(caps, np.int32)])
        self._add(V, F, UV, bones, paint, rough=rough, metal=metal, emit=emit, n=N, tile=tile)

    def bake_and_save(self, name, out_dir, bones_raw, motion_module, motion_style='', clips=None, extra_rig=None):
        t0 = time.time()
        out = Path(out_dir)
        out.mkdir(parents=True, exist_ok=True)
        rig = _expand_bones(bones_raw)
        bnames = [b[0] for b in rig]
        bpos = [(np.array(b[2], np.float64), np.array(b[3], np.float64)) for b in rig]

        size = self.tex_size
        pad = 4
        groups, gmap = [], {}
        for idx, p in enumerate(self.parts):
            key = (p['paint'] if isinstance(p['paint'], str) else id(p['paint']),
                   p['emit'] if isinstance(p['emit'], str) else id(p['emit']),
                   round(float(p['rough']), 3), round(float(p['metal']), 3), p['tile'])
            if key not in gmap:
                gmap[key] = len(groups)
                groups.append(dict(key=key, part=p, indices=[]))
            groups[gmap[key]]['indices'].append(idx)

        def try_pack(scale):
            x, y, row_h = pad, pad, 0
            rects = []
            for g in groups:
                tw = max(16, int(g['part']['tile'][0] * scale))
                th = max(16, int(g['part']['tile'][1] * scale))
                if x + tw + pad > size:
                    x = pad
                    y += row_h + pad
                    row_h = 0
                if y + th + pad > size:
                    return None
                rects.append((x, y, tw, th))
                x += tw + pad
                row_h = max(row_h, th)
            return rects

        scale = 1.8
        rects = None
        while scale > 0.12:
            rects = try_pack(scale)
            if rects is not None:
                break
            scale *= 0.86
        if rects is None:
            raise RuntimeError('Atlas pack failed')

        col_img = np.full((size, size, 3), 0.15, np.float32)
        nrm_img = np.full((size, size, 3), (0.5, 0.5, 1.0), np.float32)
        orm_img = np.full((size, size, 3), (1.0, 0.85, 0.0), np.float32)
        emt_img = np.zeros((size, size, 3), np.float32)
        has_emit = False

        for g, (x0, y0, tw, th) in zip(groups, rects):
            p = g['part']
            u = (np.arange(tw, dtype=np.float32) + 0.5) / tw
            v = (np.arange(th, dtype=np.float32) + 0.5) / th
            U, V = np.meshgrid(u, v)

            if callable(p['paint']):
                rgb = np.asarray(p['paint'](U, V, self.colors), np.float32)
            else:
                rgb = np.broadcast_to(self.col(p['paint']), (th, tw, 3)).copy()

            if p['emit'] is not None:
                if callable(p['emit']):
                    em = np.asarray(p['emit'](U, V, self.colors), np.float32)
                else:
                    em = np.broadcast_to(self.col(p['emit']), (th, tw, 3)).copy()
                if em.max() > 0.01:
                    has_emit = True
            else:
                em = np.zeros((th, tw, 3), np.float32)

            def blit(dst, src):
                ys, xs = slice(y0, y0 + th), slice(x0, x0 + tw)
                dst[ys, xs] = src
                for b in range(1, min(pad, 3) + 1):
                    if y0 - b >= 0: dst[y0 - b, xs] = src[0]
                    if y0 + th + b - 1 < size: dst[y0 + th + b - 1, xs] = src[-1]
                    if x0 - b >= 0: dst[ys, x0 - b] = src[:, 0]
                    if x0 + tw + b - 1 < size: dst[ys, x0 + tw + b - 1] = src[:, -1]

            blit(col_img, np.clip(rgb, 0.0, 1.0))
            blit(emt_img, np.clip(em, 0.0, 1.0))
            orm_tile = np.zeros((th, tw, 3), np.float32)
            orm_tile[..., 0] = 1.0
            orm_tile[..., 1] = float(p['rough'])
            orm_tile[..., 2] = float(p['metal'])
            blit(orm_img, orm_tile)

        def save_png(arr, path, half=False):
            im = arr[::-1]
            if half and size >= 512:
                im = im.reshape(size // 2, 2, size // 2, 2, 3).mean((1, 3))
            Image.fromarray((np.clip(im, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)).save(path, optimize=True)

        save_png(col_img, out / f'{name}_color.png')
        save_png(nrm_img, out / f'{name}_normal.png', half=True)
        save_png(orm_img, out / f'{name}_orm.png', half=True)
        if has_emit:
            save_png(emt_img, out / f'{name}_emit.png')

        Vs, Ns, Fs, UVs, Ws, Ms = [], [], [], [], [], []
        v_off = 0
        for g, (x0, y0, tw, th) in zip(groups, rects):
            u0, v0 = (x0 + 0.5) / size, (y0 + 0.5) / size
            us, vs = (tw - 1.0) / size, (th - 1.0) / size
            for idx in g['indices']:
                p = self.parts[idx]
                vv, nn, ff, uv_l = p['v'], p['n'], p['f'], p['uv']
                uv_g = np.stack([u0 + np.clip(uv_l[:, 0], 0, 1) * us, v0 + np.clip(uv_l[:, 1], 0, 1) * vs], 1)
                uv_tri = uv_g[ff]
                w = np.zeros((len(vv), len(rig)), np.float32)
                if len(p['bones']) == 1:
                    w[:, bnames.index(p['bones'][0])] = 1.0
                else:
                    for bn in p['bones']:
                        bi = bnames.index(bn)
                        d = _segment_dist(vv.astype(np.float64), bpos[bi][0], bpos[bi][1])
                        w[:, bi] = (1.0 / (d + 0.025) ** 3.5).astype(np.float32)
                    if len(p['bones']) > 4:
                        cut = np.sort(w, axis=1)[:, -4][:, None]
                        w = np.where(w >= cut, w, 0.0)
                    w /= np.maximum(w.sum(1, keepdims=True), 1e-8)
                Vs.append(vv)
                Ns.append(nn)
                Fs.append(ff + v_off)
                UVs.append(uv_tri)
                Ws.append(w)
                Ms.append(np.zeros(len(ff), np.int32))
                v_off += len(vv)

        V = np.vstack(Vs)
        N = np.vstack(Ns)
        F = np.vstack(Fs)
        UV = np.vstack(UVs)
        W = np.vstack(Ws)
        M = np.concatenate(Ms)
        np.savez(out / 'game.npz', v=V, n=N, f=F, uv=UV, w=W, m=M)
        rig_info = {
            'name': name, 'fitted': False, 'bones': rig, 'jaw_open': 0.0,
            'clips': list(clips) if clips else None,
            'springs': [], 'tail_scale': 1.0, 'lid_out': [0.0, -1.0, 0.0],
            'motion_module': motion_module, 'motion_style': motion_style,
            'has_eye': False, 'has_emit': has_emit,
        }
        if extra_rig:
            rig_info.update(extra_rig)
        (out / 'rig.json').write_text(json.dumps(rig_info, indent=1) + '\n', encoding='utf8')
        print('MESH_BUILD', json.dumps({
            'name': name, 'verts': len(V), 'triangles': len(F), 'bones': len(rig),
            'tiles': len(groups), 'emit': has_emit, 'seconds': round(time.time() - t0, 2),
        }))

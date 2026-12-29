"""High-craft parametric anime sculpture, curved crystal/fur locks, Gothic tracery, articulated hands,
and UV-mapped weighted cloth/robe builders.

Coordinates are glTF metres: +Y up, +Z forward, origin (0, 0, 0) on the ground plane between feet.
Every primitive returns `(faces[T,3,3], local_uv[T,3,2])` with closed manifold outward-verified
winding (`open_edges == 0`, `folded == 0`) AND clean 2D UV coordinates mapped to `anime_textures` tiles!
"""
from __future__ import annotations
import numpy as np
from scipy.spatial import ConvexHull
from meshkit import _rot_matrix
from field import curve as catmull_curve


def _ensure_outward(faces: np.ndarray, uvs: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    signed_vol = np.einsum('ij,ij->i', faces[:, 0], np.cross(faces[:, 1], faces[:, 2])).sum()
    if signed_vol < 0:
        faces = faces[:, ::-1, :].copy()
        uvs = uvs[:, ::-1, :].copy()
    return faces, uvs


def _outward_hull_uv(points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    v = np.asarray(points, dtype=np.float64)
    h = ConvexHull(v)
    f = h.simplices.copy()
    a, b, c = v[f].transpose(1, 0, 2)
    flip = (np.cross(b - a, c - a) * h.equations[:, :3]).sum(1) < 0
    f[flip] = f[flip, ::-1]
    faces = v[f]
    # Cylindrical / box-normalized local UVs in [0, 1]^2
    lo, hi = v.min(0), v.max(0)
    span = np.maximum(hi - lo, 1e-4)
    center = 0.5 * (lo + hi)
    rel = faces - center
    ang = np.arctan2(rel[..., 0], rel[..., 2])
    u = 1.0 - np.abs(ang / np.pi)  # symmetric [0,1] avoids seam tears
    vy = np.clip((faces[..., 1] - lo[1]) / span[1], 0.0, 1.0)
    uvs = np.stack([u, vy], axis=-1)
    return faces, uvs


def _closed_loft_uv(rings: list[np.ndarray], cap_start: bool = True, cap_end: bool = True,
                    v_coords: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Connect an ordered list of N-vertex rings into a watertight mesh with clean 2D UVs."""
    rings_arr = [np.asarray(r, dtype=np.float64) for r in rings]
    n_rings = len(rings_arr)
    n_seg = len(rings_arr[0])
    if v_coords is None:
        v_coords = np.linspace(0.0, 1.0, n_rings)
    # Symmetric u in [0, 1] around ring so textures never jump across seam
    u_ring = np.array([1.0 - abs(2.0 * (j / n_seg) - 1.0) for j in range(n_seg)], dtype=np.float64)

    tris, uvs = [], []
    for i in range(n_rings - 1):
        r0, r1 = rings_arr[i], rings_arr[i + 1]
        v0, v1 = float(v_coords[i]), float(v_coords[i + 1])
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            u0, u1 = u_ring[j], u_ring[jn]
            tris.append([r0[j], r0[jn], r1[jn]])
            uvs.append([[u0, v0], [u1, v0], [u1, v1]])
            tris.append([r0[j], r1[jn], r1[j]])
            uvs.append([[u0, v0], [u1, v1], [u0, v1]])
    if cap_start:
        c0 = rings_arr[0].mean(0)
        r0 = rings_arr[0]
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            tris.append([c0, r0[jn], r0[j]])
            uvs.append([[0.5, 0.0], [u_ring[jn], 0.0], [u_ring[j], 0.0]])
    if cap_end:
        c1 = rings_arr[-1].mean(0)
        r1 = rings_arr[-1]
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            tris.append([c1, r1[j], r1[jn]])
            uvs.append([[0.5, 1.0], [u_ring[j], 1.0], [u_ring[jn], 1.0]])
    return _ensure_outward(np.asarray(tris, dtype=np.float64), np.asarray(uvs, dtype=np.float64))


def _frame(axis: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    z = np.asarray(axis, dtype=np.float64)
    n = np.linalg.norm(z)
    z = z / (n if n > 1e-8 else 1.0)
    ref = np.array([0.0, 0.0, 1.0]) if abs(z[2]) < 0.88 else np.array([1.0, 0.0, 0.0])
    u = np.cross(z, ref)
    u /= np.linalg.norm(u)
    v = np.cross(z, u)
    return u, v, z


class Sculpture:
    """Collects UV-mapped closed anime solids grouped by part key (`'body'`, `'ice'`, `'shield'`, etc.).

    Each solid tuple is `(bone_spec, tile_id, faces[T,3,3], local_uv[T,3,2])`.
    """

    def __init__(self, part_names: tuple[str, ...] = ('body', 'ice')):
        self.parts: dict[str, list[tuple]] = {name: [] for name in part_names}

    def add_faces(self, part: str, bone_spec, tile: int, faces: np.ndarray, uvs: np.ndarray | None = None) -> None:
        f = np.asarray(faces, dtype=np.float64)
        if uvs is None:
            uvs = np.full((len(f), 3, 2), 0.5, dtype=np.float64)
        self.parts.setdefault(part, []).append((bone_spec, int(tile), f, np.asarray(uvs, dtype=np.float64)))

    def hull(self, points, tile: int, bone_spec, part: str = 'body') -> None:
        faces, uvs = _outward_hull_uv(points)
        self.add_faces(part, bone_spec, tile, faces, uvs)

    def stone(self, bone_spec, center, radii, tile: int = 2, part: str = 'body',
              rot=(0.0, 0.0, 0.0), taper: float = 0.0, n: int = 16) -> None:
        """Smooth beveled anime anatomical or armor mass."""
        r = np.asarray(radii, dtype=np.float64)
        c = np.asarray(center, dtype=np.float64)
        if max(r) < 0.07:
            n = min(n, 10)
        R = _rot_matrix(rot)
        levels = [(-1.0, .38), (-.90, .68), (-.65, .89), (-.25, .99), (.20, 1.0), (.60, .91), (.88, .72), (1.0, .38)]
        ang = np.arange(n) * 2.0 * np.pi / n
        rings = []
        for y, k in levels:
            w = k * (1.0 + y * taper)
            ring = np.stack([w * np.sin(ang), np.full(n, y), w * np.cos(ang)], 1) * r @ R.T + c
            rings.append(ring)
        faces, uvs = _closed_loft_uv(rings)
        self.add_faces(part, bone_spec, tile, faces, uvs)

    def box(self, bone_spec, center, size, tile: int = 2, part: str = 'body',
            rot=(0.0, 0.0, 0.0), bevel: float = 0.14) -> None:
        """Beveled armor/architectural prism."""
        s = np.asarray(size, dtype=np.float64) * 0.5
        c = np.asarray(center, dtype=np.float64)
        b = 1.0 - np.clip(bevel, 0.02, 0.42)
        pts = []
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                for sz in (-1.0, 1.0):
                    pts.append((sx * b, sy, sz))
                    pts.append((sx, sy * b, sz))
                    pts.append((sx, sy, sz * b))
        R = _rot_matrix(rot)
        self.hull(np.asarray(pts) * s @ R.T + c, tile, bone_spec, part)

    def bar(self, bone_spec, a, b, radius: float, tile: int = 14, part: str = 'body',
            end_scale: float = 1.0, sides: int = 8) -> None:
        pa, pb = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
        if np.linalg.norm(pb - pa) < 1e-5:
            return
        u, v, _ = _frame(pb - pa)
        ang = np.arange(sides) * 2.0 * np.pi / sides
        ring = np.array([np.cos(t) * u + np.sin(t) * v for t in ang]) * radius
        faces, uvs = _closed_loft_uv([pa + ring, pb + ring * max(0.05, end_scale)])
        self.add_faces(part, bone_spec, tile, faces, uvs)

    def line(self, bone_spec, pts, radius: float = 0.012, tile: int = 14, part: str = 'body', sides: int = 7) -> None:
        for a, b in zip(pts, pts[1:]):
            self.bar(bone_spec, a, b, radius, tile, part, end_scale=0.85, sides=sides)

    def tube(self, bone_spec, waypoints, tile: int = 2, part: str = 'body',
             sides: int = 14, flatten=(1.0, 1.0), smooth_steps: int = 1) -> None:
        """Watertight lofted tube along waypoints `[(x, y, z, r), ...]` with optional Catmull-Rom smoothing."""
        raw_pts = np.asarray(waypoints, dtype=np.float64)
        if len(raw_pts) < 2:
            return
        if smooth_steps > 1 and len(raw_pts) >= 3:
            raw_pts = catmull_curve(raw_pts.tolist(), smooth_steps).astype(np.float64)
        pts = raw_pts[:, :3]
        rads = raw_pts[:, 3]
        tans = []
        for i in range(len(pts)):
            t = (pts[1] - pts[0]) if i == 0 else (pts[-1] - pts[-2]) if i == len(pts) - 1 else (pts[i + 1] - pts[i - 1])
            n = np.linalg.norm(t)
            tans.append(t / (n if n > 1e-8 else 1.0))
        u, v, _ = _frame(tans[0])
        ang = np.arange(sides) * 2.0 * np.pi / sides
        fx, fy = flatten
        rings = []
        for i, (pt, rad, tz) in enumerate(zip(pts, rads, tans)):
            if i > 0:
                u = u - np.dot(u, tz) * tz
                un = np.linalg.norm(u)
                u, v = (u / un, np.cross(tz, u / un)) if un > 1e-6 else _frame(tz)[:2]
            rad_eff = max(0.003, float(rad))
            rings.append(np.array([pt + (np.cos(a) * fx * u + np.sin(a) * fy * v) * rad_eff for a in ang]))
        faces, uvs = _closed_loft_uv(rings)
        self.add_faces(part, bone_spec, tile, faces, uvs)

    def curved_lock(self, bone_spec, ctrl_pts, tile: int = 8, part: str = 'ice',
                    sides: int = 6, ridge: float = 1.28, steps: int = 5, flatten=(1.0, 0.72)) -> None:
        """Curved anime fur tuft, hair lock, or swept ice-mane blade along a smooth 3D spline!

        ctrl_pts: `[(x, y, z, r), ...]` (>= 3 points). Produces crisp faceted blade cross-section
        with clean root->tip UVs so frost gradients and brushstrokes flow naturally along the curve.
        """
        c = catmull_curve(ctrl_pts, steps).astype(np.float64) if len(ctrl_pts) >= 3 else np.asarray(ctrl_pts, dtype=np.float64)
        pts, rads = c[:, :3], c[:, 3]
        tans = [pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)] for i in range(len(pts))]
        tans = [t / max(np.linalg.norm(t), 1e-8) for t in tans]
        u, v, _ = _frame(tans[0])
        ang = np.arange(sides) * 2.0 * np.pi / sides
        mod = np.where(np.arange(sides) % 2 == 0, ridge, 1.0 / ridge)
        fx, fy = flatten
        rings = []
        for i, (pt, rad, tz) in enumerate(zip(pts, rads, tans)):
            if i > 0:
                u = u - np.dot(u, tz) * tz
                un = np.linalg.norm(u)
                u, v = (u / un, np.cross(tz, u / un)) if un > 1e-6 else _frame(tz)[:2]
            re = max(0.003, float(rad))
            rings.append(np.array([pt + (np.cos(a) * fx * u + np.sin(a) * fy * v) * re * m for a, m in zip(ang, mod)]))
        faces, uvs = _closed_loft_uv(rings)
        self.add_faces(part, bone_spec, tile, faces, uvs)

    def spire(self, bone_spec, base, tip, r_base: float, r_mid: float | None = None,
              tile: int = 7, part: str = 'ice', sides: int = 6, ridge: float = 1.18) -> None:
        p0, p1 = np.asarray(base, dtype=np.float64), np.asarray(tip, dtype=np.float64)
        axis = p1 - p0
        if np.linalg.norm(axis) < 1e-5:
            return
        u, v, _ = _frame(axis)
        rm = r_mid if r_mid is not None else r_base * 0.76
        ang = np.arange(sides) * 2.0 * np.pi / sides
        mod = np.where(np.arange(sides) % 2 == 0, ridge, 1.0 / ridge)
        unit = np.array([(np.cos(a) * u + np.sin(a) * v) * m for a, m in zip(ang, mod)])
        rings = [
            p0 + unit * (r_base * 0.72),
            p0 + axis * 0.14 + unit * r_base,
            p0 + axis * 0.45 + unit * rm,
            p0 + axis * 0.80 + unit * (rm * 0.42),
            p0 + axis * 0.97 + unit * max(0.004, r_base * 0.06),
        ]
        faces, uvs = _closed_loft_uv(rings)
        self.add_faces(part, bone_spec, tile, faces, uvs)

    def crystal_cluster(self, bone_spec, base, main_dir, length: float, radius: float,
                        tile: int = 7, part: str = 'ice', count: int = 3) -> None:
        """Multi-shard anime glacier crystal cluster (1 main spire + angled flanking shards)."""
        p0 = np.asarray(base, dtype=np.float64)
        d = np.asarray(main_dir, dtype=np.float64)
        d /= max(np.linalg.norm(d), 1e-8)
        u, v, _ = _frame(d)
        self.spire(bone_spec, p0, p0 + d * length, radius, radius * 0.75, tile=tile, part=part, sides=6, ridge=1.22)
        for k in range(count - 1):
            ang = k * (2.0 * np.pi / max(1, count - 1)) + 0.6
            tilt = d * 0.82 + (np.cos(ang) * u + np.sin(ang) * v) * 0.56
            tilt /= np.linalg.norm(tilt)
            sub_len = length * (0.62 + 0.12 * (k % 2))
            sub_r = radius * 0.62
            off = (np.cos(ang) * u + np.sin(ang) * v) * (radius * 0.45)
            self.spire(bone_spec, p0 + off, p0 + off + tilt * sub_len, sub_r, sub_r * 0.72, tile=tile, part=part, sides=5, ridge=1.18)

    def blade(self, bone_spec, base, tip, width: float, thickness: float,
              tile: int = 7, part: str = 'ice', normal_hint=(0.0, 0.0, 1.0)) -> None:
        """Sculpted diamond-fuller anime broadsword blade or hanging ribbon."""
        p0, p1 = np.asarray(base, dtype=np.float64), np.asarray(tip, dtype=np.float64)
        axis = p1 - p0
        if np.linalg.norm(axis) < 1e-5:
            return
        z = axis / np.linalg.norm(axis)
        nh = np.asarray(normal_hint, dtype=np.float64)
        side = np.cross(z, nh)
        side = side / np.linalg.norm(side) if np.linalg.norm(side) > 1e-5 else _frame(z)[0]
        thick = np.cross(side, z)
        # 6-vertex cross section (sharp edges + raised central fuller ridge!)
        rings = []
        for frac, ws, ts in [(0.0, 0.82, 1.0), (0.08, 1.0, 1.0), (0.35, 0.94, 0.92),
                             (0.72, 0.86, 0.82), (0.91, 0.40, 0.48), (0.99, 0.04, 0.08)]:
            c = p0 + axis * frac
            w, t = width * 0.5 * ws, thickness * 0.5 * ts
            rings.append(np.array([
                c + side * w,
                c + side * (w * 0.35) + thick * t,
                c - side * (w * 0.35) + thick * t,
                c - side * w,
                c - side * (w * 0.35) - thick * t,
                c + side * (w * 0.35) - thick * t,
            ]))
        faces, uvs = _closed_loft_uv(rings)
        self.add_faces(part, bone_spec, tile, faces, uvs)

    def plate(self, bone_spec, x: float, y: float, z: float, w: float, h: float, d: float,
              part: str = 'ice', tile: int = 7, side: int = 1, trim_tile: int | None = None) -> None:
        """Crisp Gothic lancet beveled plate with planar front-back UVs so shield/armor paintings stay distortion-free."""
        profile = [(0, 1), (.62, .68), (.95, .24), (1, -.18), (.84, -.64), (0, -1), (-.84, -.64), (-1, -.18), (-.95, .24), (-.62, .68)]
        layers = [(.76, -1.0), (1.0, -0.15), (.96, .35), (.78, .78), (.34, 1.0)]
        rings = [np.array([(x + a * w * k, y + b * h * k, z + side * d * t) for a, b in profile]) for k, t in layers]
        faces, _ = _closed_loft_uv(rings)
        # Planar (x, y) UV projection so mirror shield / breastplate filigree aligns perfectly!
        u = np.clip(0.5 + (faces[..., 0] - x) / max(2.0 * w, 1e-4), 0.0, 1.0)
        v = np.clip(0.5 + (faces[..., 1] - y) / max(2.0 * h, 1e-4), 0.0, 1.0)
        self.add_faces(part, bone_spec, tile, faces, np.stack([u, v], axis=-1))
        if trim_tile is not None:
            for s in (-1, 1):
                self.line(bone_spec, [
                    (x, y + h * .80, z + side * d * .78),
                    (x + s * w * .58, y + h * .34, z + side * d * .92),
                    (x + s * w * .64, y - h * .38, z + side * d * .88),
                    (x, y - h * .80, z + side * d * .78),
                ], w * 0.052, trim_tile, part)

    def ring(self, bone_spec, center, radius: float, tube_r: float, tile: int = 7, part: str = 'ice',
             arc=(0.0, 2.0 * np.pi), segs: int = 24, axis: str = 'z', sides: int = 8) -> None:
        c = np.asarray(center, dtype=np.float64)
        a0, a1 = arc
        full = abs((a1 - a0) - 2.0 * np.pi) < 1e-4
        angles = np.linspace(a0, a1, segs, endpoint=not full)
        pts = []
        for a in angles:
            if axis == 'z':
                pts.append(c + np.array([radius * np.cos(a), radius * np.sin(a), 0.0]))
            elif axis == 'y':
                pts.append(c + np.array([radius * np.cos(a), 0.0, radius * np.sin(a)]))
            else:
                pts.append(c + np.array([0.0, radius * np.cos(a), radius * np.sin(a)]))
        if full:
            pts.append(pts[0])
        self.tube(bone_spec, [(p[0], p[1], p[2], tube_r) for p in pts], tile=tile, part=part, sides=sides)

    def robe(self, bone_spec, y_bottom: float, y_top: float, rx_fn, rz_fn,
             tile: int = 4, part: str = 'body', rings_n: int = 14, segs: int = 36,
             folds: int = 8, fold_amp: float = 0.045, z_offset_fn=None, thickness: float = 0.026,
             scallop_amp: float = 0.022) -> None:
        """High-resolution closed double-walled pleated anime cathedral robe with crisp cylindrical UVs."""
        ys = np.linspace(y_bottom, y_top, rings_n)
        ang = np.arange(segs) * 2.0 * np.pi / segs
        u_ring = np.array([1.0 - abs(2.0 * (j / segs) - 1.0) for j in range(segs)], dtype=np.float64)
        outer_rings, inner_rings, v_out, v_in = [], [], [], []
        for idx, y in enumerate(ys):
            frac = idx / max(1, rings_n - 1)
            rx, rz = float(rx_fn(frac)), float(rz_fn(frac))
            zc = float(z_offset_fn(frac)) if z_offset_fn else 0.0
            ripple = 1.0 + fold_amp * ((1.0 - frac) ** 1.15) * (0.75 * np.cos(folds * ang) + 0.25 * np.cos(2 * folds * ang))
            y_wave = y + (scallop_amp * np.cos(folds * ang) if idx == 0 else (scallop_amp * 0.45 * np.cos(folds * ang) if idx == 1 else 0.0))
            out_r = np.column_stack([rx * ripple * np.sin(ang), np.broadcast_to(y_wave, segs), zc + rz * ripple * np.cos(ang)])
            in_rx, in_rz = max(0.03, rx - thickness), max(0.03, rz - thickness)
            in_r = np.column_stack([in_rx * ripple * np.sin(ang), np.broadcast_to(y_wave + (0.012 if idx == 0 else 0.0), segs), zc + in_rz * ripple * np.cos(ang)])
            outer_rings.append(out_r)
            inner_rings.append(in_r)
            v_out.append(frac)
            v_in.append(frac)
        loop_rings = outer_rings + list(reversed(inner_rings)) + [outer_rings[0]]
        loop_vs = v_out + list(reversed(v_in)) + [v_out[0]]
        tris, uvs = [], []
        for i in range(len(loop_rings) - 1):
            r0, r1 = loop_rings[i], loop_rings[i + 1]
            v0, v1 = loop_vs[i], loop_vs[i + 1]
            for j in range(segs):
                jn = (j + 1) % segs
                u0, u1 = u_ring[j], u_ring[jn]
                tris.append([r0[j], r0[jn], r1[jn]])
                uvs.append([[u0, v0], [u1, v0], [u1, v1]])
                tris.append([r0[j], r1[jn], r1[j]])
                uvs.append([[u0, v0], [u1, v1], [u0, v1]])
        faces, uv_arr = _ensure_outward(np.asarray(tris, dtype=np.float64), np.asarray(uvs, dtype=np.float64))
        self.add_faces(part, bone_spec, tile, faces, uv_arr)

    def cape_mantle(self, bone_spec, y_bottom: float, y_top: float, rx_bot: float, rz_bot: float,
                    rx_top: float, rz_top: float, tile: int = 9, part: str = 'ice',
                    z_shift: float = -0.02, segs: int = 36, scallops: int = 8) -> None:
        self.robe(
            bone_spec, y_bottom, y_top,
            rx_fn=lambda f: rx_bot * (1 - f) + rx_top * f,
            rz_fn=lambda f: rz_bot * (1 - f) + rz_top * f,
            tile=tile, part=part, rings_n=9, segs=segs,
            folds=scallops, fold_amp=0.055,
            z_offset_fn=lambda f: z_shift * (1 - f),
            thickness=0.022, scallop_amp=0.032,
        )

    def sculpted_hand(self, bone_spec, wrist, palm_dir, side: int, scale: float = 1.0,
                      tile: int = 3, part: str = 'body', grip: float = 0.4) -> None:
        """Articulated 5-finger anime hand/gauntlet (palm + thumb + 4 individually tapered 2-segment fingers)."""
        w = np.asarray(wrist, dtype=np.float64)
        d = np.asarray(palm_dir, dtype=np.float64)
        d /= max(np.linalg.norm(d), 1e-8)
        # Inward palm normal points toward body center (-side * X) + forward
        inward = np.array([-side * 0.85, 0.0, 0.52], dtype=np.float64)
        inward = inward - d * np.dot(inward, d)
        inward /= max(np.linalg.norm(inward), 1e-8)
        across = np.cross(d, inward)
        across /= max(np.linalg.norm(across), 1e-8)

        # Sculpted palm block
        palm_c = w + d * (0.048 * scale)
        self.tube(bone_spec, [
            (w[0], w[1], w[2], 0.036 * scale),
            (palm_c[0], palm_c[1], palm_c[2], 0.046 * scale),
            (*(w + d * (0.088 * scale)), 0.042 * scale),
        ], tile=tile, part=part, sides=10, flatten=(1.25, 0.65))

        # 4 articulated fingers (index, middle, ring, pinky)
        for idx, (off_u, flen, frad) in enumerate([(-0.030, 0.072, 0.011), (-0.010, 0.080, 0.0115),
                                                   (0.011, 0.074, 0.011), (0.030, 0.058, 0.0095)]):
            knuckle = w + d * (0.086 * scale) + across * (off_u * scale)
            mid = knuckle + (d * (1.0 - 0.35 * grip) + inward * (0.55 * grip)) * (flen * 0.55 * scale)
            tip = mid + (d * (1.0 - 0.75 * grip) + inward * (0.95 * grip)) * (flen * 0.48 * scale)
            self.tube(bone_spec, [(*knuckle, frad * scale), (*mid, frad * 0.88 * scale), (*tip, frad * 0.55 * scale)],
                      tile=tile, part=part, sides=6)

        # Articulated opposable thumb
        t0 = w + d * (0.038 * scale) - across * (0.036 * scale) + inward * (0.016 * scale)
        t1 = t0 + (d * 0.55 - across * 0.45 + inward * 0.65) * (0.045 * scale)
        t2 = t1 + (d * 0.35 + inward * 0.85) * (0.036 * scale)
        self.tube(bone_spec, [(*t0, 0.013 * scale), (*t1, 0.011 * scale), (*t2, 0.008 * scale)],
                  tile=tile, part=part, sides=6)

    def sculpted_pauldron(self, bone_spec, center, side: int, scale: float = 1.0,
                          tile: int = 7, part: str = 'ice', trim_tile: int = 2) -> None:
        """Multi-tiered curved anime glacier-ice Gothic knight pauldron (inspired by frost_brute/tracery.py)."""
        c = np.asarray(center, dtype=np.float64)
        # 3 overlapping tiered ice shells curving over the shoulder
        for tier, (dy, dx, rx, ry, rz) in enumerate([
            (0.00, 0.02, 0.165, 0.125, 0.165),
            (-0.075, 0.065, 0.155, 0.095, 0.150),
            (0.055, 0.045, 0.130, 0.085, 0.135),
        ]):
            self.stone(bone_spec, c + np.array([side * dx * scale, dy * scale, 0.0]),
                       (rx * scale, ry * scale, rz * scale), tile=tile, part=part,
                       rot=(0.0, 0.0, -side * (16 + tier * 8)), taper=-0.18, n=14)
        # Sharp sweeping upward glacier fin crown on outer shoulder
        self.curved_lock(bone_spec, [
            (*(c + np.array([side * 0.04 * scale, 0.02 * scale, 0.0])), 0.095 * scale),
            (*(c + np.array([side * 0.16 * scale, 0.11 * scale, -0.02 * scale])), 0.068 * scale),
            (*(c + np.array([side * 0.27 * scale, 0.23 * scale, -0.04 * scale])), 0.014 * scale),
        ], tile=8, part=part, sides=6, ridge=1.25)
        self.curved_lock(bone_spec, [
            (*(c + np.array([side * 0.05 * scale, 0.04 * scale, -0.06 * scale])), 0.068 * scale),
            (*(c + np.array([side * 0.15 * scale, 0.14 * scale, -0.10 * scale])), 0.046 * scale),
            (*(c + np.array([side * 0.22 * scale, 0.25 * scale, -0.13 * scale])), 0.010 * scale),
        ], tile=8, part=part, sides=5, ridge=1.20)
        # Lower dark basalt bevel rim hugging cleanly under the glacier pauldron shell
        self.stone(bone_spec, c + np.array([side * 0.04 * scale, -0.115 * scale, 0.0]),
                   (0.145 * scale, 0.042 * scale, 0.148 * scale), tile=trim_tile, part='body',
                   rot=(0.0, 0.0, -side * 22), n=12)


def hem_weights(y_bot: float, y_top: float, upper_bone: str, lower_front: str, lower_back: str):
    """Continuous vertical + front/back skirt skinning weight function (inspired by anime-flare)."""
    span = max(1e-4, y_top - y_bot)

    def _w(verts: np.ndarray):
        v = np.asarray(verts, dtype=np.float64)
        t = np.clip((v[:, 1] - y_bot) / span, 0.0, 1.0)
        w_up = t * t * (3.0 - 2.0 * t)
        w_lo = 1.0 - w_up
        z_front = np.clip((v[:, 2] + 0.08) / 0.16, 0.0, 1.0)
        out = []
        for wu, wl, zf in zip(w_up, w_lo, z_front):
            entry = []
            if wu > 1e-4:
                entry.append((upper_bone, float(wu)))
            if wl * zf > 1e-4:
                entry.append((lower_front, float(wl * zf)))
            if wl * (1.0 - zf) > 1e-4:
                entry.append((lower_back, float(wl * (1.0 - zf))))
            out.append(entry)
        return out

    return _w


def spine_weights(joints_y: list[tuple[str, float]]):
    ordered = sorted(joints_y, key=lambda kv: kv[1])
    names = [k for k, _ in ordered]
    ys = np.array([y for _, y in ordered], dtype=np.float64)

    def _w(verts: np.ndarray):
        v = np.asarray(verts, dtype=np.float64)
        out = []
        for y in v[:, 1]:
            if y <= ys[0]:
                out.append([(names[0], 1.0)])
            elif y >= ys[-1]:
                out.append([(names[-1], 1.0)])
            else:
                i = int(np.searchsorted(ys, y)) - 1
                t = float((y - ys[i]) / max(1e-5, ys[i + 1] - ys[i]))
                t = t * t * (3.0 - 2.0 * t)
                out.append([(names[i], 1.0 - t), (names[i + 1], t)])
        return out

    return _w


def z_chain_weights(joints_z: list[tuple[str, float]]):
    ordered = sorted(joints_z, key=lambda kv: kv[1])
    names = [k for k, _ in ordered]
    zs = np.array([z for _, z in ordered], dtype=np.float64)

    def _w(verts: np.ndarray):
        v = np.asarray(verts, dtype=np.float64)
        out = []
        for z in v[:, 2]:
            if z <= zs[0]:
                out.append([(names[0], 1.0)])
            elif z >= zs[-1]:
                out.append([(names[-1], 1.0)])
            else:
                i = int(np.searchsorted(zs, z)) - 1
                t = float((z - zs[i]) / max(1e-5, zs[i + 1] - zs[i]))
                t = t * t * (3.0 - 2.0 * t)
                out.append([(names[i], 1.0 - t), (names[i + 1], t)])
        return out

    return _w


def limb_weights(upper: str, lower: str, joint_y: float, blend_band: float = 0.09):
    """Smooth continuous skinning across a knee/elbow/hock joint so bent limbs never split open."""
    lo, hi = joint_y - blend_band, joint_y + blend_band
    span = max(1e-4, hi - lo)

    def _w(verts: np.ndarray):
        v = np.asarray(verts, dtype=np.float64)
        t = np.clip((v[:, 1] - lo) / span, 0.0, 1.0)
        t = t * t * (3.0 - 2.0 * t)
        out = []
        for wu in t:
            wl = 1.0 - float(wu)
            if wu >= 0.999:
                out.append([(upper, 1.0)])
            elif wl >= 0.999:
                out.append([(lower, 1.0)])
            else:
                out.append([(upper, float(wu)), (lower, wl)])
        return out

    return _w

"""Carved forms shared by armoured, furred and robed creatures: bevelled plates laid onto a body, curved cloth sheets,
fur tufts, cut gems and glowing cracks. Extends `kit_frost.Sculpture`; same axes (metres, +Y up, +Z forward).

Every solid is closed. UV of a plate: u runs from its rim (0) to its ridge (1), v from its bottom to its top, so one
painted tile gives every plate the same bright rim whatever its outline.
"""
from __future__ import annotations
import numpy as np
from kit_frost import Sculpture, _closed_loft_uv, _ensure_outward, _frame


def unit(v) -> np.ndarray:
    v = np.asarray(v, dtype=np.float64)
    return v / max(float(np.linalg.norm(v)), 1e-9)


def _smooth(rows: np.ndarray, steps: int) -> np.ndarray:
    """Catmull-Rom through every row of numbers."""
    if steps <= 1 or len(rows) < 3:
        return rows
    p = np.vstack([2 * rows[0] - rows[1], rows, 2 * rows[-1] - rows[-2]])
    out = []
    for i in range(1, len(p) - 2):
        for t in np.arange(steps) / steps:
            a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.asarray(out + [rows[-1]])


class Carved(Sculpture):
    def __init__(self, part_names=('body', 'ice')):
        super().__init__(part_names)
        self.crease: float | None = None
        self._from: dict[str, int] = {}

    def add_faces(self, part, bone_spec, tile, faces, uvs=None, crease=None) -> None:
        super().add_faces(part, bone_spec, tile, faces, uvs)
        angle = crease if crease is not None else self.crease
        if angle is not None:
            self.parts[part][-1] = (*self.parts[part][-1], float(angle))

    # -- masses ---------------------------------------------------------------------------------------------------
    def loft(self, bone_spec, sections, tile: int, part: str = 'body', axis: str = 'y', n: int = 16,
             steps: int = 1, power: float = 2.0, crease=None) -> None:
        """A body of changing cross-section. Section: (x, y, z, half width, reach forward or up, reach back or down[, power]).
        Power 2 is an ellipse, below 2 pulls it towards a keel, above 2 squares it."""
        rows = _smooth(np.asarray([(*s, power)[:7] if len(s) == 6 else s for s in sections], dtype=np.float64), steps)
        ang = (np.arange(n) + (.0 if n % 2 == 0 else .5)) * 2 * np.pi / n
        sin, cos = np.sin(ang), np.cos(ang)
        rings = []
        for x, y, z, w, front, back, p in rows:
            e = 2 / max(p, .6)
            a = np.sign(sin) * np.abs(sin) ** e * max(w, .002)
            b = np.sign(cos) * np.abs(cos) ** e
            b = np.where(b > 0, b * max(front, .002), b * max(back, .002))
            rings.append(np.stack([x + a, y + 0 * a, z + b] if axis == 'y' else [x + a, y + b, z + 0 * a], 1))
        faces, uvs = _closed_loft_uv(rings)
        self.add_faces(part, bone_spec, tile, faces, uvs, crease)

    def gem(self, bone_spec, centre, axis, up: float, down: float, r: float, tile: int, part: str = 'ice',
            sides: int = 6, flat: float = 1.0, belt: float = .12) -> None:
        """A long cut crystal: two points and a narrow belt, every facet flat."""
        c, d = np.asarray(centre, dtype=np.float64), unit(axis)
        u, v, _ = _frame(d)
        ang = np.arange(sides) * 2 * np.pi / sides
        ring = np.array([np.cos(t) * u + np.sin(t) * v * flat for t in ang])
        rows = [(-down, .03), (-down * .16, .86), (0, 1.0), (up * belt, .9), (up, .03)]
        faces, uvs = _closed_loft_uv([c + d * h + ring * r * k for h, k in rows])
        self.add_faces(part, bone_spec, tile, faces, uvs, 12)

    def tuft(self, bone_spec, root, tip, width: float, thick: float, out, tile: int, part: str = 'ice',
             lift: float = .0, sway: float = .0) -> None:
        """One clump of fur or frost: broad near its root, ridged, drawn to a point, arching towards `out`."""
        a, b, o = np.asarray(root, float), np.asarray(tip, float), unit(out)
        d = unit(b - a)
        o = unit(o - d * np.dot(o, d))
        side = np.cross(d, o)
        length = np.linalg.norm(b - a)
        rings = []
        for t, w in ((0, .5), (.2, .95), (.42, 1.0), (.66, .68), (.86, .3), (1, .02)):
            p = a + (b - a) * t + (o * lift + side * sway) * length * np.sin(np.pi * min(1, t * 1.05)) * (1 - .35 * t)
            rings.append(np.array([p + side * width * w * .5, p + o * thick * w, p - side * width * w * .5, p - o * thick * w * .45]))
        faces, uvs = _closed_loft_uv(rings)
        self.add_faces(part, bone_spec, tile, faces, uvs, 25)

    # -- sheets ---------------------------------------------------------------------------------------------------
    def sheet(self, bone_spec, f, nu: int, nv: int, thick: float, tile: int, part: str = 'body',
              uv=lambda u, v: (u, v), crease=50, flip: bool = False) -> None:
        """Cloth or a curved lame: `f(u, v)` gives its outer face for u, v in 0..1; it is closed by an inner face and rims."""
        us, vs = np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)
        P = np.array([[f(u, v) for u in us] for v in vs], dtype=np.float64)
        T = np.array([[uv(u, v) for u in us] for v in vs], dtype=np.float64)
        n = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))
        n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
        Q = P - n * thick * (-1 if flip else 1)
        tris, tex = [], []

        def quad(a, b, c, d, ta, tb, tc, td):
            tris.extend(([a, b, c], [a, c, d]))
            tex.extend(([ta, tb, tc], [ta, tc, td]))

        for j in range(nv):
            for i in range(nu):
                quad(P[j, i], P[j, i + 1], P[j + 1, i + 1], P[j + 1, i], T[j, i], T[j, i + 1], T[j + 1, i + 1], T[j + 1, i])
                quad(Q[j, i], Q[j + 1, i], Q[j + 1, i + 1], Q[j, i + 1], T[j, i], T[j + 1, i], T[j + 1, i + 1], T[j, i + 1])
        rim = [(0, i) for i in range(nu)] + [(j, nu) for j in range(nv)] + [(nv, i) for i in range(nu, 0, -1)] + [(j, 0) for j in range(nv, 0, -1)]
        for a, b in zip(rim, rim[1:] + rim[:1]):
            quad(P[a], Q[a], Q[b], P[b], T[a], T[a], T[b], T[b])
        faces, uvs = _ensure_outward(np.asarray(tris), np.asarray(tex))
        self.add_faces(part, bone_spec, tile, faces, uvs, crease)

    def fresh(self, on: bool = True) -> None:
        """From here on, plates and cracks see only what is carved after this call (`on=False`: everything again)."""
        self._from = {k: len(v) for k, v in self.parts.items()} if on else {}

    # -- things laid onto a surface --------------------------------------------------------------------------------
    def hit(self, point, way, only: tuple[str, ...] | None = None) -> np.ndarray | None:
        """Where a line through `point`, seen from the side `way` looks out to, first meets what is carved so far."""
        w, o = unit(way), np.asarray(point, dtype=np.float64) + unit(way) * 4
        best = None
        for name, solids in self.parts.items():
            if only and name not in only:
                continue
            for solid in solids[self._from.get(name, 0):]:
                a = solid[2][:, 0]
                e1, e2 = solid[2][:, 1] - a, solid[2][:, 2] - a
                h = np.cross(-w, e2)
                det = np.einsum('ij,ij->i', e1, h)
                ok = np.abs(det) > 1e-12
                k = np.where(ok, 1 / np.where(ok, det, 1), 0)
                s = o - a
                u = np.einsum('ij,ij->i', s, h) * k
                q = np.cross(s, e1)
                v = (q @ -w) * k
                t = np.einsum('ij,ij->i', e2, q) * k
                t = t[ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t > 0)]
                if len(t) and (best is None or t.min() < best):
                    best = float(t.min())
        return None if best is None else o - w * best

    def slab(self, bone_spec, outline, way, thick: float, tile: int, part: str = 'body', crown: float = .02,
             bevel: float = .2, ridge=(.06, .72), sink: float = .015, stiff: float = .0, only=None, up=(0, 1, 0), crease=22, reach: float | None = None) -> None:
        """A bevelled plate laid on the body. `outline` lists points in space; only their place across `way` counts, their
        depth is found on the surface below. `crown` raises the middle, drawn in to a ridge (`ridge`: width, height kept).
        `stiff` 0 follows the surface, 1 stays a flat plate. Nothing farther than `reach` from the outline's own
        depth counts as the body (a hand plate must not be laid on the hip behind it)."""
        w = unit(way)
        right = unit(np.cross(np.asarray(up, float), w))
        top = np.cross(w, right)
        pts = np.asarray(outline, dtype=np.float64)
        flat = np.stack([pts @ right, pts @ top], 1)
        mid = (flat.min(0) + flat.max(0)) / 2
        dense = []
        for p, q in zip(flat, np.roll(flat, -1, 0)):
            k = max(1, int(np.ceil(np.linalg.norm(q - p) / max(.11, np.ptp(flat, axis=0).max() * .34))))
            dense.extend(p + (q - p) * i / k for i in range(k))
        rim = np.asarray(dense)

        level_of = float(pts.mean(0) @ w)

        def ground(p):
            for k in (1, .9, .78, .62, .4, .15, 0):
                at = self.hit((mid + (p - mid) * k) @ np.stack([right, top]), w, only)
                if at is not None and (reach is None or abs(at @ w - level_of) < reach):
                    return float(at @ w)
            return level_of

        rings_flat = [rim, mid + (rim - mid) * (1 - bevel), mid + (rim - mid) * np.asarray([ridge[0], ridge[1]])]
        depth = [np.array([ground(p) for p in r]) for r in rings_flat]
        level = max(d.max() for d in depth)
        depth = [d + (level - d) * stiff for d in depth]

        def ring(i, h):
            return rings_flat[i] @ np.stack([right, top]) + np.outer(depth[i] + h, w)

        lo, span = flat[:, 1].min(), max(np.ptp(flat[:, 1]), 1e-6)
        rows = [(0, -sink, 0), (0, thick * .55, .03), (1, thick, .3), (2, thick + crown, 1)]
        rings = [ring(i, h) for i, h, _ in rows]
        faces, uvs = _closed_loft_uv(rings)
        # u: rim to ridge; v: height on the plate
        n = len(rim)
        inward = np.concatenate([np.repeat([[rows[k][2]] * 3], n * 2, 0) for k in range(3)] + [np.zeros((n, 3)), np.ones((n, 3))])
        for k in range(3):
            a, b = rows[k][2], rows[k + 1][2]
            inward[k * 2 * n:(k + 1) * 2 * n] = np.tile([[a, a, b], [a, b, b]], (n, 1))
        height = (faces @ top - lo) / span
        turned = np.linalg.norm(faces[0, 0] - rings[0][0]) > 1e-9
        self.add_faces(part, bone_spec, tile, faces, np.stack([inward[:, ::-1] if turned else inward, np.clip(height, 0, 1)], -1), crease)

    def crack(self, bone_spec, pts, way, width: float, tile: int, part: str = 'body', raise_by: float = .004, only=None) -> None:
        """A glowing fissure drawn on the surface, wide in its middle and gone at its ends."""
        w = unit(way)
        p = np.asarray(pts, dtype=np.float64)
        line = [p[0]]
        for a, b in zip(p, p[1:]):
            k = max(1, int(np.linalg.norm(b - a) / .05))
            line.extend(a + (b - a) * i / k for i in range(1, k + 1))
        at, last = [], None
        for q in line:
            found = self.hit(q, w, only)
            last = found if found is not None else (q if last is None else q + w * ((last - q) @ w))
            at.append(last)
        at = np.asarray(at)
        rings = []
        for i, q in enumerate(at):
            d = unit(at[min(i + 1, len(at) - 1)] - at[max(i - 1, 0)])
            side = unit(np.cross(d, w))
            t = i / (len(at) - 1)
            half = width * .5 * max(.12, np.sin(np.pi * (.12 + .86 * t)) ** .7)
            rings.append(np.array([q + side * half - w * .006, q + w * raise_by, q - side * half - w * .006, q - w * .012]))
        faces, uvs = _closed_loft_uv(rings)
        self.add_faces(part, bone_spec, tile, faces, uvs, 70)

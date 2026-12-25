"""Smooth bending of space, so skin, paint, bones, eyes and fur points all move together. +Z up, faces -Y."""
import numpy as np
from numba import njit, prange

CENTRE = .04                                   # Half width of the soft fold at the middle plane.
GROUND = .06                                   # Height over which vertical bending fades out at the floor.


def cubic(t):
    """Four B-spline weights for a share t of one lattice step."""
    return np.stack([(1 - t)**3, 3 * t**3 - 6 * t**2 + 4, -3 * t**3 + 3 * t**2 + 3 * t + 1, t**3], -1) / 6


@njit(parallel=True, cache=True)
def _move(P, low, cell, C, centre, ground, out):
    """Same sum as Lattice.basis times the offsets, without building tables: millions of points stay cheap."""
    nx, ny, nz = C.shape[:3]
    for i in prange(len(P)):
        x, y, z = P[i]
        q = (np.sqrt(x * x + centre * centre) - centre, y, z)
        w, at = np.empty((3, 4)), np.empty(3, np.int64)
        for k in range(3):
            t = min(max((q[k] - low[k]) / cell, 0.), (nx, ny, nz)[k] - 3 - 1e-9)
            at[k] = int(t)
            t -= at[k]
            w[k, 0], w[k, 1] = (1 - t)**3 / 6, (3 * t**3 - 6 * t**2 + 4) / 6
            w[k, 2], w[k, 3] = (-3 * t**3 + 3 * t**2 + 3 * t + 1) / 6, t**3 / 6
        ux = uy = uz = 0.
        for a in range(4):
            for b in range(4):
                wab = w[0, a] * w[1, b]
                for c in range(4):
                    s = wab * w[2, c]
                    o = C[at[0] + a, at[1] + b, at[2] + c]
                    ux += s * o[0]
                    uy += s * o[1]
                    uz += s * o[2]
        up = max(z, 0.) / ground
        out[i, 0], out[i, 1], out[i, 2] = ux * np.tanh(x / centre), uy, uz * (1 - np.exp(-up * up))


class Lattice:
    """Control offsets on an even lattice covering one half of the creature."""
    def __init__(self, low, high, cell, offsets=None):
        self.low, self.cell = np.asarray(low, float), float(cell)
        self.shape = tuple(int(n) + 4 for n in np.ceil((np.asarray(high, float) - self.low) / cell))
        self.offsets = np.zeros((*self.shape, 3)) if offsets is None else np.asarray(offsets, float)
        if self.offsets.shape != (*self.shape, 3):
            raise ValueError(f'Lattice expects {(*self.shape, 3)} offsets, got {self.offsets.shape}')

    def basis(self, P):
        """Control index (n, 64) and weight (n, 64) of every point; outside points use the border."""
        q = np.asarray(P, float).copy()
        q[:, 0] = np.sqrt(q[:, 0]**2 + CENTRE**2) - CENTRE     # Level at the middle plane: no crease.
        q = np.clip((q - self.low) / self.cell, 0, np.array(self.shape) - 3 - 1e-9)
        i = q.astype(int)
        w = cubic(q - i)
        steps = np.arange(4)
        index = np.ravel_multi_index(((i[:, 0, None, None, None] + steps[:, None, None]), (i[:, 1, None, None, None] + steps[:, None]),
                                      (i[:, 2, None, None, None] + steps)), self.shape)
        weight = w[:, 0, :, None, None] * w[:, 1, None, :, None] * w[:, 2, None, None, :]
        return index.reshape(len(q), 64), weight.reshape(len(q), 64)

    @staticmethod
    def hold(P):
        """No sideways motion on the middle plane, no vertical motion on the floor."""
        P = np.asarray(P, float)
        return np.stack([np.tanh(P[:, 0] / CENTRE), np.ones(len(P)), 1 - np.exp(-(np.maximum(P[:, 2], 0) / GROUND)**2)], 1)

    def move(self, P):
        P = np.ascontiguousarray(P, float)
        out = np.empty_like(P)
        _move(P, self.low, self.cell, np.ascontiguousarray(self.offsets), CENTRE, GROUND, out)
        return out


def box_points(low, high, step):
    axes = [np.arange(a, b + step, step) for a, b in zip(low, high)]
    return np.stack(np.meshgrid(*axes, indexing='ij'), -1).reshape(-1, 3)


class Warp:
    """Maps fitted space back to the rest design; several lattices add up, coarse to fine."""
    def __init__(self, lattices=()):
        self.lattices = list(lattices)

    def back(self, P):
        P = np.asarray(P, float)
        out = P.copy()
        for g in self.lattices:
            out += g.move(P)
        return out

    def forward(self, P, rounds=60):
        """Where a rest point lands in fitted space."""
        P = np.atleast_2d(np.asarray(P, float))
        side = np.where(P[:, :1] < 0, -1., 1.) * [1, 0, 0] + [0, 1, 1]
        goal = P * side
        q = goal.copy()
        for _ in range(rounds):
            q = goal - (self.back(q) - q)
        error = np.abs(self.back(q) - goal).max()
        if error > 1e-4:
            raise ValueError(f'Warp cannot be inverted here (off by {error * 1000:.2f} mm)')
        return q * side

    def squeeze(self, low, high, step=.03):
        """Smallest and largest local volume change; below zero the space folds over itself."""
        volume = np.linalg.det(self.stretch(box_points(low, high, step)))
        return float(volume.min()), float(volume.max())

    def stretch(self, P, e=1e-3):
        """Local 3x3 change of the back mapping at every point."""
        return np.stack([(self.back(P + v) - self.back(P - v)) / (2 * e) for v in np.eye(3) * e], 2)

    def to_json(self):
        return [{'low': g.low.tolist(), 'cell': g.cell, 'shape': list(g.shape),
                 'offsets_mm': np.round(g.offsets.ravel() * 1000, 2).tolist()} for g in self.lattices]

    @classmethod
    def from_json(cls, rows):
        out = []
        for r in rows:
            shape = tuple(r['shape'])
            high = np.array(r['low']) + (np.array(shape) - 4) * r['cell'] - 1e-6
            out.append(Lattice(r['low'], high, r['cell'], np.array(r['offsets_mm'], float).reshape(*shape, 3) / 1000))
        return cls(out)

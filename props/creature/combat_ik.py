"""Reusable combat animation & IK toolkit for humanoid and quadruped creatures.

Extracted and generalized from `motion_frost_brute.py` + `rig.py` spring solver so every
new creature shares:
  - smoothstep & anticipation-snap curves (`smooth`, `bump`, `eval_keys`)
  - quaternion shortest-arc alignment (`align`)
  - exact 2-bone analytical IK (`solve_two_bone`) with knee/elbow pole vector
  - PoseBuilder (`RigPose`) that computes local `(translation, xyzw_quat)` for any bone hierarchy
  - secondary spring motion (`spring_angle`) for trailing robes, ribbons, tails, and ears
"""
from __future__ import annotations
import numpy as np
from scipy.spatial.transform import Rotation as Rot

TAU = 2.0 * np.pi


def smooth(t):
    x = np.clip(t, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def bump(t: float, a: float, b: float, c: float, d: float) -> float:
    return float(smooth((t - a) / max(b - a, 1e-6)) * (1.0 - smooth((t - c) / max(d - c, 1e-6))))


def align(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """3x3 shortest-arc rotation matrix taking direction `a` to direction `b`."""
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na < 1e-8 or nb < 1e-8:
        return np.eye(3)
    x, y = a / na, b / nb
    dot = float(np.clip(np.dot(x, y), -1.0, 1.0))
    if dot < -0.9999:
        perp = np.cross(x, [1.0, 0.0, 0.0] if abs(x[0]) < 0.9 else [0.0, 1.0, 0.0])
        perp /= np.linalg.norm(perp)
        return Rot.from_rotvec(np.pi * perp).as_matrix()
    return Rot.from_quat([*np.cross(x, y), 1.0 + dot]).as_matrix()


def euler_mat(pitch: float = 0.0, yaw: float = 0.0, roll: float = 0.0) -> np.ndarray:
    return Rot.from_euler('xyz', [pitch, yaw, roll], degrees=True).as_matrix()


def eval_keys(rows: list[tuple[float, list[float] | None]], t: float,
              load_t: float | None = None, hit_t: float | None = None,
              lead_n: int = 5, lead_offsets: list[float] | None = None) -> np.ndarray:
    """Interpolate combat keyframe table with anticipation hold (`load_t` -> `hit_t`) and body-leads-weapon lag."""
    old = np.asarray(rows[0][1], dtype=np.float64)
    n = len(old)
    for (start, _), (stop, new_row) in zip(rows, rows[1:]):
        new = old if new_row is None else np.asarray(new_row, dtype=np.float64)
        if t <= stop + 1e-9:
            spans = np.full(n, start, dtype=np.float64)
            if hit_t is not None and load_t is not None and abs(stop - hit_t) < 1e-6:
                spans[:] = load_t
                if lead_offsets:
                    for i, off in enumerate(lead_offsets[:min(lead_n, n)]):
                        spans[i] = max(start, load_t - off)
            denom = np.maximum(stop - spans, 1e-6)
            return old + (new - old) * smooth((t - spans) / denom)
        old = new
    return old


class RigPose:
    """World-space pose builder converting bone world rotations/positions + 2-bone IK to local glTF TRS."""

    def __init__(self, rest: dict[str, tuple[str | None, tuple[float, float, float]]]):
        self.rest = {k: (p, np.asarray(pt, dtype=np.float64)) for k, (p, pt) in rest.items()}
        self.pos: dict[str, np.ndarray] = {}
        self.world: dict[str, np.ndarray] = {}
        self.local: dict[str, tuple[np.ndarray, np.ndarray]] = {}

    def put(self, bone: str, R: np.ndarray | None = None, target: np.ndarray | list[float] | None = None) -> None:
        R = np.eye(3) if R is None else np.asarray(R, dtype=np.float64)
        parent, rest_pt = self.rest[bone]
        Q = self.world[parent] if parent else np.eye(3)
        origin = self.pos[parent] if parent else np.zeros(3)
        if target is None:
            parent_rest = self.rest[parent][1] if parent else np.zeros(3)
            target = origin + Q @ (rest_pt - parent_rest)
        else:
            target = np.asarray(target, dtype=np.float64)
        self.pos[bone] = target
        self.world[bone] = R
        self.local[bone] = (Q.T @ (target - origin), Rot.from_matrix(Q.T @ R).as_quat())

    def put_rel(self, bone: str, local_R: np.ndarray) -> None:
        """Rotate `bone` by `local_R` relative to its parent's current world orientation."""
        parent = self.rest[bone][0]
        Q = self.world[parent] if parent else np.eye(3)
        self.put(bone, Q @ local_R)

    def bend(self, a: str, b: str, c: str, goal: np.ndarray | list[float],
             pole: np.ndarray | list[float], end_R: np.ndarray | None = None,
             max_stretch: float = 0.0, min_mid_y: float | None = None) -> None:
        """Solve 2-bone analytical IK for chain `a -> b -> c` reaching world-space `goal`."""
        parent = self.rest[a][0]
        origin = self.pos[parent] + self.world[parent] @ (self.rest[a][1] - self.rest[parent][1])
        u = self.rest[b][1] - self.rest[a][1]
        w = self.rest[c][1] - self.rest[b][1]
        l1, l2 = float(np.linalg.norm(u)), float(np.linalg.norm(w))
        goal = np.asarray(goal, dtype=np.float64)
        d = goal - origin
        length = float(np.linalg.norm(d))
        if length < 1e-6:
            d = np.array([0.0, -1.0, 0.0])
            length = 1e-6
        else:
            d = d / length
        max_len = (l1 + l2) * 0.998 + max_stretch
        min_len = abs(l1 - l2) + 0.004
        if length > max_len:
            length = max_len
            goal = origin + d * length
        elif length < min_len:
            length = min_len
            goal = origin + d * length
        along = (l1 * l1 - l2 * l2 + length * length) / (2.0 * length)
        pole = np.asarray(pole, dtype=np.float64)
        perp = pole - d * float(np.dot(pole, d))
        pn = float(np.linalg.norm(perp))
        if pn < 1e-6:
            perp = np.cross(d, [1.0, 0.0, 0.0] if abs(d[0]) < 0.9 else [0.0, 0.0, 1.0])
            pn = float(np.linalg.norm(perp))
        perp /= pn
        mid = origin + d * along + perp * np.sqrt(max(1e-6, l1 * l1 - along * along))
        if min_mid_y is not None and mid[1] < min_mid_y:
            mid[1] = min_mid_y
        self.put(a, align(u, mid - origin), origin)
        self.put(b, align(w, goal - mid), mid)
        self.put(c, np.eye(3) if end_R is None else end_R, goal)


def stride_foot(phase: float, rest_foot: np.ndarray, stride_z: float, lift_y: float,
                stance_share: float = 0.5) -> np.ndarray:
    """Zero-slip in-place foot trajectory: constant -Z velocity during stance, smooth arc in swing."""
    q = phase % 1.0
    foot = rest_foot.copy()
    if q < stance_share:
        u = q / stance_share  # 0..1 on ground, moving from +stride_z to -stride_z
        foot[2] += stride_z * (1.0 - 2.0 * u)
    else:
        u = (q - stance_share) / (1.0 - stance_share)  # 0..1 in air, returning -stride_z -> +stride_z
        foot[2] += stride_z * (-1.0 + 2.0 * float(smooth(u)))
        foot[1] += lift_y * (np.sin(np.pi * u) ** 1.6)
    return foot

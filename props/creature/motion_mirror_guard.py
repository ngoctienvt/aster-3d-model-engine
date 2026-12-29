"""Mirror Guard (Vệ Binh Gương) 30 FPS in-place animations matching `MIRROR` in Coop-rpg-threejs."""
from __future__ import annotations
import numpy as np
from combat_ik import RigPose, TAU, euler_mat, eval_keys, smooth, stride_foot

FPS = 30
WALK_SPEED = 1.55
RUN_SPEED = 3.10

REST = {
    'root':   (None,    (0.0, 0.0, 0.0)),
    'hips':   ('root',  (0.0, 1.04, 0.0)),
    'spine':  ('hips',  (0.0, 1.24, 0.0)),
    'chest':  ('spine', (0.0, 1.48, 0.0)),
    'neck':   ('chest', (0.0, 1.72, 0.0)),
    'head':   ('neck',  (0.0, 1.84, 0.0)),
    'arm.L':  ('chest', (0.31, 1.65, 0.0)),
    'fore.L': ('arm.L', (0.38, 1.32, 0.03)),
    'hand.L': ('fore.L',(0.42, 0.99, 0.10)),
    'shield': ('fore.L',(0.46, 1.10, 0.20)),
    'arm.R':  ('chest', (-0.31, 1.65, 0.0)),
    'fore.R': ('arm.R', (-0.38, 1.32, 0.02)),
    'hand.R': ('fore.R',(-0.42, 0.98, 0.08)),
    'thigh.L':('hips',  (0.16, 1.00, 0.0)),
    'shin.L': ('thigh.L',(0.17, 0.54, 0.03)),
    'foot.L': ('root',  (0.17, 0.08, 0.02)),
    'thigh.R':('hips',  (-0.16, 1.00, 0.0)),
    'shin.R': ('thigh.R',(-0.17, 0.54, 0.03)),
    'foot.R': ('root',  (-0.17, 0.08, 0.02)),
}

DURATION = dict(
    idle=2.20,
    walk=1.00,
    bash=1.80,
    cut=1.80,
    reflect=2.00,
    parried=3.50,
    hurt=0.35,
    stagger=2.80,
    death=1.60,
)
LOOP = {'idle', 'walk'}
LOAD = dict(bash=0.45, cut=0.64, reflect=0.25)
HIT = dict(bash=0.60, cut=0.80, reflect=1.85)

# Controls: [hy, pitch, yaw, roll, handR(x,y,z), sword_pitch, sword_roll, handL(x,y,z), shield_yaw]
BASE = [0.0, 2.0, -8.0, 0.0,  -0.44, 1.00, 0.14,  8.0, 0.0,   0.36, 1.12, 0.34,  -22.0]

KEYS = {
    # Shield bash (RED): pulls shield tight low-left -> rams shield straight forward at 0.60s -> overextends
    'bash': [
        (0.00, BASE),
        (0.38, [-0.14,  10.0,  36.0,  6.0,  -0.54, 1.06, -0.24, -20.0,  12.0,   0.46, 1.06,  0.04,   12.0]),
        (0.45, None),
        (0.60, [-0.08,  24.0, -28.0, -6.0,  -0.58, 1.04, -0.18, -32.0,  16.0,   0.10, 1.16,  0.72,  -64.0]),
        (1.15, [-0.10,  18.0, -22.0, -4.0,  -0.54, 1.02, -0.06, -18.0,   8.0,   0.16, 1.10,  0.62,  -52.0]),
        (1.80, BASE),
    ],
    # Overhead golden broadsword cleave (GOLD PARRY): raises sword high above head -> slashes down at 0.80s
    'cut': [
        (0.00, BASE),
        (0.52, [ 0.02, -16.0, -44.0, -8.0,  -0.36, 2.08, -0.06, -135.0, -24.0,   0.48, 1.10,  0.14,   18.0]),
        (0.64, None),
        (0.80, [-0.16,  28.0,  42.0,  8.0,   0.18, 0.88,  0.68,   68.0,  32.0,   0.52, 1.08, -0.04,   34.0]),
        (1.22, [-0.14,  22.0,  30.0,  6.0,   0.12, 0.90,  0.58,   55.0,  22.0,   0.48, 1.08,  0.06,   20.0]),
        (1.80, BASE),
    ],
    # Mirror reflect stance: plants mirror shield dead-center front blocking spells for 2.0s
    'reflect': [
        (0.00, BASE),
        (0.25, [-0.16,   8.0, -26.0,  0.0,  -0.56, 1.02, -0.22, -26.0,  10.0,   0.04, 1.10,  0.54,  -68.0]),
        (1.85, None),
        (2.00, BASE),
    ],
    # Guard broken / parried: shield flung wide open to the left, chest exposed for 3.5s
    'parried': [
        (0.00, BASE),
        (0.22, [-0.10, -24.0,  44.0, 12.0,  -0.62, 1.38, -0.24, -46.0, -24.0,   0.74, 1.30, -0.22,   78.0]),
        (0.75, [-0.18, -12.0,  38.0,  8.0,  -0.58, 1.08, -0.14, -18.0, -12.0,   0.70, 1.14, -0.20,   72.0]),
        (2.85, [-0.14,  -6.0,  28.0,  4.0,  -0.52, 1.02, -0.04,  -6.0,  -4.0,   0.64, 1.10, -0.10,   58.0]),
        (3.50, BASE),
    ],
    'hurt': [
        (0.00, BASE),
        (0.11, [-0.08, -16.0, 16.0, 6.0,  -0.52, 1.08, -0.06, -12.0, 0.0,   0.46, 1.16, 0.16, 12.0]),
        (0.35, BASE),
    ],
    'stagger': [
        (0.00, BASE),
        (0.35, [-0.36,  24.0, 18.0,  8.0,  -0.46, 0.78,  0.22,  20.0, 0.0,   0.56, 0.90, 0.10,  42.0]),
        (2.00, [-0.38,  28.0, 14.0,  6.0,  -0.44, 0.76,  0.24,  22.0, 0.0,   0.58, 0.88, 0.08,  46.0]),
        (2.80, BASE),
    ],
    'death': [
        (0.00, BASE),
        (0.42, [-0.32,  26.0, 14.0, 12.0,  -0.52, 0.68,  0.22,  35.0, 0.0,   0.56, 0.82, 0.16,  34.0]),
        (1.00, [-0.88,  84.0,  8.0, 16.0,  -0.56, 0.22,  0.66,  75.0, 0.0,   0.60, 0.26, 0.44,  58.0]),
        (1.60, None),
    ],
}


def carry_shield(rp, R):
    """Turn the shield about the fist that holds it, so the grip stays behind the mirror however the arm reaches."""
    grip = np.array(REST['shield'][1]) - np.array(REST['hand.L'][1])
    rp.put('shield', R, target=rp.pos['hand.L'] + R @ grip)


def pose(name: str, t: float):
    rp = RigPose(REST)
    rp.put('root')

    if name in ('idle', 'walk'):
        a = TAU * t / DURATION[name]
        b = np.sin(a)
        walking = name == 'walk'
        hy = (-0.04 + 0.028 * np.cos(2 * a)) if walking else (0.016 * b)
        pitch = (8.0 if walking else 2.0) + 1.5 * b
        yaw = (-10.0 + 7.0 * np.cos(a)) if walking else (-8.0 + 2.0 * b)
        rp.put('hips', euler_mat(pitch * 0.3, yaw * 0.35, 0.0), [0.0, 1.04 + hy, 0.0])
        rp.put_rel('spine', euler_mat(pitch * 0.35, yaw * 0.35, 0.0))
        rp.put_rel('chest', euler_mat(pitch * 0.35, yaw * 0.30, 0.0))
        rp.put_rel('neck', euler_mat(-pitch * 0.4, -yaw * 0.3, 0.0))
        rp.put_rel('head', euler_mat(-pitch * 0.3, -yaw * 0.4, 0.0))

        # Left arm holds tall mirror shield guarded in front-left; right arm carries sword low
        lh = np.array([0.32 if walking else 0.36, 1.14 + hy + 0.015 * b, (0.40 if walking else 0.34) + (0.05 * np.cos(a) if walking else 0.0)])
        rh = np.array([-0.44, 1.00 + hy - 0.015 * b, 0.14 - (0.14 * np.cos(a) if walking else 0.0)])
        rp.bend('arm.L', 'fore.L', 'hand.L', lh, [0.7, -0.2, -0.7])
        carry_shield(rp, euler_mat(4.0 if walking else 2.0, yaw + (-12.0 if walking else -8.0), 0.0))
        rp.bend('arm.R', 'fore.R', 'hand.R', rh, [-0.7, -0.2, -0.8], end_R=euler_mat(10.0 + (12.0 * np.cos(a) if walking else 0.0), 0.0, 0.0))

        for side, suf in ((1, '.L'), (-1, '.R')):
            q = (t / DURATION['walk'] + (0.5 if side > 0 else 0.0)) % 1.0 if walking else 0.0
            fg = stride_foot(q, np.array(REST['foot' + suf][1]), 0.38, 0.14, 0.5) if walking else np.array(REST['foot' + suf][1])
            rp.bend('thigh' + suf, 'shin' + suf, 'foot' + suf, fg, [side * 0.15, 0.0, 1.0])
        return rp.local

    v = eval_keys(
        KEYS[name], t,
        load_t=LOAD.get(name), hit_t=HIT.get(name),
        lead_n=4, lead_offsets=[0.05, 0.04, 0.04, 0.03],
    )
    hy, pitch, yaw, roll, rx, ry, rz, sp, sr, lx, ly, lz, sh_yaw = v
    rp.put('hips', euler_mat(pitch * 0.3, yaw * 0.3, roll * 0.35), [0.0, 1.04 + hy, 0.0])
    rp.put_rel('spine', euler_mat(pitch * 0.35, yaw * 0.35, roll * 0.35))
    rp.put_rel('chest', euler_mat(pitch * 0.35, yaw * 0.35, roll * 0.30))
    rp.put_rel('neck', euler_mat(-pitch * 0.25 if name != 'death' else 0.0, -yaw * 0.25, 0.0))
    rp.put_rel('head', euler_mat(-pitch * 0.25 if name != 'death' else 0.0, -yaw * 0.25, 0.0))

    rp.bend('arm.L', 'fore.L', 'hand.L', [lx, ly, lz], [0.7, -0.2, -0.7], max_stretch=0.06)
    sh_pitch = pitch * 0.6 if name == 'death' else (8.0 if name == 'bash' else 0.0)
    carry_shield(rp, euler_mat(sh_pitch, yaw * 0.5 + sh_yaw, 0.0))
    rp.bend('arm.R', 'fore.R', 'hand.R', [rx, ry, rz], [-0.7, -0.2, -0.8], end_R=euler_mat(sp, yaw * 0.3, sr), max_stretch=0.08)

    for side, suf in ((1, '.L'), (-1, '.R')):
        fg = np.array(REST['foot' + suf][1])
        if name == 'bash' and side > 0:
            fg[2] += 0.22 * smooth((t - 0.38) / 0.22) * (1.0 - smooth((t - 1.25) / 0.55))
        elif name == 'stagger' and side < 0:
            fg[2] -= 0.26 * smooth((t - 0.25) / 0.35) * (1.0 - smooth((t - 2.0) / 0.65))
        rp.bend('thigh' + suf, 'shin' + suf, 'foot' + suf, fg, [side * 0.16, 0.0, 1.0], min_mid_y=0.14)
    return rp.local

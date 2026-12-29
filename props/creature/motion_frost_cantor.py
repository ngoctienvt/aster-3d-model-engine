"""Frost Cantor (Ca Trưởng Sương, Boss 1) 30 FPS in-place animations matching `CANTOR` in Coop-rpg-threejs."""
from __future__ import annotations
import numpy as np
from combat_ik import RigPose, TAU, euler_mat, eval_keys, smooth, stride_foot

FPS = 30
WALK_SPEED = 2.40
RUN_SPEED = 3.20

REST = {
    'root':     (None,    (0.0, 0.0, 0.0)),
    'hips':     ('root',  (0.0, 1.54, 0.0)),
    'spine':    ('hips',  (0.0, 1.88, 0.0)),
    'chest':    ('spine', (0.0, 2.24, 0.0)),
    'neck':     ('chest', (0.0, 2.52, 0.0)),
    'head':     ('neck',  (0.0, 2.68, 0.0)),
    'organ':    ('chest', (0.0, 2.42, -0.34)),
    'robe_f':   ('hips',  (0.0, 1.48, 0.22)),
    'robe_b':   ('hips',  (0.0, 1.48, -0.22)),
    'arm.L':    ('chest', (0.38, 2.42, 0.0)),
    'fore.L':   ('arm.L', (0.58, 2.02, 0.05)),
    'hand.L':   ('fore.L',(0.76, 1.66, 0.14)),
    'ribbon.L': ('arm.L', (0.48, 2.24, -0.06)),
    'arm.R':    ('chest', (-0.38, 2.42, 0.0)),
    'fore.R':   ('arm.R', (-0.58, 2.02, 0.05)),
    'hand.R':   ('fore.R',(-0.78, 1.68, 0.14)),
    'ribbon.R': ('arm.R', (-0.48, 2.24, -0.06)),
    'thigh.L':  ('hips',  (0.19, 1.50, 0.0)),
    'shin.L':   ('thigh.L',(0.19, 0.78, 0.03)),
    'foot.L':   ('root',  (0.19, 0.10, 0.04)),
    'thigh.R':  ('hips',  (-0.19, 1.50, 0.0)),
    'shin.R':   ('thigh.R',(-0.19, 0.78, 0.03)),
    'foot.R':   ('root',  (-0.19, 0.10, 0.04)),
}

DURATION = dict(
    idle=2.60,
    walk=1.30,
    staff=1.80,
    baton=2.05,
    duet=4.20,
    fan=1.50,
    summon=1.40,
    parried=5.00,
    stagger=2.60,
    hurt=0.35,
    death=1.60,
)
LOOP = {'idle', 'walk'}
LOAD = dict(staff=0.82, baton=0.88, duet=2.80, fan=0.74)
HIT = dict(staff=1.00, baton=1.05, duet=3.20, fan=0.90)

# Controls: [hy, pitch, yaw, roll, handR(x,y,z), staff_pitch, staff_yaw, staff_roll, handL(x,y,z)]
BASE = [0.0, 0.0, 0.0, 0.0,  -0.78, 1.68, 0.14,  0.0, 0.0, 0.0,   0.76, 1.66, 0.14]

KEYS = {
    # Wide horizontal red staff sweep (breaks ice columns!): winds far right horizontal -> sweeps 210 deg across at 1.00s
    'staff': [
        (0.00, BASE),
        (0.68, [-0.10,   8.0, -58.0, -8.0,  -1.08, 1.98, -0.32,  10.0, -45.0,  86.0,   0.52, 2.02, 0.34]),
        (0.82, None),
        (1.00, [-0.14,  18.0,  64.0,  8.0,   0.56, 1.82,  0.92,  82.0,  55.0, -78.0,   0.88, 1.88, -0.26]),
        (1.36, [-0.10,  12.0,  42.0,  4.0,   0.32, 1.76,  0.74,  62.0,  36.0, -54.0,   0.82, 1.78, -0.10]),
        (1.80, BASE),
    ],
    # Overhead golden parryable baton slam: hoists staff straight vertically overhead -> crashes down at 1.05s
    'baton': [
        (0.00, BASE),
        (0.72, [ 0.28, -18.0, -14.0,  0.0,  -0.36, 3.04, -0.06, -55.0,   0.0,  12.0,   0.22, 2.86, 0.12]),
        (0.88, None),
        (1.05, [-0.26,  34.0,  16.0,  0.0,  -0.22, 1.24,  1.06,  92.0,  10.0,  -8.0,   0.64, 1.62, 0.34]),
        (1.50, [-0.22,  26.0,  12.0,  0.0,  -0.28, 1.30,  0.94,  84.0,   8.0,  -6.0,   0.68, 1.62, 0.26]),
        (2.05, BASE),
    ],
    # Duet choral song: floats high, conducts rhythmically with wide raised arms -> climax at 3.20s
    'duet': [
        (0.00, BASE),
        (0.65, [ 0.42, -12.0,   0.0,  0.0,  -0.96, 2.58,  0.34, -20.0,   0.0, -18.0,   0.94, 2.56, 0.34]),
        (2.80, [ 0.48, -16.0,   0.0,  0.0,  -0.92, 2.74,  0.38, -26.0,   0.0, -12.0,   0.90, 2.72, 0.38]),
        (3.20, [ 0.22,  16.0,   0.0,  0.0,  -0.84, 2.02,  0.66,  38.0,   0.0,   0.0,   0.84, 2.00, 0.66]),
        (3.70, [ 0.12,   6.0,   0.0,  0.0,  -0.80, 1.82,  0.34,  14.0,   0.0,   0.0,   0.80, 1.80, 0.34]),
        (4.20, BASE),
    ],
    # 5-ray notes fan: flings arms wide open -> snaps forward horizontally at 0.90s
    'fan': [
        (0.00, BASE),
        (0.58, [ 0.14, -10.0,   0.0,  0.0,  -1.12, 2.26, -0.20, -18.0, -28.0,  26.0,   1.12, 2.26, -0.20]),
        (0.74, None),
        (0.90, [ 0.08,  14.0,   0.0,  0.0,  -0.54, 2.12,  0.76,  42.0,  18.0, -10.0,   0.54, 2.12,  0.76]),
        (1.18, [ 0.06,   8.0,   0.0,  0.0,  -0.64, 1.92,  0.48,  20.0,   8.0,  -4.0,   0.64, 1.92,  0.48]),
        (1.50, BASE),
    ],
    # Summon choir at 70%/35% HP: thumps staff sharply on floor while raising left hand
    'summon': [
        (0.00, BASE),
        (0.45, [ 0.10,  -8.0, -10.0,  0.0,  -0.82, 2.22,  0.22,  -6.0,   0.0,   0.0,   0.86, 2.66, 0.24]),
        (0.68, [-0.14,  10.0,   6.0,  0.0,  -0.78, 1.56,  0.28,   8.0,   0.0,   0.0,   0.92, 2.86, 0.20]),
        (1.05, [-0.08,   4.0,   4.0,  0.0,  -0.78, 1.62,  0.20,   4.0,   0.0,   0.0,   0.86, 2.42, 0.18]),
        (1.40, BASE),
    ],
    # Parried baton: weapon flung backward, drops to one knee exposed for 5.0s!
    'parried': [
        (0.00, BASE),
        (0.28, [-0.12, -26.0, -34.0, -12.0, -1.04, 2.62, -0.42, -52.0, -24.0, -30.0,   0.88, 2.18, 0.28]),
        (0.95, [-0.52,  24.0,  12.0,   8.0, -0.88, 1.18,  0.42,  42.0,  10.0,  16.0,   0.74, 1.24, 0.36]),
        (4.15, [-0.52,  26.0,   8.0,   6.0, -0.86, 1.18,  0.40,  40.0,   8.0,  14.0,   0.74, 1.24, 0.34]),
        (5.00, BASE),
    ],
    # Duet interrupted stagger (2.6s)
    'stagger': [
        (0.00, BASE),
        (0.32, [-0.36,  28.0, -18.0,  10.0, -0.68, 1.32,  0.34,  34.0,   0.0,  14.0,   0.52, 1.88, 0.44]),
        (1.90, [-0.38,  30.0,  16.0,  -8.0, -0.72, 1.30,  0.32,  32.0,   0.0,  12.0,   0.56, 1.84, 0.42]),
        (2.60, BASE),
    ],
    'hurt': [
        (0.00, BASE),
        (0.11, [-0.08, -14.0,  14.0,   6.0, -0.86, 1.82, -0.04, -14.0,   0.0,   0.0,   0.84, 1.80, 0.04]),
        (0.35, BASE),
    ],
    'death': [
        (0.00, BASE),
        (0.45, [-0.46,  28.0,  12.0,  10.0, -0.92, 1.24,  0.34,  40.0,   0.0,  18.0,   0.86, 1.24, 0.34]),
        (1.05, [-1.22,  82.0,   6.0,  16.0, -0.96, 0.32,  0.94,  82.0,   0.0,  26.0,   0.92, 0.34, 0.86]),
        (1.60, None),
    ],
}


def pose(name: str, t: float):
    rp = RigPose(REST)
    rp.put('root')

    if name in ('idle', 'walk'):
        a = TAU * t / DURATION[name]
        b = np.sin(a)
        walking = name == 'walk'
        hy = (0.08 + 0.03 * np.cos(2 * a)) if walking else (0.04 + 0.025 * b)
        pitch = (8.0 if walking else 1.5) + 1.5 * b
        yaw = (6.0 * np.cos(a)) if walking else (2.5 * np.sin(a * 0.5))
        rp.put('hips', euler_mat(pitch * 0.3, yaw * 0.3, 0.0), [0.0, 1.54 + hy, 0.0])
        rp.put_rel('spine', euler_mat(pitch * 0.35, yaw * 0.35, 0.0))
        rp.put_rel('chest', euler_mat(pitch * 0.35, yaw * 0.35, 0.0))
        rp.put_rel('neck', euler_mat(-pitch * 0.4, -yaw * 0.3, 0.0))
        rp.put_rel('head', euler_mat(-pitch * 0.3 + 2.0 * np.sin(a - 0.5), 3.0 * np.sin(a * 0.5), 0.0))
        rp.put_rel('organ', euler_mat(-2.0 * b, 0.0, 0.0))
        rp.put_rel('robe_f', euler_mat((8.0 if walking else 1.5) + 2.5 * np.sin(a - 0.6), 0.0, 0.0))
        rp.put_rel('robe_b', euler_mat((14.0 if walking else -1.5) + 3.0 * np.sin(a - 0.6), 0.0, 0.0))
        rh = np.array([-0.78, 1.68 + hy + 0.03 * b, 0.14 + (0.08 * np.cos(a) if walking else 0.0)])
        lh = np.array([0.76 + 0.04 * b, 1.72 + hy - 0.03 * b, 0.18 - (0.10 * np.cos(a) if walking else 0.0)])
        rp.bend('arm.R', 'fore.R', 'hand.R', rh, [-0.7, -0.2, -0.8], end_R=euler_mat(6.0 if walking else 0.0, 0.0, 0.0))
        rp.bend('arm.L', 'fore.L', 'hand.L', lh, [0.7, -0.2, -0.8])
        rp.put('ribbon.L', euler_mat((14.0 if walking else 3.0) + 4.0 * np.sin(a - 0.8), yaw * 0.5, 4.0 + 3.0 * b))
        rp.put('ribbon.R', euler_mat((14.0 if walking else 3.0) + 4.0 * np.sin(a - 0.8), yaw * 0.5, -4.0 - 3.0 * b))
        for side, suf in ((1, '.L'), (-1, '.R')):
            q = (t / DURATION['walk'] + (0.5 if side > 0 else 0.0)) % 1.0 if walking else 0.0
            fg = stride_foot(q, np.array(REST['foot' + suf][1]), 0.44, 0.14, 0.5) if walking else np.array(REST['foot' + suf][1])
            rp.bend('thigh' + suf, 'shin' + suf, 'foot' + suf, fg, [side * 0.15, 0.0, 1.0])
        return rp.local

    v = eval_keys(
        KEYS[name], t,
        load_t=LOAD.get(name), hit_t=HIT.get(name),
        lead_n=4, lead_offsets=[0.06, 0.05, 0.05, 0.04],
    )
    hy, pitch, yaw, roll, rx, ry, rz, sp, sy, sr, lx, ly, lz = v
    # Choral conducting wave during duet windup
    if name == 'duet' and 0.5 < t < 2.9:
        beat = np.sin((t - 0.5) * 6.0)
        ry += 0.18 * beat
        ly -= 0.18 * beat
        yaw += 8.0 * beat

    rp.put('hips', euler_mat(pitch * 0.3, yaw * 0.3, roll * 0.35), [0.0, 1.54 + hy, 0.0])
    rp.put_rel('spine', euler_mat(pitch * 0.35, yaw * 0.35, roll * 0.35))
    rp.put_rel('chest', euler_mat(pitch * 0.35, yaw * 0.35, roll * 0.30))
    rp.put_rel('neck', euler_mat(-pitch * 0.25 if name != 'death' else 0.0, -yaw * 0.2, 0.0))
    rp.put_rel('head', euler_mat(-pitch * 0.25 if name != 'death' else 0.0, -yaw * 0.2, 0.0))
    rp.put_rel('organ', euler_mat(-pitch * 0.15, 0.0, 0.0))
    rp.put_rel('robe_f', euler_mat(-pitch * 0.22, 0.0, 0.0))
    rp.put_rel('robe_b', euler_mat(pitch * 0.28, 0.0, 0.0))

    rp.bend('arm.R', 'fore.R', 'hand.R', [rx, ry, rz], [-0.7, -0.2, -0.8], end_R=euler_mat(sp, yaw * 0.4 + sy, sr), max_stretch=0.14)
    rp.bend('arm.L', 'fore.L', 'hand.L', [lx, ly, lz], [0.7, -0.2, -0.8], max_stretch=0.14)
    rp.put('ribbon.L', euler_mat(12.0 if name in ('duet', 'fan') else (pitch * 0.4), yaw * 0.4, 8.0))
    rp.put('ribbon.R', euler_mat(12.0 if name in ('duet', 'fan') else (pitch * 0.4), yaw * 0.4, -8.0))

    for side, suf in ((1, '.L'), (-1, '.R')):
        fg = np.array(REST['foot' + suf][1])
        if hy > 0.15:
            fg[1] += hy * 0.75
        if name == 'parried' and side < 0:
            fg[2] -= 0.38 * smooth((t - 0.4) / 0.5) * (1.0 - smooth((t - 4.1) / 0.8))
        rp.bend('thigh' + suf, 'shin' + suf, 'foot' + suf, fg, [side * 0.16, 0.0, 1.0], min_mid_y=0.22, max_stretch=0.06)
    return rp.local

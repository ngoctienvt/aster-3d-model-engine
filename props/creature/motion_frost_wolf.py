"""Frost Wolf (Sói Sương) 30 FPS in-place combat animations matching `WOLF` in Coop-rpg-threejs."""
from __future__ import annotations
import numpy as np
from combat_ik import RigPose, TAU, bump, euler_mat, eval_keys, smooth, stride_foot

FPS = 30
WALK_SPEED = 1.65
RUN_SPEED = 5.40

REST = {
    'root':  (None,    (0.0, 0.0, 0.0)),
    'hips':  ('root',  (0.0, 0.78, -0.38)),
    'spine': ('hips',  (0.0, 0.84, 0.02)),
    'chest': ('spine', (0.0, 0.88, 0.36)),
    'neck':  ('chest', (0.0, 1.00, 0.56)),
    'head':  ('neck',  (0.0, 1.12, 0.74)),
    'jaw':   ('head',  (0.0, 1.04, 0.78)),
    'ear.L': ('head',  (0.10, 1.24, 0.70)),
    'ear.R': ('head',  (-0.10, 1.24, 0.70)),
    'tail1': ('hips',  (0.0, 0.76, -0.56)),
    'tail2': ('tail1', (0.0, 0.62, -0.80)),
    'tail3': ('tail2', (0.0, 0.46, -1.04)),
    'arm.L': ('chest', (0.17, 0.78, 0.38)),
    'fore.L':('arm.L', (0.17, 0.42, 0.32)),
    'hand.L':('root',  (0.17, 0.07, 0.38)),
    'arm.R': ('chest', (-0.17, 0.78, 0.38)),
    'fore.R':('arm.R', (-0.17, 0.42, 0.32)),
    'hand.R':('root',  (-0.17, 0.07, 0.38)),
    'thigh.L':('hips', (0.17, 0.74, -0.44)),
    'shin.L': ('thigh.L',(0.17, 0.40, -0.56)),
    'foot.L': ('root', (0.17, 0.07, -0.46)),
    'thigh.R':('hips', (-0.17, 0.74, -0.44)),
    'shin.R': ('thigh.R',(-0.17, 0.40, -0.56)),
    'foot.R': ('root', (-0.17, 0.07, -0.46)),
}

DURATION = dict(
    idle=2.0,
    walk=0.90,
    run=0.48,
    pounce=1.20,
    pincer=1.60,
    feint=0.35,
    hurt=0.35,
    stagger=1.50,
    death=1.60,
)
LOOP = {'idle', 'walk', 'run'}
LOAD = dict(pounce=0.36, pincer=0.54)
HIT = dict(pounce=0.50, pincer=0.70)

# Control vector: [hips_y, hips_z, pitch, yaw, roll, chest_pitch, head_pitch, jaw_deg, front_lift, front_z, hind_lift]
BASE = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 4.0, 0.0, 0.0, 0.0]

KEYS = {
    # Low crouched spring -> explosive horizontal lunge bite -> recoil landing -> recover
    'pounce': [
        (0.00, BASE),
        (0.28, [-0.26, -0.14,  18.0,  0.0,  0.0, -14.0, -20.0, 14.0, 0.00,  0.08, 0.00]),
        (0.36, None),
        (0.50, [ 0.12,  0.24, -10.0,  0.0,  0.0,  14.0,  12.0, 24.0, 0.18,  0.30, 0.12]),
        (0.76, [-0.08,  0.08,   6.0,  0.0,  0.0,   4.0,   4.0,  8.0, 0.00,  0.10, 0.00]),
        (1.20, BASE),
    ],
    # High coiled snarl with wide jaws (distinct high silhouette vs low belly-down pounce!) -> lunging snap -> recover
    'pincer': [
        (0.00, BASE),
        (0.42, [ 0.08, -0.16, -12.0, -16.0,  6.0, -12.0, -16.0, 26.0, 0.16, -0.04, 0.00]),
        (0.54, None),
        (0.70, [ 0.02,  0.26,  14.0,  18.0, -6.0,  14.0,  12.0,  6.0, 0.12,  0.34, 0.10]),
        (1.02, [-0.08,  0.10,   8.0,   4.0,  0.0,   4.0,   6.0, 10.0, 0.00,  0.08, 0.00]),
        (1.60, BASE),
    ],
    # Quick feint hop backward
    'feint': [
        (0.00, BASE),
        (0.14, [ 0.08, -0.18, -14.0,  0.0, 0.0, -10.0,  12.0, 18.0, 0.14, -0.16, 0.08]),
        (0.35, BASE),
    ],
    # Sharp flinch
    'hurt': [
        (0.00, BASE),
        (0.10, [-0.08, -0.12, -16.0, 14.0, 10.0, -10.0, -14.0, 28.0, 0.06, -0.08, 0.00]),
        (0.35, BASE),
    ],
    # Dazed crash-down (when two pincer wolves collide)
    'stagger': [
        (0.00, BASE),
        (0.24, [-0.30, -0.10,  14.0, -18.0,  16.0,  12.0,  34.0, 24.0, 0.00,  0.08, 0.00]),
        (0.75, [-0.32, -0.06,  10.0,  18.0, -14.0,  10.0,  30.0, 16.0, 0.00,  0.06, 0.00]),
        (1.10, [-0.22, -0.04,   6.0,  -8.0,   6.0,   6.0,  18.0, 10.0, 0.00,  0.02, 0.00]),
        (1.50, BASE),
    ],
    # Sideways collapse and stay still on the ground
    'death': [
        (0.00, BASE),
        (0.35, [-0.22, -0.08,  10.0, 12.0, 35.0,  8.0, 16.0, 32.0, 0.04, 0.06, 0.04]),
        (0.85, [-0.52, -0.10,   4.0,  8.0, 82.0,  4.0, 18.0, 22.0, 0.00, 0.10, 0.00]),
        (1.60, None),
    ],
}


def pose(name: str, t: float):
    rp = RigPose(REST)
    rp.put('root')

    if name == 'idle':
        a = TAU * t / DURATION['idle']
        b = np.sin(a)
        hips_pos = np.array([0.0, 0.78 + 0.014 * b, -0.38])
        rp.put('hips', euler_mat(1.5 * b, 2.0 * np.sin(a * 0.5), 0.0), hips_pos)
        rp.put_rel('spine', euler_mat(-1.5 * b, 0.0, 0.0))
        rp.put_rel('chest', euler_mat(2.2 * b, -2.0 * np.sin(a * 0.5), 0.0))
        rp.put_rel('neck', euler_mat(-3.0 * b, 3.0 * np.sin(a + 0.6), 0.0))
        rp.put_rel('head', euler_mat(2.5 * np.sin(a - 0.5), 4.0 * np.sin(a + 0.4), 0.0))
        rp.put_rel('jaw', euler_mat(4.0 + 3.0 * b, 0.0, 0.0))
        flick = bump(t / DURATION['idle'], 0.32, 0.36, 0.40, 0.46)
        rp.put_rel('ear.L', euler_mat(-6.0 * flick, 0.0, 4.0 * flick))
        rp.put_rel('ear.R', euler_mat(-14.0 * flick, 0.0, -8.0 * flick))
        for k, tb in enumerate(('tail1', 'tail2', 'tail3'), 1):
            rp.put_rel(tb, euler_mat(3.0 * np.sin(a - 0.4 * k), 10.0 * k * 0.55 * np.sin(a - 0.35 * k), 0.0))
        for side, suf in ((1, '.L'), (-1, '.R')):
            rp.bend('arm' + suf, 'fore' + suf, 'hand' + suf, REST['hand' + suf][1], [side * 0.1, 0.0, -1.0])
            rp.bend('thigh' + suf, 'shin' + suf, 'foot' + suf, REST['foot' + suf][1], [side * 0.1, 0.0, -1.0])
        return rp.local

    if name in ('walk', 'run'):
        q = (t / DURATION[name]) % 1.0
        a = TAU * q
        fast = name == 'run'
        # 4-beat trot vs bounding gallop phase offsets
        phases = (
            {'hind.L': 0.0, 'hind.R': 0.12, 'front.L': 0.50, 'front.R': 0.62}
            if fast else
            {'hind.L': 0.0, 'front.L': 0.25, 'hind.R': 0.50, 'front.R': 0.75}
        )
        stride_z = 0.34 if fast else 0.22
        lift_y = 0.18 if fast else 0.10
        stance = 0.38 if fast else 0.56
        bob = (0.055 * np.sin(a - 1.2)) if fast else (0.020 * np.sin(2.0 * a))
        pitch = (12.0 * np.sin(a + 0.5)) if fast else (2.5 * np.sin(2.0 * a))
        rp.put('hips', euler_mat(pitch, 3.0 * np.sin(a), 0.0), [0.0, 0.78 - (0.05 if fast else 0.02) + bob, -0.38])
        rp.put_rel('spine', euler_mat(-14.0 * np.sin(a + 0.3) if fast else -2.0 * np.sin(2.0 * a), -4.0 * np.sin(a), 0.0))
        rp.put_rel('chest', euler_mat(-10.0 * np.sin(a + 0.1) if fast else 2.0 * np.sin(2.0 * a), -4.0 * np.sin(a), 0.0))
        rp.put_rel('neck', euler_mat((10.0 if fast else 3.0) + 4.0 * np.sin(a), 0.0, 0.0))
        rp.put_rel('head', euler_mat((-8.0 if fast else -2.0) - 3.0 * np.sin(a), 0.0, 0.0))
        rp.put_rel('jaw', euler_mat(14.0 + 6.0 * np.sin(a) if fast else 5.0, 0.0, 0.0))
        ear_back = -22.0 if fast else -4.0
        rp.put_rel('ear.L', euler_mat(ear_back, 0.0, 0.0))
        rp.put_rel('ear.R', euler_mat(ear_back, 0.0, 0.0))
        for k, tb in enumerate(('tail1', 'tail2', 'tail3'), 1):
            rp.put_rel(tb, euler_mat((-14.0 if fast else 4.0) + 8.0 * np.sin(a - 0.5 * k),
                                     (6.0 if fast else 10.0) * np.sin(a - 0.4 * k), 0.0))
        for side, suf in ((1, '.L'), (-1, '.R')):
            f_goal = stride_foot(q - phases['front' + suf], np.array(REST['hand' + suf][1]), stride_z, lift_y, stance)
            h_goal = stride_foot(q - phases['hind' + suf], np.array(REST['foot' + suf][1]), stride_z, lift_y, stance)
            rp.bend('arm' + suf, 'fore' + suf, 'hand' + suf, f_goal, [side * 0.1, 0.0, -1.0], max_stretch=0.04)
            rp.bend('thigh' + suf, 'shin' + suf, 'foot' + suf, h_goal, [side * 0.1, 0.0, -1.0], max_stretch=0.04)
        return rp.local

    # Combat & reaction clips
    v = eval_keys(
        KEYS[name], t,
        load_t=LOAD.get(name), hit_t=HIT.get(name),
        lead_n=6, lead_offsets=[0.05, 0.05, 0.04, 0.04, 0.03, 0.02],
    )
    hy, hz, pitch, yaw, roll, cp, hp, jaw_d, flift, fz, hlift = v
    hips_pos = np.array([0.0, 0.78 + hy, -0.38 + hz])
    rp.put('hips', euler_mat(pitch, yaw, roll), hips_pos)
    rp.put_rel('spine', euler_mat(cp * 0.5, yaw * 0.25, 0.0))
    rp.put_rel('chest', euler_mat(cp * 0.5, yaw * 0.25, 0.0))
    rp.put_rel('neck', euler_mat(hp * 0.45, 0.0, 0.0))
    rp.put_rel('head', euler_mat(hp * 0.55, 0.0, 0.0))
    rp.put_rel('jaw', euler_mat(jaw_d, 0.0, 0.0))
    ear_p = -24.0 if name in ('pounce', 'pincer') else -10.0
    rp.put_rel('ear.L', euler_mat(ear_p, 0.0, 0.0))
    rp.put_rel('ear.R', euler_mat(ear_p, 0.0, 0.0))
    for k, tb in enumerate(('tail1', 'tail2', 'tail3'), 1):
        rp.put_rel(tb, euler_mat(-pitch * 0.35 + 4.0 * k, -yaw * 0.25, 0.0))

    roll_rad = np.radians(roll)
    for side, suf in ((1, '.L'), (-1, '.R')):
        if name == 'death':
            # Collapse paws cleanly onto ground on right side
            k = smooth((t - 0.15) / 0.70)
            fg = np.array([side * 0.17 + 0.38 * k, max(0.07, 0.07 + 0.05 * (1 - k)), 0.38 + 0.14 * k])
            hg = np.array([side * 0.17 + 0.34 * k, max(0.07, 0.07 + 0.04 * (1 - k)), -0.46 - 0.10 * k])
            rp.bend('arm' + suf, 'fore' + suf, 'hand' + suf, fg, [side * 0.2, 0.3, -1.0], max_stretch=0.06)
            rp.bend('thigh' + suf, 'shin' + suf, 'foot' + suf, hg, [side * 0.2, 0.3, -1.0], max_stretch=0.06)
        else:
            fg = np.array(REST['hand' + suf][1]) + np.array([side * 0.04 * (flift > 0.05), flift, fz])
            hg = np.array(REST['foot' + suf][1]) + np.array([0.0, hlift, -0.05 * (hlift > 0.05)])
            rp.bend('arm' + suf, 'fore' + suf, 'hand' + suf, fg, [side * 0.15, 0.0, -1.0], max_stretch=0.06)
            rp.bend('thigh' + suf, 'shin' + suf, 'foot' + suf, hg, [side * 0.15, 0.0, -1.0], max_stretch=0.06)
    return rp.local

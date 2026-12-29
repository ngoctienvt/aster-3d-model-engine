"""Frost Singer (Kẻ Hát Sương) 30 FPS in-place animations matching `SINGER` in Coop-rpg-threejs."""
from __future__ import annotations
import numpy as np
from combat_ik import RigPose, TAU, euler_mat, eval_keys, smooth

FPS = 30
WALK_SPEED = 2.60
RUN_SPEED = 2.60

REST = {
    'root':   (None,    (0.0, 0.0, 0.0)),
    'hips':   ('root',  (0.0, 0.96, 0.0)),
    'spine':  ('hips',  (0.0, 1.14, 0.0)),
    'chest':  ('spine', (0.0, 1.34, 0.0)),
    'neck':   ('chest', (0.0, 1.50, 0.0)),
    'head':   ('neck',  (0.0, 1.62, 0.0)),
    'halo':   ('head',  (0.0, 1.72, -0.10)),
    'robe_f': ('hips',  (0.0, 0.90, 0.14)),
    'robe_b': ('hips',  (0.0, 0.90, -0.14)),
    'arm.L':  ('chest', (0.20, 1.46, 0.0)),
    'fore.L': ('arm.L', (0.34, 1.22, 0.04)),
    'hand.L': ('fore.L',(0.44, 1.02, 0.14)),
    'arm.R':  ('chest', (-0.20, 1.46, 0.0)),
    'fore.R': ('arm.R', (-0.34, 1.22, 0.04)),
    'hand.R': ('fore.R',(-0.46, 1.04, 0.12)),
    'thigh.L':('hips',  (0.10, 0.92, 0.0)),
    'shin.L': ('thigh.L',(0.10, 0.48, 0.0)),
    'foot.L': ('root',  (0.10, 0.06, 0.0)),
    'thigh.R':('hips',  (-0.10, 0.92, 0.0)),
    'shin.R': ('thigh.R',(-0.10, 0.48, 0.0)),
    'foot.R': ('root',  (-0.10, 0.06, 0.0)),
}

DURATION = dict(
    idle=2.40,
    walk=1.20,
    hymn=3.80,
    notes=1.50,
    hop=0.50,
    hurt=0.35,
    stagger=2.40,
    death=1.60,
)
LOOP = {'idle', 'walk'}
LOAD = dict(hymn=2.25, notes=0.64)
HIT = dict(hymn=2.60, notes=0.80)

# Controls: [hover_y, pitch, yaw, roll, head_pitch, handR(x,y,z), handL(x,y,z), staff_pitch, halo_roll]
BASE = [0.06, 0.0, 0.0, 0.0, 0.0,  -0.46, 1.04, 0.12,  0.44, 1.02, 0.14,  0.0, 0.0]

KEYS = {
    # Long choral hymn: floats upward, arms spread skyward, head thrown back -> burst at 2.60s
    'hymn': [
        (0.00, BASE),
        (0.70, [0.22, -12.0,  0.0, 0.0, -20.0,  -0.62, 1.56, 0.20,  0.58, 1.54, 0.22, -16.0,  16.0]),
        (2.25, [0.36, -16.0,  0.0, 0.0, -28.0,  -0.64, 1.72, 0.22,  0.60, 1.70, 0.24, -22.0, -20.0]),
        (2.60, [0.26,  14.0,  0.0, 0.0,   8.0,  -0.68, 1.44, 0.40,  0.64, 1.42, 0.40,  22.0,   0.0]),
        (3.10, [0.14,   6.0,  0.0, 0.0,   4.0,  -0.54, 1.24, 0.24,  0.52, 1.22, 0.26,   8.0,   0.0]),
        (3.80, BASE),
    ],
    # Three-ray ice notes fan: draws wide sideways -> sharp horizontal sweep at 0.80s
    'notes': [
        (0.00, BASE),
        (0.50, [0.12, -8.0, -38.0,  6.0,  -6.0,  -0.64, 1.38, -0.18,  0.22, 1.26, 0.34, -36.0,  12.0]),
        (0.64, None),
        (0.80, [0.10, 16.0,  34.0, -6.0,   8.0,  -0.10, 1.28,  0.62,  0.62, 1.26, 0.38,  48.0, -14.0]),
        (1.12, [0.08, 10.0,  18.0, -3.0,   4.0,  -0.24, 1.18,  0.46,  0.54, 1.14, 0.28,  26.0,  -6.0]),
        (1.50, BASE),
    ],
    # Backward recoil dash hop
    'hop': [
        (0.00, BASE),
        (0.18, [0.22, -16.0, 0.0, 0.0, 10.0,  -0.54, 1.24, 0.28,  0.52, 1.24, 0.28, -22.0, 10.0]),
        (0.50, BASE),
    ],
    'hurt': [
        (0.00, BASE),
        (0.11, [0.04, -22.0, 14.0, 8.0, -16.0, -0.56, 1.22, -0.06,  0.50, 1.20, 0.02, -26.0, -16.0]),
        (0.35, BASE),
    ],
    # Song interrupted: drops down clutching chest, halo skewed, then rises
    'stagger': [
        (0.00, BASE),
        (0.30, [-0.14, 28.0, -16.0, 12.0, 26.0, -0.32, 0.86, 0.26,  0.24, 1.06, 0.32,  34.0,  28.0]),
        (1.40, [-0.16, 26.0,  14.0,-10.0, 24.0, -0.36, 0.88, 0.24,  0.28, 1.04, 0.30,  28.0, -24.0]),
        (2.40, BASE),
    ],
    'death': [
        (0.00, BASE),
        (0.45, [-0.22, 26.0, 12.0, 16.0, 22.0,  -0.50, 0.72, 0.22,  0.46, 0.72, 0.24,  45.0,  22.0]),
        (1.05, [-0.72, 78.0,  8.0, 22.0, 18.0,  -0.62, 0.24, 0.52,  0.56, 0.22, 0.46,  75.0,  36.0]),
        (1.60, None),
    ],
}


def pose(name: str, t: float):
    rp = RigPose(REST)
    rp.put('root')

    if name in ('idle', 'walk'):
        a = TAU * t / DURATION[name]
        b = np.sin(a)
        drifting = name == 'walk'
        hover = (0.12 if drifting else 0.07) + 0.035 * b
        pitch = (14.0 if drifting else 0.0) + 2.5 * b
        yaw = 4.0 * np.sin(a * 0.5)
        rp.put('hips', euler_mat(pitch * 0.4, yaw * 0.4, 0.0), [0.0, 0.96 + hover, 0.0])
        rp.put_rel('spine', euler_mat(pitch * 0.3, 0.0, 0.0))
        rp.put_rel('chest', euler_mat(pitch * 0.3, yaw * 0.6, 0.0))
        rp.put_rel('neck', euler_mat(-pitch * 0.45, 0.0, 0.0))
        rp.put_rel('head', euler_mat(-pitch * 0.35 + 2.5 * np.sin(a - 0.5), 4.0 * np.sin(a), 0.0))
        rp.put_rel('halo', euler_mat(0.0, 0.0, 6.0 * np.sin(a * 0.5)))
        # Flowing robe skirt trails backward when drifting
        rp.put_rel('robe_f', euler_mat((10.0 if drifting else 2.0) + 3.0 * np.sin(a - 0.6), 0.0, 0.0))
        rp.put_rel('robe_b', euler_mat((18.0 if drifting else -2.0) + 4.0 * np.sin(a - 0.6), 0.0, 0.0))
        rh = np.array([-0.46, 1.04 + hover + 0.025 * b, 0.12 + (0.04 if drifting else 0.0)])
        lh = np.array([0.44 + 0.03 * b, 1.02 + hover - 0.02 * b, 0.14 - (0.06 if drifting else 0.0)])
        rp.bend('arm.R', 'fore.R', 'hand.R', rh, [-0.7, -0.2, -0.8], end_R=euler_mat(8.0 if drifting else 0.0, 0.0, 0.0))
        rp.bend('arm.L', 'fore.L', 'hand.L', lh, [0.7, -0.2, -0.8])
        for side, suf in ((1, '.L'), (-1, '.R')):
            fg = np.array([side * 0.10, max(0.06, 0.06 + hover * 0.8), -0.06 if drifting else 0.0])
            rp.bend('thigh' + suf, 'shin' + suf, 'foot' + suf, fg, [side * 0.1, 0.0, 1.0])
        return rp.local

    v = eval_keys(
        KEYS[name], t,
        load_t=LOAD.get(name), hit_t=HIT.get(name),
        lead_n=5, lead_offsets=[0.05, 0.04, 0.04, 0.03, 0.03],
    )
    hover, pitch, yaw, roll, hp, rx, ry, rz, lx, ly, lz, sp, hroll = v
    # Add high-frequency choral tremor during hymn windup
    tremble = np.sin(t * 28.0) * 3.0 * smooth((t - 0.6) / 1.4) if (name == 'hymn' and t < 2.6) else 0.0
    rp.put('hips', euler_mat(pitch * 0.35, yaw * 0.35, roll * 0.4), [0.0, 0.96 + hover, 0.0])
    rp.put_rel('spine', euler_mat(pitch * 0.35, yaw * 0.35, roll * 0.3))
    rp.put_rel('chest', euler_mat(pitch * 0.30 + tremble * 0.4, yaw * 0.30, roll * 0.3 + tremble * 0.4))
    rp.put_rel('neck', euler_mat(hp * 0.4, 0.0, 0.0))
    rp.put_rel('head', euler_mat(hp * 0.6, 0.0, 0.0))
    rp.put_rel('halo', euler_mat(0.0, 0.0, hroll + tremble * 2.5))
    rp.put_rel('robe_f', euler_mat(-pitch * 0.25, 0.0, 0.0))
    rp.put_rel('robe_b', euler_mat(pitch * 0.35, 0.0, 0.0))

    rp.bend('arm.R', 'fore.R', 'hand.R', [rx, ry, rz], [-0.7, -0.2, -0.8], end_R=euler_mat(sp, yaw * 0.5, 0.0), max_stretch=0.06)
    rp.bend('arm.L', 'fore.L', 'hand.L', [lx, ly, lz], [0.7, -0.2, -0.8], max_stretch=0.06)
    for side, suf in ((1, '.L'), (-1, '.R')):
        fy = max(0.06, 0.06 + max(0.0, hover) * 0.85)
        rp.bend('thigh' + suf, 'shin' + suf, 'foot' + suf, [side * 0.10, fy, 0.0], [side * 0.1, 0.0, 1.0], max_stretch=0.04)
    return rp.local

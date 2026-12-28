"""Bind-space contract. Centimetres, Y up, face toward +Z. All pieces share it."""
import numpy as np

BONES = {
    'Root': (None, (0, 0, 0)),
    'Hips': ('Root', (0, 91, 0)),
    'Spine': ('Hips', (0, 101, 0)),
    'Chest': ('Spine', (0, 119, 0)),
    'Neck': ('Chest', (0, 143, 0)),
    'Head': ('Neck', (0, 151, 0)),
    'Mane': ('Head', (0, 152, -8)),
    'Ends': ('Mane', (0, 124, -11)),
}
for sign, suffix in ((1, 'L'), (-1, 'R')):
    def bone(name, parent, x, y, z):
        BONES[name + suffix] = (parent, (sign*x, y, z))
    bone('Clavicle', 'Chest', 5, 139, 0)
    bone('Arm', 'Clavicle'+suffix, 17, 138.5, 0)
    bone('Elbow', 'Arm'+suffix, 22, 111, -1.7)
    bone('Wrist', 'Elbow'+suffix, 26, 87, 2.3)
    bone('Thigh', 'Hips', 8.8, 90, 0)
    bone('Knee', 'Thigh'+suffix, 11, 49, 1.5)
    bone('Foot', 'Knee'+suffix, 13.1, 9, 0)
    bone('Pendant', 'Head', 8.2, 157, 1.7)
    bone('Tail', 'Hips', 11, 95, -9)
    bone('Hem', 'Tail'+suffix, 17, 68, -16)

# Keep all original bone indices stable. Knots are shared with the geometry authoring code.
BRUSH = [(0,94,-9),(1,90,-19),(4,83,-27),(9,75,-33),(17,69,-37),
         (27,68,-39),(36,72,-39),(42,81,-38),(44,91,-36)]
STREAMER = [(-7,145,-6),(-15,142,-13),(-24,135,-18),(-30,124,-21),
            (-35,111,-21),(-42,100,-19),(-49,93,-18)]
for prefix,parent,knots in [('Brush','Hips',BRUSH),('Silk','Chest',STREAMER)]:
    for idx,point in enumerate(knots):
        name = prefix+str(idx)
        BONES[name] = (parent,point)
        parent = name

# Append Humanoid articulation bones (indices 44..79) without shifting any original 0..43 index.
# Twist bones sit as sibling leaves of Arm/Elbow so Arm->Elbow->Wrist IK and legacy clips stay exact.
FINGER_SPECS = (
    ('Index',  5.88, 6.72, 79.23),
    ('Middle', 4.24, 7.42, 79.02),
    ('Ring',   2.48, 6.84, 78.81),
    ('Little', 0.92, 5.42, 78.60),
)
for sign, suffix in ((1, 'L'), (-1, 'R')):
    BONES['Toe' + suffix] = ('Foot' + suffix, (sign*13.1, 2.2, 9.2))
    BONES['UpperArmTwist' + suffix] = ('Arm' + suffix, (sign*19.5, 124.75, -.85))
    BONES['ForearmTwist' + suffix] = ('Elbow' + suffix, (sign*24.0, 99.0, .3))
    BONES['Thumb1' + suffix] = ('Wrist' + suffix, (sign*25.75, 84.0, 4.45))
    BONES['Thumb2' + suffix] = ('Thumb1' + suffix, (sign*25.25, 81.6, 6.25))
    BONES['Thumb3' + suffix] = ('Thumb2' + suffix, (sign*24.62, 79.2, 7.12))
    for i, (fname, z, length, y0) in enumerate(FINGER_SPECS):
        p1 = (sign*26.92, y0 - .4, z)
        p2 = (sign*(26.55 - i*.16), y0 - length*.46, z + .18)
        p3 = (sign*(25.95 - i*.26), y0 - length*.76, z + .38)
        BONES[fname + '1' + suffix] = ('Wrist' + suffix, p1)
        BONES[fname + '2' + suffix] = (fname + '1' + suffix, p2)
        BONES[fname + '3' + suffix] = (fname + '2' + suffix, p3)

NAMES = list(BONES)
RIG = np.array([v[1] for v in BONES.values()], dtype=float) * .01
CORE = [(92,'Hips'), (109,'Spine'), (128,'Chest'), (141,'Chest'), (147,'Neck'), (152,'Head')]
HAIR = [(114,'Ends'), (134,'Mane'), (149,'Mane'), (155,'Head')]

# Canonical Godot 4 SkeletonProfileHumanoid -> Aster bone map (54 standard Humanoid bones).
HUMANOID_MAP = {
    'Root': 'Root', 'Hips': 'Hips', 'Spine': 'Spine', 'Chest': 'Chest',
    'Neck': 'Neck', 'Head': 'Head',
}
for side, prefix in (('L', 'Left'), ('R', 'Right')):
    HUMANOID_MAP.update({
        prefix + 'Shoulder': 'Clavicle' + side,
        prefix + 'UpperArm': 'Arm' + side,
        prefix + 'LowerArm': 'Elbow' + side,
        prefix + 'Hand': 'Wrist' + side,
        prefix + 'UpperLeg': 'Thigh' + side,
        prefix + 'LowerLeg': 'Knee' + side,
        prefix + 'Foot': 'Foot' + side,
        prefix + 'Toes': 'Toe' + side,
        prefix + 'ThumbMetacarpal': 'Thumb1' + side,
        prefix + 'ThumbProximal': 'Thumb2' + side,
        prefix + 'ThumbDistal': 'Thumb3' + side,
    })
    for fname in ('Index', 'Middle', 'Ring', 'Little'):
        HUMANOID_MAP[prefix + fname + 'Proximal'] = fname + '1' + side
        HUMANOID_MAP[prefix + fname + 'Intermediate'] = fname + '2' + side
        HUMANOID_MAP[prefix + fname + 'Distal'] = fname + '3' + side


def limb(s, leg=False):
    side = 'L' if s == 1 else 'R'
    if leg:
        return [(6,'Foot'+side),(12,'Knee'+side),(44,'Knee'+side),(54,'Thigh'+side),
                (86,'Thigh'+side),(98,'Hips')]
    return [(84,'Wrist'+side),(90,'Elbow'+side),(106,'Elbow'+side),(116,'Arm'+side),
            (136,'Arm'+side),(144,'Clavicle'+side)]


def arm_twist_weights(s):
    """Smooth arm skinning that shares forearm/upper-arm twist with leaf twist bones."""
    side = 'L' if s == 1 else 'R'
    return [
        (84.5, 'Wrist' + side),
        (90.5, 'ForearmTwist' + side),
        (100.5, 'ForearmTwist' + side),
        (107.5, 'Elbow' + side),
        (114.5, 'UpperArmTwist' + side),
        (126.5, 'UpperArmTwist' + side),
        (134.5, 'Arm' + side),
        (143.5, 'Clavicle' + side),
    ]


def foot_toe_weights(s):
    """Foot skinning with forefoot flexibility on ToeL/R while keeping heel rigidly on FootL/R."""
    side = 'L' if s == 1 else 'R'
    foot_id = NAMES.index('Foot' + side)
    toe_id = NAMES.index('Toe' + side)
    def bind(p):
        n = len(p)
        j = np.zeros((n, 4), np.uint8)
        w = np.zeros((n, 4), np.float32)
        k = np.clip((p[:, 2] - 7.8) / 3.4, 0., 1.)
        k = k * k * (3. - 2. * k) * np.clip((5.2 - p[:, 1]) / 3.2, 0., 1.)
        j[:, 0], j[:, 1] = foot_id, toe_id
        w[:, 0], w[:, 1] = 1. - k, k
        return j, w
    return bind


def finger_weights(s, digit):
    """Smooth 3-phalanx weights for articulated anime fingers."""
    side = 'L' if s == 1 else 'R'
    wrist_id = NAMES.index('Wrist' + side)
    if digit == 4:
        b1, b2, b3 = (NAMES.index('Thumb' + str(k) + side) for k in (1, 2, 3))
        p1 = np.array(BONES['Thumb1' + side][1], float)
        p2 = np.array(BONES['Thumb2' + side][1], float)
        p3 = np.array(BONES['Thumb3' + side][1], float)
        tip = np.array([s*24.54, 77.12, 7.62], float)
        knots = [p1, p2, p3, tip]
        ids = [wrist_id, b1, b2, b3]
    else:
        fname = FINGER_SPECS[digit][0]
        b1, b2, b3 = (NAMES.index(fname + str(k) + side) for k in (1, 2, 3))
        p1 = np.array(BONES[fname + '1' + side][1], float)
        p2 = np.array(BONES[fname + '2' + side][1], float)
        p3 = np.array(BONES[fname + '3' + side][1], float)
        y0, length = FINGER_SPECS[digit][3], FINGER_SPECS[digit][2]
        tip = np.array([s*(24.9 - digit*.34), y0 - length, FINGER_SPECS[digit][1] + .65], float)
        knots = [p1, p2, p3, tip]
        ids = [wrist_id, b1, b2, b3]

    def bind(p):
        # Project each vertex onto the finger centerline progression (0 at knuckle -> 3 at tip).
        seg0 = knots[1] - knots[0]
        seg1 = knots[2] - knots[1]
        seg2 = knots[3] - knots[2]
        d0 = ((p - knots[0]) @ seg0) / max(1e-6, float(seg0 @ seg0))
        d1 = ((p - knots[1]) @ seg1) / max(1e-6, float(seg1 @ seg1))
        d2 = ((p - knots[2]) @ seg2) / max(1e-6, float(seg2 @ seg2))
        n = len(p)
        j = np.zeros((n, 4), np.uint8)
        w = np.zeros((n, 4), np.float32)
        # Smooth transitions centered at each phalanx joint.
        u0 = np.clip((d0 + .22) / .44, 0., 1.)
        u1 = np.clip((d1 + .22) / .44, 0., 1.)
        u2 = np.clip((d2 + .22) / .44, 0., 1.)
        for arr in (u0, u1, u2):
            arr[:] = arr * arr * (3. - 2. * arr)
        w0 = 1. - u0
        w1 = u0 * (1. - u1)
        w2 = u0 * u1 * (1. - u2)
        w3 = u0 * u1 * u2
        j[:, 0], j[:, 1], j[:, 2], j[:, 3] = ids
        w[:, 0], w[:, 1], w[:, 2], w[:, 3] = w0, w1, w2, w3
        w /= np.maximum(1e-6, w.sum(1, keepdims=True))
        return j, w
    return bind


def weights(p, spec):
    """Smooth dual influences for every vertex. Accept custom masks for panel seams."""
    n = len(p)
    j = np.zeros((n,4),np.uint8)
    w = np.zeros((n,4),np.float32)
    if isinstance(spec, str):
        j[:,0] = NAMES.index(spec)
        w[:,0] = 1
    elif callable(spec):
        return spec(p)
    else:
        ys, names = zip(*spec)
        ids = np.array([NAMES.index(bone) for bone in names])
        y = p[:,1]
        i = np.clip(np.searchsorted(ys,y)-1,0,len(ys)-2)
        j[:,0], j[:,1] = ids[i], ids[i+1]
        ys = np.asarray(ys)
        k = np.clip((y-ys[i])/(ys[i+1]-ys[i]),0,1)
        w[:,1] = k*k*(3-2*k)
        w[:,0] = 1-w[:,1]
    return j,w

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

NAMES = list(BONES)
RIG = np.array([v[1] for v in BONES.values()], dtype=float) * .01
CORE = [(92,'Hips'), (109,'Spine'), (128,'Chest'), (141,'Chest'), (147,'Neck'), (152,'Head')]
HAIR = [(114,'Ends'), (134,'Mane'), (149,'Mane'), (155,'Head')]


def limb(s, leg=False):
    side = 'L' if s == 1 else 'R'
    if leg:
        return [(6,'Foot'+side),(12,'Knee'+side),(44,'Knee'+side),(54,'Thigh'+side),
                (86,'Thigh'+side),(98,'Hips')]
    return [(84,'Wrist'+side),(90,'Elbow'+side),(106,'Elbow'+side),(116,'Arm'+side),
            (136,'Arm'+side),(144,'Clavicle'+side)]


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

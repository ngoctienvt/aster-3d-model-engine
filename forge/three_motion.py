"""Bake the CC0 motion sources into one pack for the Three.js runtime.

The pack stores rotations as deltas from the T pose, relative to the parent joint. Any humanoid
can play them without sharing bone names, bone axes or proportions with the source.
"""
import argparse
import json
import struct
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

import retarget
from humanoid_names import identify
from rig import BONES

MAIN = ['Hips', 'Spine', 'Chest', 'Neck', 'Head'] + [
    part+side for side in 'LR' for part in
    ('Clavicle', 'Arm', 'Elbow', 'Wrist', 'Thigh', 'Knee', 'Foot', 'Toe')]
FINGERS = [f'{finger}{k}{side}' for side in 'LR' for finger in ('Thumb', 'Index', 'Middle', 'Ring', 'Little')
           for k in (1, 2, 3)]
JOINTS = MAIN+FINGERS
SOURCES = ('ual', 'ual2')
MAGIC = b'ASTM'
VERSION = 1


def parent(joint):
    if joint == 'Hips':
        return None
    if joint[:-2] in ('Thumb', 'Index', 'Middle', 'Ring', 'Little'):
        k = int(joint[-2])
        return f'{joint[:-2]}{k-1}{joint[-1]}' if k > 1 else 'Wrist'+joint[-1]
    return 'Foot'+joint[-1] if joint.startswith('Toe') else BONES[joint][0]


def rest_positions(path):
    """World positions of the T pose, in metres, facing +Z."""
    raw = path.read_bytes()
    size = struct.unpack_from('<I', raw, 12)[0]
    nodes = json.loads(raw[20:20+size])['nodes']
    ids, _ = identify(nodes)
    parents = {c: i for i, node in enumerate(nodes) for c in node.get('children', [])}

    def world(i):
        node = nodes[i]
        r = Rotation.from_quat(node.get('rotation', [0, 0, 0, 1]))
        t = np.asarray(node.get('translation', [0, 0, 0]), float)
        if i not in parents:
            return r, t
        pr, pt = world(parents[i])
        return pr*r, pt+pr.apply(t)
    points = {joint: world(ids[joint])[1] for joint in JOINTS}
    # The mannequin faces +Z when its left arm points to +X.
    sign = np.sign(points['ArmL'][0]-points['ArmR'][0])
    return {k: v*[sign, 1, sign] for k, v in points.items()}


def pace(rots, pos, rest, length):
    """Ground speed of a cycle: how fast the planted foot travels back under the hips."""
    speeds = []
    dt = length/(len(pos)-1)
    for side in 'LR':
        ankle = pos+rest['Hips']
        for a, b in (('Hips', 'Thigh'), ('Thigh', 'Knee'), ('Knee', 'Foot')):
            start = a if a == 'Hips' else a+side
            ankle = ankle+rots[start]@(rest[b+side]-rest[start])
        velocity = np.gradient(ankle, dt, axis=0)
        # (in a run the foot only touches for a moment, so take its firm backward sweep, not its lowest frames)
        speeds.append(np.percentile(-velocity[:, 2][velocity[:, 2] < 0], 70))
    return float(np.mean(speeds))


def bake(folder, out):
    rest = rest_positions(folder/(SOURCES[0]+'.glb'))
    parents = [JOINTS.index(parent(j)) if parent(j) else -1 for j in JOINTS]
    clips, blocks, offset = {}, [], 0
    for source in SOURCES:
        for name, length, rots, pos in retarget.glb(folder/(source+'.glb')):
            frames = len(pos)
            pos = pos*rest['Hips'][1]/.91
            local = np.empty((frames, len(JOINTS), 4))
            for i, joint in enumerate(JOINTS):
                r = rots.get(joint)
                up = rots.get(JOINTS[parents[i]]) if parents[i] >= 0 else None
                if r is None:
                    raise ValueError(f'{name} has no {joint}')
                q = Rotation.from_matrix(r if up is None else np.swapaxes(up, 1, 2)@r).as_quat()
                flips = np.cumprod(np.r_[1, np.where((q[1:]*q[:-1]).sum(1) < 0, -1, 1)])
                local[:, i] = q*flips[:, None]
            quats = np.round(local*32767).astype('<i2').tobytes()
            hips = pos.astype('<f4').tobytes()
            clips[name] = {'seconds': round(length, 4), 'frames': frames, 'loop': name.endswith('_Loop'), 'offset': offset}
            if name.endswith('_Fwd_Loop') or name == 'Walk_Loop' or name == 'Sprint_Loop':
                clips[name]['pace'] = round(pace(rots, pos, rest, length), 3)
            blocks += [hips, quats]
            offset += len(hips)+len(quats)
    header = {'version': VERSION, 'licence': 'CC0-1.0', 'source': 'Quaternius Universal Animation Library 1 and 2',
              'joints': JOINTS, 'parents': parents,
              'rest': [[round(float(c), 5) for c in rest[j]] for j in JOINTS], 'clips': clips}
    text = json.dumps(header, separators=(',', ':')).encode()
    text += b' '*(-len(text) % 4)
    out.write_bytes(MAGIC+struct.pack('<I', len(text))+text+b''.join(blocks))
    return header


if __name__ == '__main__':
    root = Path(__file__).resolve().parent.parent
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--source', type=Path, default=root/'.build')
    args.add_argument('--out', type=Path, default=root/'three/motion/library.bin')
    opts = args.parse_args()
    info = bake(opts.source, opts.out)
    print('THREE_MOTION_OK clips=%d joints=%d bytes=%d' % (len(info['clips']), len(JOINTS), opts.out.stat().st_size))
    print({k: v['pace'] for k, v in info['clips'].items() if 'pace' in v})
    print({j: p for j, p in zip(info['joints'][:13], info['rest'])})

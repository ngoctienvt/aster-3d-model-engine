"""Turn local MediaPipe landmarks into a preview on the Aster skeleton."""
import argparse
import gzip
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation
from rig import BONES
from retarget import MAP


def unit(x):
    n=np.linalg.norm(x,axis=-1,keepdims=True)
    if np.any(n<1.e-6):
        raise ValueError('Degenerate landmark frame')
    return x/n


def torso(x,y):
    z=unit(np.cross(x,y))
    return np.stack([unit(np.cross(y,z)),unit(y),z],axis=2)


def solve(data,fps):
    n=len(data)
    if data.shape!=(n,33,4) or not 3<=n<=3600 or not 1<=fps<=120:
        raise ValueError('Invalid landmarks')
    points={}
    for idx in [7,8,11,12,13,14,15,16,23,24,25,26,27,28]:
        valid=np.where((data[:,idx,3]>.35)&np.isfinite(data[:,idx]).all(1))[0]
        if len(valid)<.55*n or np.diff(np.r_[0,valid,n-1]).max()>fps*.45:
            raise ValueError(f'Joint {idx} hidden too long')
        p=np.column_stack([np.interp(np.arange(n),valid,v[valid]) for v in data[:,idx,:3].T])
        points[idx]=gaussian_filter1d(p,.045*fps,axis=0)
    p=points
    up=(p[11]+p[12]-p[23]-p[24])*.5
    pelvis=torso(p[23]-p[24],up)
    chest=torso(p[11]-p[12],up)
    world={'Hips':pelvis,'Spine':pelvis,'Chest':chest,'Neck':chest,'Head':torso(p[7]-p[8],up)}
    for side,j in [('L',0),('R',1)]:
        world['Clavicle'+side]=chest
        for bone,child,k in [('Arm','Elbow',11),('Elbow','Wrist',13),('Thigh','Knee',23),('Knee','Foot',25)]:
            bind=np.subtract(BONES[child+side][1],BONES[bone+side][1]).astype(float)
            direction=unit(p[k+j+2]-p[k+j])
            world[bone+side]=np.stack([Rotation.align_vectors(v,bind)[0].as_matrix() for v in direction])
        world['Wrist'+side]=world['Elbow'+side]
        world['Foot'+side]=pelvis
    tracks={'offset':[[0,.91,0]]*n}
    for bone in MAP:
        parent=BONES[bone][0]
        local=world[bone]
        if parent in world:
            local=world[parent].transpose(0,2,1)@local
        tracks[bone]=Rotation.from_matrix(local).as_quat().round(6).tolist()
    return {'length':(n-1)/fps,'tracks':tracks}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    if not args.out.name.endswith('.json.gz'):
        parser.error('Expected .json.gz destination')
    with np.load(args.input,allow_pickle=False) as f:
        clip=solve(f['landmarks'],float(f['fps']))
    args.out.write_bytes(gzip.compress(json.dumps({'VideoPose':clip},allow_nan=False).encode(),mtime=0))
    print('VIDEO_PREVIEW',clip['length'])

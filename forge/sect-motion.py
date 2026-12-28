"""Private preview of supplied martial arts motion. No mesh or texture export."""
import argparse
import gzip
import json
import re
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation, Slerp
from scipy.ndimage import gaussian_filter1d
from retarget import glb, serialize, BONES
from sect_rigs import RIGS, GEAR, KEYS

OUT = Path(__file__).resolve().parents[1]/'.build/sect'
F = np.array([[0.,0.,-1.],[0.,1.,0.],[1.,0.,0.]])


def unit(v):
    norm = np.linalg.norm(v,axis=-1,keepdims=True)
    if np.min(norm)<1e-7:
        raise ValueError('Degenerate bone')
    return v/norm


def frame(left,up):
    x = unit(left)
    z = unit(np.cross(x,up))
    return np.stack((x,np.cross(z,x),z),axis=-1)


def swing(a,b):
    a,b = unit(a),unit(b)
    q = np.column_stack((np.cross(a,b),1+(a*b).sum(-1)))
    return Rotation.from_quat(q).as_matrix()


def fit(rest,w,n,loop,gear):
    p = {k:np.broadcast_to(v[1],(n,3))@F.T for k,v in w.items()}
    bind = {k:F@v[1] for k,v in rest.items()}
    base = {k:np.broadcast_to(F@v[0]@rest[k][0].T@F.T,(n,3,3)) for k,v in w.items()}
    up = (p['ArmL']+p['ArmR']-p['ThighL']-p['ThighR'])/2
    chest = frame(p['ArmL']-p['ArmR'],up)
    hips = frame(p['ThighL']-p['ThighR'],up)
    half = Rotation.from_matrix(hips.transpose(0,2,1)@chest).as_rotvec()*.5
    world = dict(Hips=hips,Spine=hips@Rotation.from_rotvec(half).as_matrix(),Chest=chest,
                 Neck=base['Neck'],Head=base['Head'])
    for side in 'LR':
        world['Clavicle'+side] = chest
        for parent,child in [('Arm','Elbow'),('Elbow','Wrist'),('Thigh','Knee'),('Knee','Foot')]:
            a,b = parent+side,child+side
            offset = np.subtract(BONES[b][1],BONES[a][1]).astype(float)
            correction = Rotation.align_vectors(unit(bind[b]-bind[a]),unit(offset))[0].as_matrix()
            r = base[a]@correction
            world[a] = swing(r@offset,p[b]-p[a])@r
        wrist = 'Wrist'+side
        forearm = world['Elbow'+side]
        # Keep authored wrist articulation but limit twist for Aster's grip.
        delta = Rotation.from_matrix(base[wrist]@base['Elbow'+side].transpose(0,2,1)).as_rotvec()
        delta *= np.minimum(1.,.72/np.maximum(1e-6,np.linalg.norm(delta,axis=1,keepdims=True)))
        world[wrist] = Rotation.from_rotvec(delta).as_matrix()@forearm
        if side=='R' and gear in ('saber','dagger'):
            world[wrist] = world[wrist]@Rotation.align_vectors(unit(np.array([-.32,-.78,.54])),
                                                              unit(np.array([-.78,-.403,.56])))[0].as_matrix()
        world['Foot'+side] = base['Foot'+side]
    height = np.mean([bind['Hips'][1]-bind['Foot'+s][1] for s in 'LR'])
    if height<=0:
        raise ValueError('Unexpected hip height')
    ref = (p['FootL'][0]+p['FootR'][0])*.5
    ref[1] = bind['Hips'][1]
    pts = np.stack([(p[k]-ref)*(.82/height) for k in KEYS],axis=1)
    pos = pts[:,0].copy()
    pos[:,[0,2]] -= pos[0,[0,2]]
    # Keep stage travel in bounds without clipping the arcs of long dashes.
    radius = np.linalg.norm(pos[:,[0,2]],axis=1).max()
    pos[:,[0,2]] *= .52/max(.52,radius)
    for k,r in world.items():
        q = Rotation.from_matrix(r).as_quat()
        q[1:] *= np.cumprod(np.where((q[1:]*q[:-1]).sum(1)<0,-1,1))[:,None]
        world[k] = Rotation.from_quat(gaussian_filter1d(q,.68,axis=0,mode='nearest')).as_matrix()
    if loop:
        pos -= np.linspace(0,1,n)[:,None]*(pos[-1]-pos[0])
        t = np.clip((np.linspace(0,1,n)-.8)*5,0,1)
        for key,r in world.items():
            diff = Rotation.from_matrix(r[0]@r[-1].T).as_rotvec()
            world[key] = Rotation.from_rotvec((t*t*(3-2*t))[:,None]*diff).as_matrix()@r
    return world,gaussian_filter1d(pos,.52,axis=0,mode='nearest'),pts


def pace(world,pos,pts,length):
    # Allocate more time to very fast turns and extensions, retain anticipation.
    joints = {'Hips':pos}
    for bone,(parent,point) in BONES.items():
        if parent in joints and bone in world:
            joints[bone] = joints[parent]+world[parent]@((np.array(point)-BONES[parent][1])*.01)
    travel = np.linalg.norm(np.diff(np.stack(list(joints.values())),axis=1),axis=2).max(axis=0)
    dt = length/len(travel)
    ticks = np.r_[0.,np.cumsum(np.maximum(dt,travel/9.))]
    if ticks[-1] <= length+.001:
        return world,pos,pts,length
    grid = np.linspace(0,ticks[-1],round(ticks[-1]*30)+1)
    def interpolate(a):
        rows = np.stack([np.interp(grid,ticks,c) for c in a.reshape(len(ticks),-1).T],axis=1)
        return rows.reshape((len(grid),)+a.shape[1:])
    rotations = {k:Slerp(ticks,Rotation.from_matrix(r))(grid).as_matrix() for k,r in world.items()}
    return rotations,interpolate(pos),interpolate(pts),float(ticks[-1])


def main(root):
    OUT.mkdir(parents=True,exist_ok=True)
    data, catalog, poses = {},{},{}
    for (rig,ids),gear in zip(RIGS.items(),GEAR,strict=True):
        path = root/('hero_'+rig+'.glb')
        if path.stat().st_size>150_000_000:
            raise ValueError(path)
        for i,(name,length,rest,w,n) in enumerate(glb(path,dict(zip(KEYS,ids,strict=True)))):
            family = name.split()[0].title()
            loop = family in ('Walk','Stand')
            key = re.sub('[^a-zA-Z0-9_]','_',f'{rig}_{i:02}_{family}')+('_Loop' if loop else '')
            row = catalog[key] = dict(style=rig,name=name,seconds=round(length,4),weapon=gear)
            if 'gold' in name.lower() or length<.2 or family not in ('Walk','Stand','Attack','Spell','Death'):
                row['skip'] = 'mounted' if 'gold' in name.lower() else 'short' if length<.2 else 'other'
                continue
            world,pos,pts = fit(rest,w,n,loop,gear)
            if family in ('Attack','Spell'):
                world,pos,pts,length = pace(world,pos,pts,length)
                # Preserve takeoff even when the lowest moving joint changes mid-flip.
                low = pts[:,:,1].min(axis=1)
                height = gaussian_filter1d(np.maximum(0.,low-low[0]-.055),1.)
                row['lift'] = (.32*np.tanh(height/.65)).round(5).tolist()
            n = len(pos)
            row['preview_seconds'] = round(length,4)
            hands = pts[:,[7,10]]-pts[:,0:1]
            speed = np.linalg.norm(np.diff(hands,axis=0),axis=2)*(n-1)/length
            if np.max(np.ptp(pts,axis=0))<.005:
                row['skip']='static'
                continue
            peak = int(np.argmax(speed.max(axis=1)))+1
            row.update(peak=round(peak/(n-1),4),wrist_m_s=round(float(speed.max()),3),
                       stance_m=round(float(np.median(np.linalg.norm(pts[:,13]-pts[:,16],axis=1))),3))
            data[key] = serialize(key,length,world,pos)
            poses[key] = pts.round(5).tolist()
    if len(catalog)!=226 or not data:
        raise ValueError('Unexpected source collection')
    for name,value in [('catalog',catalog),('reference',poses),('motions',data)]:
        payload = json.dumps(value,separators=(',',':'),allow_nan=False).encode()
        if len(payload)>64000000:
            raise ValueError(name)
        (OUT/(name+'.json.gz' if name=='motions' else name+'.json')).write_bytes(
            gzip.compress(payload,mtime=0) if name=='motions' else payload)
    print('SECT',len(catalog),len(data))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('models',type=Path)
    main(parser.parse_args().models)

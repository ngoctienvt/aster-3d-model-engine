"""Convert local T-pose GLB (UAL / Mixamo / Godot Humanoid) or Kimodo SOMA77 to Aster tracks."""
import argparse
import gzip
import json
import struct
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation, Slerp
from rig import BONES

from humanoid_names import MAP, OPTIONAL, identify, check_ancestry, check_rest


def glb(path, landmarks=None):
    if not 28<=path.stat().st_size<=150_000_000:
        raise ValueError('Invalid GLB size')
    raw = path.read_bytes()
    magic, version, size, n, tag = struct.unpack_from('<4sIII4s', raw)
    if (magic,version,size,tag) != (b'glTF',2,len(raw),b'JSON') or raw[24+n:28+n]!=b'BIN\0':
        raise ValueError('Expected a self-contained GLB 2.0')
    if 28+n>size or struct.unpack_from('<I',raw,20+n)[0]!=size-28-n:
        raise ValueError('Invalid binary chunk length')
    doc = json.loads(raw[20:20+n])
    if len(doc.get('buffers',[]))!=1 or 'uri' in doc['buffers'][0]:
        raise ValueError('Expected one embedded GLB buffer')
    nodes = doc['nodes']
    ids, family = (landmarks,None) if landmarks else identify(nodes)
    parents = {}
    for i,node in enumerate(nodes):
        for child in node.get('children',[]):
            if type(child)!=int or not 0<=child<len(nodes) or child in parents:
                raise ValueError("Invalid or shared child in rig")
            parents[child] = i
    if not landmarks:
        check_ancestry(ids,parents)

    def read(idx):
        a = doc['accessors'][idx]
        v = doc['bufferViews'][a['bufferView']]
        width = {'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]
        if a['componentType']!=5126 or v['buffer'] or not 0<a['count']<=100000 or 'sparse' in a:
            raise ValueError('Unsupported animation accessor')
        start = 28+n+v.get('byteOffset',0)+a.get('byteOffset',0)
        stride = v.get('byteStride',4*width)
        end = start+(a['count']-1)*stride+width*4
        if (start<28+n or stride<width*4 or a.get('byteOffset',0)<0 or v.get('byteOffset',0)<0
                or end>min(size,28+n+v.get('byteOffset',0)+v['byteLength'])):
            raise ValueError('Invalid animation buffer')
        return np.ndarray((a['count'],width),'<f4',raw,start,(stride,4)).astype(float)

    def world(tracks):
        cache = {}
        def bone(i):
            if i not in cache:
                v = nodes[i]
                if 'matrix' in v:
                    raise ValueError('Export rig using TRS transforms')
                r = Rotation.from_quat(tracks.get((i,'rotation'),v.get('rotation',[0,0,0,1]))).as_matrix()
                x = np.asarray(tracks.get((i,'translation'),v.get('translation',[0,0,0])))
                scale = np.asarray(tracks.get((i,'scale'),v.get('scale',[1,1,1])))
                if i in parents:
                    pr, px, ps = bone(parents[i])
                    x = px + (pr @ (x*ps)[...,None])[...,0]
                    r = pr @ r
                    scale = scale*ps
                cache[i] = r,x,scale
            return cache[i]
        return {k:bone(i) for k,i in ids.items()}

    rest = world({})
    sign = 1. if landmarks else check_rest(rest)
    facing = np.diag([sign,1.,sign])
    for anim in doc['animations']:
        if anim['name']=='A_TPose':
            continue
        curves = {}
        for channel in anim['channels']:
            t = channel['target']
            if t['path'] not in ('translation','rotation') and not (landmarks and t['path']=='scale'):
                continue
            s = anim['samplers'][channel['sampler']]
            mode = s.get('interpolation','LINEAR')
            if mode not in ('LINEAR','STEP'):
                raise ValueError('Bake linear keys before import')
            ts, values = read(s['input']),read(s['output'])
            if (ts.shape!=(len(values),1) or values.shape[1]!=(4 if t['path']=='rotation' else 3)
                    or not np.isfinite(ts).all() or not np.isfinite(values).all()
                    or ts[0,0]<0 or (np.diff(ts[:,0])<=0).any() or not 0<=t['node']<len(nodes)):
                raise ValueError('Invalid keyframes for '+str(t))
            curves[t['node'],t['path']] = ts.ravel(),values,mode
        if not curves:
            raise ValueError("No joint transforms in "+anim['name'])
        length = max(ts[-1] for ts,_,_ in curves.values())
        if not 0<length<=60:
            raise ValueError('Expected clips up to 60 seconds')
        grid = np.linspace(0,length,max(2,round(length*30)+1))
        tracks = {}
        for k,(ts,vs,mode) in curves.items():
            if mode=='STEP':
                tracks[k]=vs[np.maximum(0,np.searchsorted(ts,grid,side='right')-1)]
            elif len(ts)==1:
                tracks[k]=vs[0]
            elif k[1]=='rotation':
                tracks[k]=Slerp(ts,Rotation.from_quat(vs))(grid.clip(ts[0],ts[-1])).as_quat()
            else:
                tracks[k]=np.stack([np.interp(grid,ts,c) for c in vs.T],axis=1)
        w = world(tracks)
        if landmarks:
            yield anim['name'],length,rest,w,len(grid)
            continue
        # An existing bone without rotation keys is still a procedural joint.
        rots = {key:facing@w[key][0]@rest[key][0].T@facing for key in ids
                if key not in OPTIONAL or (ids[key],'rotation') in tracks}
        pos = (np.broadcast_to(w['Hips'][1],(len(grid),3))-rest['Hips'][1])@facing
        label = 'MixamoAction' if family=="Mixamo" and len(doc['animations'])==1 else anim['name'].split('|')[-1]
        yield label,length,rots,pos*.91/rest['Hips'][1][1]


def soma(path):
    import zipfile
    with zipfile.ZipFile(path) as z:
        if sum(v.file_size for v in z.infolist())>64_000_000:
            raise ValueError('SOMA archive too large')
    with np.load(path,allow_pickle=False) as f:
        r,p,h,fps = (f[k] for k in ('soma_global_rots','soma_root_pos','soma_hip_y','fps'))
    if r.shape!=(len(p),77,3,3) or p.shape!=(len(p),3) or not 2<=len(p)<=3600 or not 1<=fps<=120 or not .3<h<2:
        raise ValueError('Invalid SOMA clip')
    yield path.stem,(len(p)-1)/float(fps),{k:r[:,v[2]] for k,v in MAP.items()},(p-[p[0,0],h,p[0,2]])*.91/h


def convert(name,length,world,pos):
    # Rotate the Aster hanging arm bind pose into the source T pose before applying motion.
    for side,sign in [('L',1),('R',-1)]:
        for bone,child in [('Arm','Elbow'),('Elbow','Wrist')]:
            offset = np.subtract(BONES[child+side][1],BONES[bone+side][1])
            correction = Rotation.align_vectors([sign,0,0],offset.astype(float))[0].as_matrix()
            world[bone+side] = world[bone+side] @ correction
        world['Wrist'+side] = world['Wrist'+side] @ correction
        for key in list(world):
            if key.endswith(side) and key[:-1].rstrip('123') in ('Thumb','Index','Middle','Ring','Little'):
                world[key] = world[key] @ correction
    return serialize(name,length,world,pos)


def serialize(name,length,world,pos):
    if not np.isfinite(pos).all() or np.max(abs(pos))>25:
        raise ValueError('Invalid root')
    out = {'offset':(pos+[0,.91,0]).round(6).tolist()}
    for key,rot in world.items():
        parent = BONES[key][0]
        while parent and parent not in world:
            parent = BONES[parent][0]
        local = np.swapaxes(world[parent],-1,-2)@rot if parent else rot
        q = Rotation.from_matrix(np.broadcast_to(local,(len(pos),3,3))).as_quat()
        out[key] = q.round(6).tolist()
    print(name,round(length,3),len(pos),pos.min(0).round(2),pos.max(0).round(2))
    return {'length':length,'tracks':out}


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sources',nargs='+',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    data={}
    for src in args.sources:
        if src.stat().st_size>150_000_000:
            parser.error('Source too large')
        try:
            for clip in (soma(src) if src.suffix.lower()=='.npz' else glb(src)):
                if clip[0] in data:
                    parser.error('Duplicate clip '+clip[0])
                data[clip[0]]=convert(*clip)
        except (ValueError,KeyError,IndexError,TypeError,struct.error) as error:
            parser.error(f'{src.name}: {error}')
    if not data or not args.out.name.endswith('.json.gz'):
        parser.error('Expected animation data and .json.gz destination')
    args.out.write_bytes(gzip.compress(json.dumps(data,separators=(',',':'),allow_nan=False).encode(),mtime=0))

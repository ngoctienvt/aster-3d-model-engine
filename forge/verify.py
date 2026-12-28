"""Check floating data and evaluate actual skinning under Godot's sampled animation transforms."""
import json
import struct
import sys
from pathlib import Path
import numpy as np
from rig import NAMES, RIG
from morph import targets

ROOT = Path(__file__).resolve().parents[1]


def decode(file):
    blob = file.read_bytes()
    magic,version,size,n,chunk = struct.unpack_from('<4sIII4s',blob)
    if magic!=b'glTF' or chunk!=b'JSON' or version!=2 or size!=len(blob):
        raise ValueError(f'Invalid GLB header {file}')
    doc = json.loads(blob[20:n+20])
    data = memoryview(blob)[28+n:]
    sizes = {'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1,'MAT4':16}
    def array(i):
        a = doc['accessors'][i]
        view = doc['bufferViews'][a['bufferView']]
        typ = {5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']]
        v = np.frombuffer(data,typ,-1 if not view['byteLength'] else view['byteLength']//np.dtype(typ).itemsize,
                          view['byteOffset']).reshape(a['count'],sizes[a['type']])
        if not np.isfinite(v).all():
            raise ValueError(f'Invalid numeric data in {file}')
        return v
    return doc,array


def read(file):
    doc,array=decode(file)
    skin = doc['skins'][0]
    if [doc['nodes'][i]['name'] for i in skin['joints']]!=NAMES:
        raise ValueError(f'Joint order mismatch: {file}')
    np.testing.assert_allclose(-array(skin['inverseBindMatrices'])[:,12:15],RIG,atol=1e-6)
    source = []
    mesh = doc['meshes'][0]
    names = mesh.get('extras',{}).get('targetNames',[])
    if names!=targets(file.stem) or len(mesh.get('weights',[]))!=len(names):
        raise ValueError(f'Invalid blend shapes {file}')
    for entry in mesh['primitives']:
        attrs = {name:array(i) for name,i in entry['attributes'].items()}
        p = attrs['POSITION']
        faces = array(entry['indices']).reshape(-1,3)
        if faces.max()>=len(p) or min(p[:,1])<-.01 or max(p[:,1])>1.9:
            raise ValueError(f'Bad bounds {file}')
        np.testing.assert_allclose(np.linalg.norm(attrs['NORMAL'],axis=1),1.,atol=.0001)
        if len(entry.get('targets',[]))!=len(names):
            raise ValueError(f'Missing morph target {file}')
        normal_offsets = {}
        for key,indices in zip(names,entry.get('targets',[])):
            delta = array(indices['POSITION'])
            if delta.shape!=p.shape or not np.isfinite(p+delta).all():
                raise ValueError(f'Invalid displacement {file} {key}')
            if 'NORMAL' in indices:
                dn = array(indices['NORMAL'])
                if dn.shape!=p.shape:
                    raise ValueError(f'Invalid morph normal length {file} {key}')
                base = {'GripFan':'GripL','GripPole':'GripR'}.get(key)
                normals = attrs['NORMAL'] + normal_offsets.get(base,0.) + dn
                np.testing.assert_allclose(np.linalg.norm(normals,axis=1),1.,atol=.0002,
                                           err_msg=f'Deformed normals {file} {key}')
                normal_offsets[key] = dn
        w = attrs['WEIGHTS_0']
        j = attrs['JOINTS_0']
        if j.max()>=len(NAMES) or w.min()<0:
            raise ValueError(f'Bad skinning on {file}')
        np.testing.assert_allclose(w.sum(1),1.,atol=1e-5)
        source.append((p,w,j))
    return [np.concatenate(rows) for rows in zip(*source)]


def posed(mesh, transforms):
    p,w,j = mesh
    matrix = (transforms[j]*w[...,None,None]).sum(1)
    return np.einsum('nij,nj->ni',matrix[:,:,:3],p)+matrix[:,:,3]


def measure():
    assets = {f.stem:read(f) for f in (ROOT/'models').glob('*.glb')}
    if not assets:
        raise ValueError('No GLB models')
    print('GLB verified',len(assets),'independent items,',sum(len(targets(k)) for k in assets),'blend shapes')
    poses = json.loads((ROOT/'logs/poses.json').read_text(encoding='utf8'))
    samples = poses['frames']
    remap = [poses['names'].index(k) for k in NAMES]
    feet = assets['greaves']
    sole = feet[0][:,1]<.009
    feet = [a[sole] for a in feet]
    sides = [feet[0][:,0]>0,feet[0][:,0]<0]
    summary = {}
    for clip in sorted({row['clip'] for row in samples}):
        contact = []
        for row in samples:
            if row['clip']!=clip:
                continue
            points = posed(feet,np.asarray(row['transforms'])[remap])
            contact.append([np.min(points[s,1])*1000 for s in sides])
        left,right = np.array(contact).T
        low = np.minimum(left,right)
        summary[clip] = dict(samples=len(low),min_mm=round(float(low.min()),2),
                             worst_gap_mm=round(float(low.max()),2),max_lift_mm=round(float(np.max(contact)),2))
        print(clip, summary[clip])
        if len(low)!=48 or max(abs(low))>2.:
            raise ValueError(f'{clip} ground contact exceeds 2 mm or missing samples')
        if clip=='Walk' and '--detail' in sys.argv:
            print(np.array(contact).round(1).tolist())
    (ROOT/'logs/fit.json').write_text(json.dumps(summary,indent=2),encoding='utf8')


if __name__=='__main__':
    measure()

"""Small deterministic GLB writer for the shared skeleton and separate skinned garments."""
from collections import defaultdict
import json
import struct
import numpy as np
from shape import normals
from sculpt import FIELDS, normal_delta
from rig import BONES, NAMES, RIG, weights
from morph import deltas, targets as morph_names


class Part:
    def __init__(self, name):
        self.name = name
        self.fingers = []
        self.hand = 'skin'                     # The material that holds the fingers.
        self.surfaces = defaultdict(list)
        self.secondary_uv = defaultdict(list)
        self.extra_uv = defaultdict(lambda: defaultdict(list))

    def add(self, p, n, c, uv, tris, bind, mat):
        v = p.reshape(-1,3)
        rgba = np.broadcast_to(c,p.shape).reshape(-1,3).clip(0,1)
        linear = np.where(rgba < .04045, rgba/12.92,((rgba+.055)/1.055)**2.4)
        j,w = weights(v,bind)
        self.surfaces[mat].append((v*.01,n.reshape(-1,3),linear,uv.reshape(-1,2),j,w,tris.reshape(-1,3)))

    def save(self, path):
        data = bytearray()
        views, accessors = [], []
        def array(a, kind, code=5126, bounds=False):
            a = np.ascontiguousarray(a,dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[code])
            if not np.isfinite(a).all():
                raise ValueError(f'Non-finite vertex in {self.name}')
            data.extend(b'\0'*(-len(data)%4))
            views.append(dict(buffer=0,byteOffset=len(data),byteLength=a.nbytes))
            data.extend(a.tobytes())
            item = dict(bufferView=len(views)-1,componentType=code,count=len(a),type=kind)
            if bounds:
                item.update(min=a.min(0).tolist(),max=a.max(0).tolist())
            accessors.append(item)
            return len(accessors)-1
        bones = [dict(name=n) for n in NAMES]
        for i,k in enumerate(NAMES):
            parent = BONES[k][0]
            if parent:
                idx = NAMES.index(parent)
                bones[idx].setdefault('children',[]).append(i)
                bones[i]['translation'] = (RIG[i]-RIG[idx]).round(7).tolist()
        inv = np.tile(np.eye(4),(len(bones),1,1))
        inv[:,3,:3] = -RIG
        skin = dict(name='Aster',skeleton=0,joints=list(range(len(bones))),inverseBindMatrices=array(inv,'MAT4'))
        mats, prim = [], []
        count, triangles = 0,0
        for name, items in self.surfaces.items():
            fields = list(zip(*items))
            v,n,c,uv,j,w = [np.concatenate(t) for t in fields[:-1]]
            start = np.cumsum([0]+[len(x) for x in fields[0][:-1]])
            f = np.concatenate([t+off for t,off in zip(fields[-1],start)])
            a,b,d = v[f].transpose((1,0,2))
            good = np.linalg.norm(np.cross(b-a,d-a),axis=1)>1.e-11
            f = f[good]
            if not len(f):
                raise ValueError('Empty surface '+name)
            count += len(v)
            triangles += len(f)
            pbr = dict(metallicFactor=.6 if name=='gold' else 0,roughnessFactor=.68)
            mats.append(dict(name=name,doubleSided=True,pbrMetallicRoughness=pbr))
            # Reserve alpha for a bind-space depth gradient on layered hair.
            if name=='anime-hair':
                c=np.column_stack((c,np.clip((v[:,2]+.08)/.18,0.,1.)))
            attrs = dict(POSITION=array(v,'VEC3',bounds=True),NORMAL=array(n,'VEC3'),
                         COLOR_0=array(c,'VEC4' if c.shape[1]==4 else 'VEC3'),TEXCOORD_0=array(uv,'VEC2'),
                         JOINTS_0=array(j,'VEC4',5121),WEIGHTS_0=array(w,'VEC4'))
            if name in ('hair','anime-hair') and name not in self.secondary_uv:
                attrs['TEXCOORD_1'] = array(v[:,:2],'VEC2')
            elif name in self.secondary_uv:
                detail = np.concatenate(self.secondary_uv[name])
                if detail.shape != uv.shape or not np.isfinite(detail).all():
                    raise ValueError('Invalid secondary UV: '+name)
                attrs['TEXCOORD_1'] = array(detail,'VEC2')
            elif name in ('cards','fibres'):
                # Planar coordinates for the frontal hair detail, excluded on the tail.
                planar = (v[:,:2]-[0,1.5954])/[.26,.26]+.5
                planar[:,1] -= np.clip(-v[:,2]*22,0,1)*2
                attrs['TEXCOORD_1'] = array(planar,'VEC2')
            for attr_name, chunks in sorted(self.extra_uv.get(name, {}).items()):
                extra = np.concatenate(chunks)
                if extra.shape != uv.shape or not np.isfinite(extra).all():
                    raise ValueError(f'Invalid {attr_name}: {name}')
                attrs[attr_name] = array(extra, 'VEC2')
            fingers = []
            if name==self.hand:
                for side,digit,idx in self.fingers:
                    fingers.append((side,digit,slice(start[idx],start[idx]+len(fields[0][idx]))))
            targets = []
            poses = {}
            for key,delta in zip(morph_names(self.name),deltas(self.name,v,j,w,name,fingers)):
                target = dict(POSITION=array(delta,'VEC3',bounds=True))
                if (key in FIELDS or key=='Taper') and (name in ('face','dermis','porcelain','ink-face') or
                                      (name=='anime-skin' and key!='Brows')):
                    target['NORMAL']=array(normal_delta(key,v,n,delta),'VEC3')
                if fingers and key.startswith("Grip"):
                    # The additive pole/fan shapes build on the matching sword/shield fist.
                    base = {'GripPole':'GripR','GripFan':'GripL'}.get(key)
                    pos0,n0 = poses.get(base,(v,n))
                    pos,n1 = pos0+delta,n0.copy()
                    for side,digit,block in fingers:
                        if (side>0)!=(key in ('GripL','GripFan')):
                            continue
                        ring = 10 if digit==4 else 9
                        n1[block] = normals(pos[block].reshape(-1,ring,3),True).reshape(-1,3)
                    target['NORMAL']=array(n1-n0,'VEC3')
                    poses[key]=(pos,n1)
                targets.append(target)
            prim.append(dict(attributes=attrs,indices=array(f.ravel(),'SCALAR',5123 if len(v)<65536 else 5125),
                             material=len(mats)-1))
            if targets:
                prim[-1]["targets"] = targets
        nodes = bones+[dict(name=self.name,mesh=0,skin=0)]
        data.extend(b'\0'*(-len(data)%4))
        mesh = dict(name=self.name,primitives=prim)
        names = morph_names(self.name)
        if names:
            mesh.update(weights=[0.]*len(names),extras=dict(targetNames=names))
        doc = dict(asset=dict(version='2.0',generator='Aster Atelier'),scene=0,
                   scenes=[dict(nodes=[0,len(bones)])],nodes=nodes,materials=mats,
                   skins=[skin],meshes=[mesh],
                   buffers=[dict(byteLength=len(data))],bufferViews=views,accessors=accessors)
        head = json.dumps(doc,separators=(',',':')).encode()
        head += b' '*(-len(head)%4)
        buf = (struct.pack('<4sIII4s',b'glTF',2,len(head)+len(data)+28,len(head),b'JSON')+
               head+struct.pack('<I4s',len(data),b'BIN\0')+data)
        if not path.exists() or path.read_bytes() != buf:
            path.write_bytes(buf)
        return dict(vertices=count,triangles=triangles,surfaces=len(prim),bytes=len(buf))

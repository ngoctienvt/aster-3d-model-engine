"""Write a skinned core and rigid pivoted plates in a single GLB."""
import io
import json
import struct
import numpy as np
from PIL import Image
import motion_frost_brute as motion
from surface import atlas, bake


def export(parts,folder,palette,rest):
    folder.mkdir(exist_ok=True,parents=True)
    nodes,meshes,views,access,clips,images,materials = [],[],[],[],[],[],[]
    raw=bytearray()
    bones=list(rest)

    def blob(data):
        views.append(dict(buffer=0,byteOffset=len(raw),byteLength=len(data)))
        raw.extend(data)
        raw.extend(bytes(-len(raw)%4))
        return len(views)-1

    def pack(a,kind=5126,bounds=False):
        a=np.asarray(a,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[kind])
        if not np.isfinite(a).all():
            raise ValueError('Nonfinite accessor')
        width=a.shape[1] if a.ndim>1 else 1
        desc=dict(bufferView=blob(a.tobytes()),count=len(a),componentType=kind,
                  type={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}[width])
        if bounds:
            desc.update(min=a.reshape(-1,width).min(0).tolist(),max=a.reshape(-1,width).max(0).tolist())
        access.append(desc)
        return len(access)-1

    def child(parent,node):
        nodes[bones.index(parent)].setdefault('children',[]).append(len(nodes))
        nodes.append(node)

    inv=[]
    for b,(parent,point) in rest.items():
        bind=np.eye(4)
        bind[:3,3]=np.negative(point)
        inv.append(bind.T.ravel())
        if parent:
            child(parent,dict(name=b,translation=np.subtract(point,rest[parent][1]).tolist()))
        else:
            nodes.append(dict(name=b))
    skin=dict(joints=list(range(len(bones))),skeleton=0,inverseBindMatrices=pack(inv))
    for label,b,offset in [('glint','hand.R',[0,0,0]),('fist','hand.R',[0,-.45,.30]),('chest','chest',[0,.11,.664])]:
        child(b,dict(name='socket_'+label,translation=offset))

    for label,data in atlas(palette):
        buf=io.BytesIO()
        Image.fromarray(data.repeat(16,axis=1)).save(buf,'PNG')
        images.append(dict(name=label,mimeType='image/png',bufferView=blob(buf.getvalue())))
    for label,rough in [('body',1.),('ice',1.)]:
        materials.append(dict(name=label,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),
            roughnessFactor=rough,metallicFactor=0,metallicRoughnessTexture=dict(index=2)),emissiveTexture=dict(index=1),emissiveFactor=[.55,.39,.84]))

    shells=[]
    for idx,solids in parts.items():
        shells.append(len(solids))
        label=f'armor_{idx:02}' if idx else 'stone'
        if idx and len({s[0] for s in solids})!=1:
            raise ValueError(label)
        v,normals,uv,owners=bake(solids,idx!=0)
        # Preserve normal splits and rigid joint boundaries while sharing vertices.
        joint=np.array([bones.index(b) for b in owners])
        keys=np.column_stack([v,normals,uv,joint])
        _,pick,indices=np.unique(np.round(keys,7),axis=0,return_index=True,return_inverse=True)
        v,normals,uv=v[pick],normals[pick],uv[pick]
        joints=np.zeros((len(v),4),dtype=np.uint8)
        joints[:,0]=joint[pick]
        index=pack(indices.ravel(),5123)
        views[access[index]['bufferView']]['target']=34963
        attrs=dict(NORMAL=pack(normals),TEXCOORD_0=pack(uv))
        if idx:
            bone=owners[0]
            centre=(v.min(0)+v.max(0))/2
            child(bone,dict(name=label,mesh=idx,translation=(centre-rest[bone][1]).tolist()))
            v-=centre
        else:
            attrs.update(JOINTS_0=pack(joints,5121),WEIGHTS_0=pack([[1,0,0,0]]*len(v)))
            body=len(nodes)
            nodes.append(dict(name=label,mesh=idx,skin=0))
        attrs['POSITION']=pack(v,bounds=True)
        for attr in attrs.values():
            views[access[attr]['bufferView']]['target']=34962
        meshes.append(dict(name=label,primitives=[dict(indices=index,attributes=attrs,material=int(bool(idx)))]))

    events={}
    for name,end in motion.DURATION.items():
        times=list(np.arange(0,end-1e-6,1/motion.FPS))+[end]
        if name=='rush':
            times.append(.25)
            times.sort()
        if name in motion.HIT:
            events[name]=dict(load=motion.LOAD[name],contact=motion.HIT[name],end=end)
            times=sorted(set(round(t,6) for t in times+list(events[name].values())))
        poses=[motion.pose(name,t) for t in times]
        clock=pack(times,bounds=True)
        channels,samplers=[],[]
        for i,b in enumerate(bones[1:],1):
            for k,path in enumerate(['translation','rotation']):
                values=np.array([row[b][k] for row in poses])
                if np.allclose(values,nodes[i]['translation'] if not k else [0,0,0,1],atol=1e-7):
                    continue
                if k:
                    for j in range(1,len(values)):
                        if values[j-1]@values[j]<0:
                            values[j]*=-1
                channels.append(dict(sampler=len(samplers),target=dict(node=i,path=path)))
                samplers.append(dict(input=clock,output=pack(values)))
        clips.append(dict(name=name,channels=channels,samplers=samplers,extras=dict(loop=name in motion.LOOP)))

    doc=dict(asset=dict(version='2.0',generator='Aster Atelier'),scene=0,scenes=[dict(nodes=[0,body])],
             nodes=nodes,skins=[skin],meshes=meshes,materials=materials,accessors=access,images=images,
             textures=[dict(source=i,sampler=0) for i in range(len(images))],samplers=[dict(magFilter=9729,minFilter=9729)],
             animations=clips,buffers=[dict(byteLength=len(raw))],bufferViews=views,extras=dict(shells=shells))
    data=json.dumps(doc,separators=(',',':')).encode()
    data+=b' '*(-len(data)%4)
    glb=struct.pack('<4sIII4s',b'glTF',2,28+len(data)+len(raw),len(data),b'JSON')+data+struct.pack('<I4s',len(raw),b'BIN\0')+raw
    (folder/'frost_brute.glb').write_bytes(glb)
    (folder/'frost_brute.clips.json').write_text(json.dumps(events,indent=2)+'\n')
    print('GLB',len(glb),'bytes',len(bones),'bones',len(clips),'clips',sum(shells),'closed solids')



"""Assemble authored Aster pieces into a self-contained binary glTF 2.0 character."""
from hashlib import sha256
import json
from pathlib import Path
import re
import struct
import numpy as np
from anime_assets import ROOT, STAGE, SLOTS
from anime_input import library, validate
from hairdeck_material import ensure_strand_map, resolve_hair_material
from rig import NAMES, RIG
from three_skin import nodes, motions, fit_mesh, pigment, EXPRESSION, stature
from three_face import sculpt, makeup
from verify import decode


class Buffer:
    def __init__(self):
        self.binary=bytearray()
        self.views=[]
        self.accessors=[]

    def append(self,payload,target=None):
        self.binary.extend(b'\0'*(-len(self.binary)%4))
        self.views.append(dict(buffer=0,byteOffset=len(self.binary),byteLength=len(payload)))
        if target:
            self.views[-1]['target']=target
        self.binary.extend(payload)
        return len(self.views)-1

    def add(self,value,kind,component=5126,bounds=False,target=None):
        dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[component]
        a=np.ascontiguousarray(value,dtype=dtype)
        if not len(a) or not np.isfinite(a).all():
            raise ValueError('Invalid vertex or animation data')
        view=self.append(a.tobytes(),target)
        info=dict(bufferView=view,count=len(a),componentType=component,type=kind)
        if bounds:
            rows=a.reshape(len(a),-1)
            info.update(min=rows.min(axis=0).tolist(),max=rows.max(axis=0).tolist())
        self.accessors.append(info)
        return len(self.accessors)-1

    def encode(self,doc):
        doc.update(buffers=[{'byteLength':len(self.binary)}],bufferViews=self.views,accessors=self.accessors)
        head=json.dumps(doc,allow_nan=False,separators=(',',':')).encode('utf8')
        head+=b' '*(-len(head)%4)
        self.binary.extend(b'\0'*(-len(self.binary)%4))
        header=struct.pack('<4sIII4s',b'glTF',2,len(head)+len(self.binary)+28,len(head),b'JSON')
        return header+head+struct.pack('<I4s',len(self.binary),b'BIN\0')+self.binary


def sources(spec):
    """Only catalog or content-addressed personal files may become a GLB dependency."""
    gear=spec['outfit']
    paths={k:ROOT/'models'/(name+'.glb') for k,name in gear.items() if name}
    paths.update(face_sdf=ROOT/'models/anime-sdf.png',ramp=ROOT/'models/anime-ramp.png',
                 brocade=ROOT/'models/tide-brocade.png')
    if gear['hair'].startswith('anime-'):
        paths['shadow']=ROOT/'models'/(gear['hair']+'-shadow.png')
    for slot,record in spec.get('design',{}).get('assets',{}).items():
        name,revision=record['id'],record['rev']
        if not re.fullmatch('[a-f0-9]{24}',revision):
            raise ValueError('Bad asset revision')
        root=STAGE/revision
        if not root.resolve().is_relative_to(STAGE.resolve()):
            raise ValueError('Bad version directory')
        if slot in SLOTS and name in SLOTS[slot] and gear[slot]==name:
            paths[slot]=root/(name+'.glb')
        elif name=={'face_sdf':'anime-sdf','brocade':'brocade'}.get(slot):
            paths[slot]=root/(name+'.png')
        else:
            raise ValueError('Asset does not match the recipe')
        inputs=[paths[slot]]
        if slot=='hair':
            paths['shadow']=root/(name+'-shadow.png')
            inputs.append(paths['shadow'])
        digest=sha256(b'Aster personal mesh 1')
        for item in inputs:
            if item.resolve().parent!=root.resolve():
                raise ValueError('Asset outside version directory')
            digest.update(item.read_bytes())
        if digest.hexdigest()[:24]!=revision:
            raise ValueError('Changed versioned asset '+slot)
    return paths


def part(buffer,path,spec,mat_ids):
    data,read=decode(path)
    skin=data['skins'][0]
    if [data['nodes'][i]['name'] for i in skin['joints']]!=NAMES:
        raise ValueError('Skeleton mismatch in '+path.name)
    if not np.allclose(-read(skin['inverseBindMatrices'])[:,12:15],RIG,atol=1.e-6):
        raise ValueError('Bind mismatch in '+path.name)
    mesh=data['meshes'][0]
    keys=mesh.get('extras',{}).get('targetNames',[])
    result={'name':path.stem,'primitives':[]}
    surface=None
    for prim in mesh['primitives']:
        layer=data['materials'][prim['material']]['name']
        attrs={k:read(v) for k,v in prim['attributes'].items()}
        deltas={k:{n:read(v) for n,v in channels.items()}
                for k,channels in zip(keys,prim.get('targets',[]),strict=True)}
        indices=read(prim['indices']).ravel()
        original=attrs['POSITION']
        expressions=fit_mesh(spec,path.stem,attrs,deltas)
        attrs['COLOR_0']=pigment(attrs,layer,spec['dyes'],path.stem)
        if path.stem=='anime':
            surface=sculpt(attrs,original,layer,spec['proportions'],indices,surface)
            attrs['COLOR_0']=makeup(attrs['COLOR_0'],attrs,layer,spec['proportions'])
        joints=attrs['JOINTS_0']
        weights=attrs['WEIGHTS_0'].copy()
        # Adjacent profile knots can bind to the same bone. glTF requires one contribution.
        for i in range(3):
            for j in range(i+1,4):
                duplicate=joints[:,i]==joints[:,j]
                weights[duplicate,i]+=weights[duplicate,j]
                weights[duplicate,j]=0.
        attrs['JOINTS_0']=np.where(weights==0,0,joints)
        attrs['WEIGHTS_0']=weights
        if np.any(weights<0) or not np.allclose(weights.sum(1),1.) or attrs['JOINTS_0'].max()>=len(NAMES):
            raise ValueError('Bad skin weights in '+path.name)
        if indices.max()>=len(weights) or len(indices)%3:
            raise ValueError('Invalid index data')
        attributes={k:buffer.add(v,'VEC'+str(v.shape[1]),5121 if k=='JOINTS_0' else 5126,k=='POSITION',34962)
                    for k,v in attrs.items()}
        row=dict(attributes=attributes,material=mat_ids.setdefault(layer,len(mat_ids)),
                 indices=buffer.add(indices,'SCALAR',5123 if indices.max()<65536 else 5125,target=34963))
        if expressions:
            result.update(weights=[0.]*len(EXPRESSION),extras={'targetNames':EXPRESSION})
            row['targets']=[{'POSITION':buffer.add(v,'VEC3',bounds=True,target=34962)} for v in expressions.values()]
        result['primitives'].append(row)
    return result


def serialize(spec):
    validate(spec)
    return compose(spec,sources(spec))


def compose(spec,files,*,art=None):
    """Pack a validated catalog recipe with trusted, locally authored part files."""
    validate(spec)
    for slot,name in spec['outfit'].items():
        if name and (slot not in files or files[slot].name!=name+'.glb'):
            raise ValueError('Missing or mismatched geometry in '+slot)
        if not name and slot in files:
            raise ValueError('Unexpected geometry in '+slot)
    for path in files.values():
        if not path.resolve().is_relative_to(ROOT) or not path.is_file():
            raise ValueError('Expected a local part inside the project')
    profile=spec['proportions']
    buffer=Buffer()
    inv=np.tile(np.eye(4),(len(NAMES),1,1))
    inv[:,3,:3]=-RIG
    skin=dict(name='Aster',skeleton=0,joints=list(range(len(NAMES))),inverseBindMatrices=buffer.add(inv,'MAT4'))
    bones=nodes(profile)
    meshes=[]
    roots=[0]
    mat_ids={}
    for slot in sorted(spec['outfit']):
        if slot in files:
            roots.append(len(bones))
            bones.append(dict(name='slot_'+slot,mesh=len(meshes),skin=0,extras={'slot':slot,'piece':files[slot].stem}))
            meshes.append(part(buffer,files[slot],spec,mat_ids))
    maps={}
    images=[]
    textures=[]
    hair_mat=None
    if spec['outfit']['hair']=='anime-hairdeck' and spec.get('hair_material') is not None:
        recolor=spec.get('design',{}).get('cut',{}).get('hair',{}).get('recolor',0)
        hair_mat=resolve_hair_material(spec['hair_material'],dye=spec['dyes'].get('hair'),recolor=recolor)
        if 'hair_strand' not in files:
            files={**files,'hair_strand':ensure_strand_map()}
    for key in ('face_sdf','shadow','ramp','brocade','hair_strand'):
        if key in files:
            maps[key]=len(images)
            images.append(dict(name=key,mimeType='image/png',bufferView=buffer.append(files[key].read_bytes())))
            textures.append(dict(name=key,source=maps[key]))
    meta=dict(version=1,profile=profile,centimetres=stature(profile)[0],dyes=spec['dyes'],maps=maps,
              art=spec.get('design',{}).get('art',{}) if art is None else art,slots=spec['outfit'])
    if hair_mat is not None:
        meta['hairMaterial']=hair_mat
    if spec['outfit']['hair']=='anime-hairdeck' and isinstance(spec.get('hair_style'),dict) and spec['hair_style'].get('physics'):
        meta['hairPhysics']=spec['hair_style']['physics']
    materials=[dict(name=k,doubleSided=True,pbrMetallicRoughness={
        'metallicFactor':.4 if k in ('filigree','steel','gold') else 0.,'roughnessFactor':.67}) for k in mat_ids]
    doc=dict(asset={'version':'2.0','generator':'Aster Atelier'},scene=0,
             scenes=[dict(name='Aster',nodes=roots,extras={'aster':meta})],nodes=bones,meshes=meshes,
             skins=[skin],animations=motions(spec,buffer.add),materials=materials,images=images,textures=textures)
    return buffer.encode(doc)


def assemble(spec,dest):
    payload=serialize(spec)
    dest=Path(dest)
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('xb') as f:
        f.write(payload)
    return dict(bytes=len(payload),sha256=sha256(payload).hexdigest(),bones=len(NAMES),
                parts=sum(bool(v) for v in spec['outfit'].values()),expressions=EXPRESSION,
                animations=list(library()['clips']))

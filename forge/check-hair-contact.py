"""Inspect the figure and hair of the reviewed GLB at its exact animation sample times."""
import argparse
import json

import numpy as np
from numba import njit
from scipy.spatial.transform import Rotation

from anime_run import safe_name
from hairdeck_source import PIECE, ROOT
from rig import NAMES
from verify import decode


@njit(boundscheck=True)
def contact(body,faces,hair):
    # For every body triangle use a uniform XY grid to find the hair vertices
    # under its projection. Count intersections of their rays towards +Z.
    grid=np.full((256,256),-1,np.int32)
    prev=np.zeros(len(hair),np.int32)
    count=np.zeros(len(hair),np.int32)
    dist=np.full(len(hair),np.inf)
    for i in range(len(hair)):
        x,y,z=hair[i]
        u,v=int(x*100+128),int(y*100)
        if 0<=u<256 and 0<=v<256:
            prev[i]=grid[u,v]
            grid[u,v]=i
    for face in faces:
        a,b,c=body[face[0]],body[face[1]],body[face[2]]
        bx,by=b[0]-a[0],b[1]-a[1]
        cx,cy=c[0]-a[0],c[1]-a[1]
        det=bx*cy-cx*by
        if abs(det)<1.e-15:continue
        for u in range(max(0,int(128+100*min(a[0],b[0],c[0]))),min(256,int(128+100*max(a[0],b[0],c[0]))+1)):
            for v in range(max(0,int(100*min(a[1],b[1],c[1]))),min(256,int(100*max(a[1],b[1],c[1]))+1)):
                i=grid[u,v]
                while i>=0:
                    x,y,z=hair[i]
                    w=((x-a[0])*cy-(y-a[1])*cx)/det
                    k=((y-a[1])*bx-(x-a[0])*by)/det
                    if w>=0 and k>=0 and w+k<=1.:
                        gap=a[2]+w*(b[2]-a[2])+k*(c[2]-a[2])-z
                        dist[i]=min(dist[i],abs(gap))
                        if gap>0:count[i]+=1
                    i=prev[i]
    return np.where((count%2)==1,dist,0.)

def run(path):
    d,a=decode(path/'character.glb')
    joints=d['skins'][0]['joints']
    nodes=d['nodes']
    inv=a(d['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    parents={child:key for key in joints for child in nodes[key].get('children',[]) if child in joints}
    def mesh(key):
        prim=next(m for m in d['meshes'] if m['name']==key)['primitives'][0]
        v={k:a(j) for k,j in prim['attributes'].items()}
        return v['POSITION'],v['JOINTS_0'],v['WEIGHTS_0'],a(prim['indices']).reshape(-1,3)
    body=mesh('body')
    hair=mesh(PIECE)
    if joints!=list(range(len(NAMES))) or [nodes[i]['name'] for i in joints]!=NAMES:
        raise ValueError('Expected an Aster rig')
    if not any(m['name']=='figure' for m in d['materials']):
        raise ValueError('Requires the closed Aster figure, not a clothed or open body')
    if any(i>=j for j,i in parents.items()):
        raise ValueError('Expected parent-first bone order')
    tri=body[3]
    edges=np.sort(np.stack([tri,np.roll(tri,1,1)],-1).reshape(-1,2),axis=1)
    if tri.max()>=len(body[0]) or not np.all(np.unique(edges,axis=0,return_counts=True)[1]==2):
        raise ValueError('Expected a closed body')
    roots=hair[0]
    def skin(m,mat):
        v,j,w,f=m
        t=np.einsum('nj,njkl->nkl',w,mat[j])
        return np.einsum('nij,nj->ni',t[:,:3,:3],v)+t[:,:3,3]
    results={}
    for clip in d['animations']:
        channels=[]
        for row in clip['channels']:
            s=clip['samplers'][row['sampler']]
            times=a(s['input']).ravel()
            if len(times)!=49 or np.max(abs(times-np.linspace(0,times[-1],49)))>=1.e-6:
                raise ValueError('Expected the standard 48-frame clips plus loop endpoint')
            channels.append((row['target']['node'],row['target']['path'],a(s['output'])))
        rows=[]
        for frame in range(48):
            pos=np.stack([np.array(nodes[i].get('translation',[0.,0.,0.])) for i in joints]).astype('float64')
            angles=np.tile([0.,0.,0.,1.],(len(joints),1))
            scales=np.stack([np.array(nodes[i].get('scale',[1.,1.,1.])) for i in joints])
            for i,attr,v in channels:
                (pos if attr=='translation' else angles)[i]=v[frame]
            mat=np.tile(np.eye(4),(len(joints),1,1))
            mat[:,:3,:3]=Rotation.from_quat(angles).as_matrix()*scales[:,None,:]
            mat[:,:3,3]=pos
            for i in joints:
                if i in parents:mat[i]=mat[parents[i]]@mat[i]
            mat=mat@inv
            b=skin(body,mat)
            h=skin(hair,mat)
            if not np.isfinite(b).all() or not np.isfinite(h).all() or np.any(abs(b[:,0])>=1.28) or b[:,1].max()>=2.56:
                raise ValueError('Body outside supported measurement region')
            gaps=contact(b,tri,h)
            j=int(gaps.argmax())
            hits=np.flatnonzero(gaps>.0001)
            rows.append({'frame':frame,'inside':len(hits),'max_z_mm':round(float(gaps.max()*1000),3),
                         'bind_xyz_cm':(100*roots[j].astype(float)).round(2).tolist() if len(hits) else None,
                         'foot_mm':round(float(b[:,1].min()*1000),4)})
        results[clip['name']]=rows
        worst=max(rows,key=lambda r:r['max_z_mm'])
        print(clip['name'],sum(r['inside']>0 for r in rows),'frames intersect, max',worst,'foot',max(abs(r['foot_mm']) for r in rows),flush=True)
    if set(results)!={'Idle','Walk','Salute'}:
        raise ValueError('Expected Idle, Walk and Salute')
    return results


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name',type=safe_name)
    args=parser.parse_args()
    folder=ROOT/'results'/args.name/'v1'
    if folder.resolve()!=folder or (folder/'character.glb').resolve().parent!=folder:
        raise ValueError('Use a trusted local Aster result')
    result=run(folder)
    report=folder/'hair-contact.json'
    if report.is_symlink():
        raise ValueError('Unexpected report link')
    payload=json.dumps(result,indent=1,allow_nan=False)
    if not report.exists():
        with report.open('x',encoding='utf8') as out:
            out.write(payload)
    elif report.read_text(encoding='utf8')!=payload:
        raise ValueError('Contact measurements changed. Choose a new character id.')
    if any(row['inside'] for clip in result.values() for row in clip):
        raise SystemExit('Hair vertices inside the figure. Inspect hair-contact.json')

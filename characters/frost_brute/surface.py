"""Continuous vertex normals on stone, creased chisel edges and two-tone ice."""
import numpy as np
from scipy.spatial import cKDTree
from meshkit import corner_normals


def atlas(palette):
    # Each column holds the full lit-to-shadow ramp for one pigment.
    rgb=np.array([list(bytes.fromhex(c)) for c in palette],float)
    rgb=np.pad(rgb,((0,4),(0,0)),mode='edge')
    t=np.linspace(0,1,256)[:,None,None]
    step=np.clip((t-.46)*14,0,1)
    mix=.78*t+.22*step*step*(3-2*step)
    light=rgb.copy()
    dark=rgb.copy()
    light[:5]=rgb[:5]*1.21+[6,6,10]
    dark[:5]=rgb[:5]*.56+[2,1,5]
    light[5:10]=rgb[5:10]*1.02+[6,5,4]
    dark[5:10]=rgb[5:10]*[.61,.67,.78]
    base=np.clip(light*(1-mix)+dark*mix,0,255).astype('uint8')
    glow=np.zeros_like(base)
    glow[:,10:]=rgb[10:]
    # Dielectric ice: satin body, polished bevels, rough stone in recesses.
    orm=np.zeros_like(base)
    orm[:,:,0]=255
    orm[:,:,1]=222
    orm[:,5:10,1]=np.clip(105+90*t[:,:,0],0,255).astype('uint8')
    orm[:,6,1]=162
    return [('color',base),('emit',glow),('orm',orm)]


def bake(solids,ice):
    verts,normal,colors,bones,ids=[],[],[],[],[]
    for i,(bone,color,faces) in enumerate(solids):
        verts.extend(faces.reshape(-1,3))
        # Curved surfaces share light; narrow raised tracery and spires keep a crisp ridge.
        crease = 44 if ice else 67
        normal.extend(corner_normals(faces, crease).reshape(-1,3))
        colors.extend([color]*(len(faces)*3))
        bones.extend([bone]*(len(faces)*3))
        ids.extend([i]*(len(faces)*3))
    v,n=np.array(verts),np.array(normal)
    # Contact shade only within this removable mesh. No permanent armor shadows on the core.
    points,first=np.unique(v,axis=0,return_index=True)
    dist,near=cKDTree(points).query(v,k=20)
    other=np.array(ids)[first[near]]!=np.array(ids)[:,None]
    ahead=np.einsum('ijk,ik->ij',points[near]-v[:,None],n)
    cover=np.max(np.clip(ahead/(dist+.004),0,1)*other*np.clip(1-dist/.17,0,1),axis=1)
    tone=.42-.32*n[:,1]+.075*n[:,0]+.34*cover
    if ice:
        tone+=.04*np.abs(n[:,0])-.053-.065*np.clip(v[:,1]-1.65,0,1)
    uv=np.column_stack([(np.array(colors)+.5)/16,np.clip(tone,.015,.985)])
    return v,n,uv,bones




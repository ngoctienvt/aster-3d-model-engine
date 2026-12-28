"""Per-piece ambient occlusion baked into the vertex tint.

Orthographic depth samples use a fixed sphere sequence. Each piece occludes only
itself, so removing a collar or a hat cannot leave a permanent stain on the body.
"""
import numpy as np
from numba import njit


@njit(cache=True)
def zbuffer(vertices, triangles, size):
    out=np.full((size,size),-1.e6)
    for tri in triangles:
        i,j,k=tri
        x,y,z=vertices[i]
        x1,y1,z1=vertices[j]
        x2,y2,z2=vertices[k]
        a,b=x1-x,y1-y
        c,d=x2-x,y2-y
        det=a*d-b*c
        if abs(det)<1e-9:
            continue
        for v in range(max(0,int(np.ceil(min(y,y1,y2)))),min(size,int(max(y,y1,y2))+1)):
            for u in range(max(0,int(np.ceil(min(x,x1,x2)))),min(size,int(max(x,x1,x2))+1)):
                s=((u-x)*d-(v-y)*c)/det
                t=(a*(v-y)-b*(u-x))/det
                if s>=0 and t>=0 and s+t<=1:
                    out[v,u]=max(out[v,u],z+s*(z1-z)+t*(z2-z))
    return out


def visibility(p,n,triangles,samples=40,resolution=480):
    if samples<4 or resolution<16:
        raise ValueError('Too few occlusion samples')
    center=(p.min(0)+p.max(0))*.5
    points=p-center
    radius=np.linalg.norm(points,axis=1).max()
    if not np.isfinite(radius) or radius<=0:
        raise ValueError('Empty surface for ambient occlusion')
    scale=(resolution-4)*.5/radius
    weights=np.zeros(len(p))
    covered=np.zeros(len(p))
    for i in range(samples):
        h=(i+.5)*2/samples-1.
        phi=i*np.pi*(3.-np.sqrt(5.))
        x,z=np.cos(phi),np.sin(phi)
        r=np.sqrt(1.-h*h)
        direction=np.array([r*x,h,r*z])
        projection=np.array([[-z*scale,0.,x*scale],[h*x*scale,-r*scale,h*z*scale],direction])
        q=points@projection.T
        cos=np.maximum(0.,n@direction)
        q[:,:2]+=resolution*.5
        depth=zbuffer(q,triangles,resolution)
        row,col=np.rint(q[:,:2]).astype(int).T
        gap=depth[col,row]-q[:,2]
        bias=.00045+.61/scale/(cos+.15)
        weights+=cos
        covered+=cos*(gap>bias)*np.exp(-np.maximum(0.,gap)/.088)
    ao=covered/np.maximum(weights,.0001)
    return np.clip(1.-ao*.95,.28,1.)


def bake(part):
    # Work in metres, with a unified vertex array to capture contact between materials.
    blocks=[(m,patch) for m,patches in part.surfaces.items() for patch in patches]
    starts=np.cumsum([0]+[len(patch[0]) for m,patch in blocks])
    p=np.concatenate([piece[0] for m,piece in blocks])
    n=np.concatenate([piece[1] for m,piece in blocks])
    triangles=np.concatenate([patch[-1]+offset for offset,(_,patch) in zip(starts,blocks)])
    values=visibility(p,n,triangles)
    for idx,(mat,piece) in enumerate(blocks):
        if mat not in ('ink','lashes','eyes','crystal'):
            intensity=.56 if mat in ('gold','ink-prop','ink-face') else .94
            ao=values[starts[idx]:starts[idx+1]]
            piece[2][:]*=1.-intensity*(1.-ao[:,None])
    return float(np.mean(values)),float(np.min(values))

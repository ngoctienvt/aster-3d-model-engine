"""Surface primitives. A grid winds along U then V in model space."""
import numpy as np
from numpy import pi, sin, cos, sqrt, exp, maximum, minimum, stack, clip
from scipy.interpolate import PchipInterpolator, CubicSpline

TAU = 2*pi
SIDES = (1, -1)


def rgb(s):
    if isinstance(s, str):
        return np.frombuffer(bytes.fromhex(s.lstrip('#')),dtype=np.uint8)/255.
    return np.asarray(s)


def mix(a, b, f):
    return rgb(a)+(rgb(b)-rgb(a))*np.asarray(f)[...,None]


def vec(*xyz):
    return stack(np.broadcast_arrays(*xyz),-1)


def unit(v):
    return v/np.maximum(1.e-12,np.linalg.norm(v,axis=-1,keepdims=True))


def smooth(t):
    t = clip(t,0,1)
    return t*t*(3-2*t)


def ramp(t, *keys):
    return PchipInterpolator([a for a,b in keys],[b for a,b in keys])(t)


def grid(n,m):
    return np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,m+1))


def normals(p,wrap):
    du = np.gradient(p,axis=1)
    if wrap:
        du[:,0] = du[:,-1] = p[:,1]-p[:,-2]
    dv = np.gradient(p,axis=0)
    n = np.cross(du,dv)
    bad = np.linalg.norm(n,axis=2)<1.e-10
    if np.any(bad):
        # At a collapsed ring the tangent vanishes. Preserve the incident meridian.
        for arr,dim in ((du,0),(dv,1)):
            for step in (1,-1):
                indices = np.clip(np.arange(arr.shape[dim])-step,0,arr.shape[dim]-1)
                nearby = np.take(arr,indices,axis=dim)
                alt = np.cross(nearby,dv) if dim==0 else np.cross(du,nearby)
                take = bad & (np.linalg.norm(alt,axis=2)>1.e-10)
                n[take] = alt[take]
                bad[take] = False
        if np.any(bad):
            raise ValueError('Unresolved singular surface normal')
    return unit(n)


def surface(obj,p,c,bind,mat='cloth',uv=None,wrap=False,flip=False,norm=None):
    h,w = p.shape[:2]
    if uv is None:
        uv = vec(*grid(w-1,h-1))
    if norm is None:
        norm = normals(p,wrap)
    if flip:
        norm = -norm
    i = np.arange(w*h).reshape(h,w)[:-1,:-1].ravel()[:,None]
    offsets = [0,w,1,1,w,w+1] if flip else [0,1,w,1,w+1,w]
    obj.add(p,norm,rgb(c),uv,i+offsets,bind,mat)
    return p


def oval(obj,center,radii,c,bind,mat='cloth',n=18,m=12,rot=None):
    u,v = grid(n,m)
    a,b = TAU*u,pi*(v-.5)
    d = vec(sin(a)*cos(b),sin(b),cos(a)*cos(b))
    p = d*radii
    norm = unit(d/radii)
    if rot is not None:
        p,norm = p@rot.T,norm@rot.T
    return surface(obj,center+p,c,bind,mat,wrap=True,norm=norm)


def sample(keys,t):
    values = np.array(keys,float)
    if len(values)==2:
        return values[0]+(values[1]-values[0])*np.asarray(t)[...,None]
    d = np.linalg.norm(np.diff(values[:,:3],axis=0),axis=1)
    h = np.r_[0,np.cumsum(np.maximum(.0001,d))]
    return CubicSpline(h/h[-1],values,bc_type='natural')(t)


def path(keys,steps):
    return sample(keys,np.linspace(0,1,steps+1))


def tube(obj,points,r,c,bind,mat='gold',n=7,steps=None,front=(0,0,1),aspect=1.,roll=0):
    line = path(points,steps) if steps else np.asarray(points,dtype=float)
    tan = unit(np.gradient(line,axis=0))
    axis = np.broadcast_to(front,line.shape).copy().astype(float)
    bad = abs((tan*axis).sum(-1))>.965
    if np.any(bad):
        axis[bad] = (0,1,0)
        if np.any(abs(tan[bad,1])>.99):
            axis[bad] = (1,0,0)
    right = unit(np.cross(tan,axis))
    toward = unit(np.cross(right,tan))
    a = np.linspace(0,TAU,n+1)[None,:]+np.asarray(roll).reshape(-1,1)
    radius = np.asarray(r).reshape(-1,1)
    radial = (sin(a)*radius)[...,None]*right[:,None]+(cos(a)*radius*np.asarray(aspect).reshape(-1,1))[...,None]*toward[:,None]
    p = line[:,None]+radial
    if callable(c):
        c = c(a,np.linspace(0,1,len(line))[:,None])
    return surface(obj,p,c,bind,mat,wrap=True)


def edge(obj,p,r,c,bind,mat='gold',n=6):
    return tube(obj,p,r,c,bind,mat,n=n,front=(0,1,0))


def profile(keys,y):
    k = np.asarray(keys)
    return np.moveaxis(PchipInterpolator(k[:,0],k[:,1:])(y),-1,0)


def loft(obj,keys,c,bind,mat='cloth',n=30,m=None,shape=None):
    """Rows are y, x-radius, z-radius, center z, optional center x."""
    y = np.asarray(keys)[:,0]
    if m:
        y = np.linspace(y[0],y[-1],m+1)
    a = np.linspace(-pi,pi,n+1)[None,:]
    y = y[:,None]
    rx,rz,z,*x = profile(keys,y)
    p = vec((x[0] if x else 0)+rx*sin(a),y,z+rz*cos(a))
    if shape:
        p = shape(p,a,y)
    if callable(c):
        c = c(p,a,y)
    return surface(obj,p,c,bind,mat,wrap=True)


def ribbon(obj,keys,c,bind,mat='ink',steps=14,axis=(0,1,0),flip=False):
    pts = path(keys,steps)
    p = pts[:,None,:3]+pts[:,None,3:4]*np.array(axis)*np.array([-1,1])[None,:,None]
    return surface(obj,p,c,bind,mat,flip=flip)


def rz(a):
    return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])

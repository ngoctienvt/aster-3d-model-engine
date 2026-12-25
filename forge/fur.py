"""Curved guard-hair clumps with continuous normals and a shared root-to-tip coordinate."""
import numpy as np
from shape import mix, path, surface, unit, TAU, sin, cos, smooth


def lock(part, guide, radius, tones, bind='Head', facing=(0,0,1), flat=.47,
         seed=0, density=12, rows=9):
    # Parallel transport avoids flipping a clump as the guide bends past an axis.
    curve=path(guide,rows)
    axis=unit(np.gradient(curve,axis=0))
    front=np.asarray(facing,dtype=float)
    frames=[]
    for tangent in axis:
        front=front-tangent*front.dot(tangent)
        if front.dot(front)<1.e-5:
            fallback=np.eye(3)[np.argmin(abs(tangent))]
            front=fallback-tangent*fallback.dot(tangent)
        front=unit(front)
        frames.append(front)
    n=np.asarray(frames)
    side=unit(np.cross(axis,n))
    t=np.linspace(0,1,rows+1)[:,None]
    u=np.linspace(0,1,density+1)[None,:]
    a=TAU*u+.25*sin(seed*3.67+3.1*t)
    # Uneven contours make a wedge with a ridge and a narrow hooked tip.
    angle=a+.13*sin(3*a+seed)
    width=radius*(.02+(.52+.62*smooth(t/.41))*(1.-t**1.87)**1.28)
    ridge=.8+.21*cos(3*a+.91*t)+.081*sin(5*a+.47*seed)
    lateral=width*(sin(angle)+.071*cos(4*a)+.33*sin(seed*6.51)*t)
    normal=width*flat*cos(angle)*ridge
    p=curve[:,None,:]+side[:,None,:]*lateral[...,None]+n[:,None,:]*normal[...,None]
    value=.14+.76*smooth((t+.03)/.96)+.13*cos(angle)+.061*sin(4*a+3*t)
    c=mix(tones[0],tones[1],np.clip(value,0.,1.))
    surface(part,p,c,bind,'fur',wrap=True)


def fan(part, start, mid, tip, radius, colors, front, bind='Head', seed=0):
    # A main lobe and irregular smaller locks follow one design guide.
    a,b,c=map(np.asarray,(start,mid,tip))
    span=unit(np.cross(c-a,front))
    n=unit(np.array(front,dtype=float))
    lock(part,[a,b,c],radius,colors,bind,front,.72,seed)
    for j,s in enumerate([-1,1]):
        extent=radius*(.81+.18*sin(seed*1.9+j))
        end=b+(c-b)*(.71+.34*cos(seed*3.+j*2.71))
        lock(part,[a+span*s*extent*.24,b+span*s*extent*.84+n*radius*.22,
                   end+span*s*extent*.83+n*radius*.08],
             .44*radius,colors,bind,front,.69,seed+j+1,8,7)

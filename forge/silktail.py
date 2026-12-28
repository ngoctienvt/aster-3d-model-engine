"""High tied hair with opaque foundations and crossed, strand-masked ribbons."""
import numpy as np
from shape import grid, sin, cos, pi, vec, surface, path, unit, smooth, mix
from rig import HAIR
from tresses import lock


def ribbon(o,keys,width,axis,bind='Head',m=24):
    guide=path(keys,m)
    tangent=unit(np.gradient(guide,axis=0))
    front=unit(np.cross(axis,tangent))
    side=unit(np.cross(tangent,front))
    u,t=grid(4,m)
    spread=(u-.5)*width*(1-.91*t**4)
    p=guide[:,None]+side[:,None]*spread[...,None]
    p+=front[:,None]*(.068*width*sin(pi*u))[...,None]
    surface(o,p,mix('392821','211815',t),bind,'cards',vec(u,t))


def hairline(a):
    # Sweep the side hair above the helix before descending into the nape.
    return np.interp(abs(a),[0,.39,.74,1.02,1.21,1.46,1.72,1.84,2.,2.29,pi],
                     [1.24,1.26,1.41,1.71,1.83,1.75,1.75,1.93,2.28,2.43,2.47])


def hair(o):
    rng=np.random.default_rng(49)
    u,t=grid(104,42)
    a=(u-.5)*2*pi
    angle=.001+(1-t)*(hairline(a))
    angle+=.023*cos(a*8)*smooth(cos(a))*(1-t)**3
    p=vec(8.55*sin(a)*sin(angle),162.15+11.91*cos(angle),-.48+10.44*cos(a)*sin(angle))
    surface(o,p,'30272a','Head','fibres',vec(5*a,t),wrap=True)
    for s in (-1,1):
        for i in range(34):
            a=.014+3.12*i/33
            angle=hairline(a)-.042
            axis=(cos(a),0,-s*sin(a))
            keys=[]
            for k in np.linspace(0,1,12):
                theta=angle*(1-k)**1.46
                x=s*(8.69*sin(a)*sin(theta)+1.82*sin(pi*k)*cos(a*.39))
                y=162.19+12.16*cos(theta)+.52*sin(k*3)
                z=-.43+10.92*cos(a)*sin(theta)-8*k*k
                keys.append((x,y,z,.72,.195))
            lock(o,keys,axis,m=23,n=7,shade=.08*cos(i))
            ribbon(o,[(x*1.025,y+.16,z*1.021) for x,y,z,_,_ in keys],1.58,axis)
        for i in range(21):
            k=i/20
            guide=[(s*(.04+.56*k),166.46+1.52*k,9.51),(s*(2.12+1.33*k),167.18+1.43*k+.08*sin(i),10.68-1.24*k),
                   (s*(5.1+1.41*k),163.46+2.61*k,8.64-k+.11*cos(i)),(s*(6.18+1.21*k),158.2+k,5.41-k),
                   (s*(6.4+.74*k),151.13+3*k,3.46)]
            if i%7==0:
                lock(o,[(*p,.61,.239) for p in guide[:-1]]+[(*guide[-1],.02,.01)],
                     (.7,0,-s*.5),m=24,n=7)
            ribbon(o,guide,1.11,(.7,0,-s*.5))
        for i in range(14):
            k=rng.uniform()
            ribbon(o,[(s*2.7,166.71,10.39),(s*(4.42+.78*k),163.1,9.37),
                      (s*(5.32+1.01*k),159,7.28),(s*(6.4+1.42*k),155.4,5.86),
                      (s*(6.32+.98*k),148+8*rng.uniform(),6.12)],.28,(.86,0,-s*.4))
        # Small groups arch from the part, with uneven ends at the temples.
        for i in range(15):
            k=rng.uniform()
            guide=[(s*(.12+.39*k),166.55,9.67),(s*(1.22+1.66*k),166.53+1.95*k,10.65),
                   (s*(3.12+1.4*k),165.13+1.82*k,10.01),
                   (s*(4.22+1.61*k),162.57+1.47*k,8.76),
                   (s*(5.46+1.1*k),158.2+4*rng.uniform(),7.33)]
            if i<5:
                lock(o,[(*pt,.036,.028) for pt in guide[:-1]]+[(*guide[-1],.012,.01)],
                     (1,0,-s*.4),m=18,n=5)
            ribbon(o,guide,.17,(1,0,-s*.4),m=18)
    for i in range(29):
        a=i*2.4
        x,z=sin(a),cos(a)
        keys=[(0,171,-6),(2*x,176,-8+2*z),(3*x-1,179,-14+3*z),
              (4*x-3,173,-18+4*z),(5*x-6,159,-19+4*z),(5*x-13,146,-20+5*z),
              (6*x-22,137+x*4,-20+5*z),(4*x-27,124+6*z,-16+6*z),
              (4*x-25+3*z,113+9*z+4*x,-13+5*z)]
        if i<13:
            lock(o,[(*pt,1.71,.97) for pt in keys[:-1]]+[(*keys[-1],.02,.01)],
                 (1,0,.27),HAIR,m=34,n=9,shade=.09*z)
        for side in [-1,1]:
            ribbon(o,[(a+x*1.46,b+side*.64,c+z*1.44) for a,b,c in keys],
                   2.14,(1,0,.74*side),HAIR,32)
    o.surfaces['fibres'].extend(o.surfaces.pop('hair'))


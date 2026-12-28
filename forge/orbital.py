"""Curved eye aperture, tear line, movable upper lid and tapered brow fibres."""
import numpy as np
from shape import grid, surface, vec, sin, cos, pi, mix, smooth
from lian import depth

MOVING = ('cornea','lid','fringe','tear')


def bounds(x):
    t=np.clip((abs(x)-1.56)/3.23,0,1)
    arch=sin(pi*t)**.77
    bottom=159.24+.298*t-.345*arch
    return bottom,bottom+.962*arch*(1.06-.14*t)


def blink(p,layer):
    x,y,z=(100*p).T
    low,high=bounds(x)
    shift=np.zeros_like(x)
    if layer=='lid':
        shift=(low-high)*smooth((high+.59-y)/.59)
    elif layer=='fringe':
        shift=low-high
    elif layer=='cornea':
        shift=low-y
    closed=y+shift
    target=depth(x,closed)+(.012 if layer=='cornea' else z-depth(x,y))
    return vec(shift,target-z)*.01


def eye(o,s):
    u,v=grid(48,18)
    x=s*(1.56+3.23*u)
    low,high=bounds(x)
    y=low+(high-low)*v
    # Corneal dome, sclera and canthi share a continuous aperture.
    arch=sin(pi*u)
    dome=.113*arch+.138*sin(v*pi)*arch
    z=depth(x,y)+.037+dome
    uv=vec(.5+(x-s*3.102)/1.342,.5-(y-159.56)/1.324)
    c=mix('f6e5dd','b3635b',.89*smooth((.153-u)/.153))
    c=mix(c,'703e35',.74*v**3+.27*(1-arch)+.27*(1-v)**6)
    surface(o,vec(x,y,z),c,'Head','cornea',uv,flip=s<0)
    for upper in (False,True):
        u,v=grid(46,9)
        x=s*(1.56+3.23*u)
        lo,hi=bounds(x)
        arch=sin(pi*u)**.62
        y=hi+.565*v if upper else lo-.316*v*arch
        z=depth(x,y)+.011+arch*(.152*(1-v)**1.55+.043*sin(v*pi))
        if not upper:
            z-=.048*v**2
        if upper:
            c=mix('4c2119','ce997e',smooth(v*1.9))
            c=mix(c,'844d39',.52*np.exp(-((v-.68)/.17)**2)*arch)
            surface(o,vec(x,y,z),c,'Head','lid',flip=s<0)
        else:
            c=mix('a56156','bd8069',smooth(v*1.62))
            surface(o,vec(x,y,z),c,'Head','tear',flip=s>0)
    u,v=grid(45,3)
    x=s*(1.56+3.29*u)
    y=bounds(x)[1]+(v-.23)*(.019+.136*sin(pi*.846*u)**.94)
    z=depth(x,y)+.066+.169*sin(pi*u)**.64
    surface(o,vec(x,y,z),'351e19','Head','fringe',flip=s<0)
    u,v=grid(2,6)
    for j in range(42):
        k=(j+1)/44
        x=s*(1.62+3.08*k+.284*v*v*k+(u-.5)*.044*(1-.97*v))
        y=bounds(x)[1]+.026+(.082+.254*k+.045*sin(39*k))*v
        z=depth(x,y)+.072+.162*sin(pi*k)**.61+.171*v
        surface(o,vec(x,y,z),'2c1916','Head','fringe',flip=s<0)
    for j in range(17):
        k=.09+.049*j
        x=s*(1.56+3.23*k+.088*v*k+(u-.5)*.041*(1-.95*v))
        y=bounds(x)[0]-(.073+.13*k+.045*cos(24*k))*v
        z=depth(x,y)+.051+.165*sin(pi*k)**.62+.08*v
        surface(o,vec(x,y,z),'714337','Head','tear',flip=s>0)
    # Each brow strand follows the curved skin and tapers at the outer tip.
    rng=np.random.default_rng(220+s)
    u,v=grid(46,5)
    x=s*(1.18+4.43*u)
    y=160.9+.506*sin(u*2.54)+(.519-.261*u)*(v-.5)*sin(pi*u)**.47
    c=mix('402e27','ab7360',.38*abs(2*v-1)+.24*(1-u))
    surface(o,vec(x,y,depth(x,y)+.017),c,'Head','brow',flip=s<0)
    u,v=grid(7,1)
    for k in rng.uniform(0,1,175):
        t=k+(.04+.116*k)*u
        x=s*(1.14+3.74*t)
        spread=.18*sin(pi*(.074+.85*k))**.55
        y=160.92+.472*sin(t*2.21)+.151*u*(1-1.36*k)+rng.uniform(-spread,spread)+.041*(1-k)
        y+=(v-.5)*(.006+.026*sin(u*pi))
        z=depth(x,y)+rng.uniform(.028,.054)
        surface(o,vec(x,y,z),mix('291b19','694d3b',rng.random()),'Head','brow',flip=s<0)

"""Waist harness, pleated skirt and open, separately skinned coat train."""
import numpy as np
from shape import vec, grid, mix, smooth, profile, tube, oval, surface, path, sin, cos, pi, exp, clip, TAU, SIDES
from rig import CORE,weights,NAMES
from palette import BLACK,NAVY,BLUE,TEAL,BRASS,GOLD,PEARL,MIST,LIGHT,GEM
from ornament import rosette,stone,star
from jacket import fit

def hem_weights(p):
    # Blend the two thighs across the middle, fading back to the belt at the waist.
    j,w = weights(p,CORE)
    j[:,2:] = [NAMES.index('ThighL'),NAMES.index('ThighR')]
    f = smooth((98-p[:,1])/16)*.88
    k = smooth(p[:,0]/14+.5)
    w[:,:2] *= (1-f[:,None])
    w[:,2:] = vec(k*f,(1-k)*f)
    return j,w


SKIRT = [(58,29.81,21.1,-1.68),(70,26,17.6,-1.11),(80,22.62,14,-.76),(90,19.47,12.14,-.21),
         (95,17.94,11.66,-.11),(102,15.92,10.72,-.03),(108,13.31,9.93,.14)]

def pleat(a,y,offset=0):
    a,y = np.broadcast_arrays(a,y)
    rx,rz,z = profile(SKIRT,y)
    w = smooth((100-y)/35)
    f = (1.05*cos(16*a)+.33*sin(32*a))*w+offset
    return vec((rx+f)*sin(a),y,(rz+f)*cos(a)+z)


def skirt(obj,scarlet=False):
    u,v = grid(112,12)
    a = (u-.5)*TAU
    hem = 69+3.86*cos(a)+.91*cos(16*a)+(3.6 if scarlet else 0)
    y = hem+(103-hem)*v
    p = pleat(a,y)
    shade = clip(.46+.27*cos(16*a)+.12*sin(32*a)+.24*(1-v),0,1)
    surface(obj,p,mix('341c3e' if scarlet else BLACK,'912d4a' if scarlet else BLUE,shade),
            hem_weights,'cloth',wrap=True)
    for i,c in [(0,GOLD),(1.98,PEARL),(2.74,GOLD)]:
        tube(obj,pleat(a[0],hem[0]+i,.12),.094 if i!=1.98 else .23,c,hem_weights,'gold',5,front=(0,1,0))
    for s in SIDES:
        u,v = grid(24,12)
        b = s*(.28+.23*(1-v)+u*1.21)
        edge = 75.86-6.14*(1.-abs(2*u-1))+1.6*u
        y = edge+(102.1-edge)*v
        q = pleat(b,y,.58)
        c = mix('772246' if scarlet else NAVY,'f1915c' if scarlet else TEAL,
                (.73+.2*cos(b*14))*smooth(1.02-v*1.4))
        surface(obj,q,c,hem_weights,'cloth',flip=s<0)
        for line in [q[0],q[:,0],q[:,-1]]:
            tube(obj,line,.16,GOLD,hem_weights,'gold',6,front=(0,0,1))
        tube(obj,pleat(b[0],edge[0]+1.51,.73),.088,LIGHT,hem_weights,'gold',6)
        mid = pleat(s*1.1,76.53,.87)
        star(obj,mid,3.27,hem_weights,(s*.89,.1,.61))
        stone(obj,mid+np.array([s*.25,0,.22]),(.68,1.24,.52),hem_weights,(s*.93,0,.56),sides=4)
    if not scarlet:
        u,v = grid(20,10)
        a = (u-.5)*(.53+.42*(1-v))
        floor = 68.9+10.5*abs(u-.5)
        y = floor+(101-floor)*v
        p = pleat(a,y,1.13)
        surface(obj,p,mix(MIST,PEARL,.79+.17*cos(16*a)-.27*v),hem_weights,'cloth')
        tube(obj,p[0],.177,GOLD,hem_weights,'gold',6)
        for s in SIDES:
            y = np.linspace(71,97,28)
            a = s*np.interp(y,[71,76,81,86,96],[.03,.23,.16,.24,.05])
            tube(obj,pleat(a,y,1.21),.119,BRASS,hem_weights,'gold',6)
        rosette(obj,pleat(0,78,1.62),3.64,hem_weights)


def harness(obj):
    for i in range(2):
        u,v = grid(60,3)
        a = (u-.5)*TAU
        y = (100.48+2.86*v+3.22*sin(a-.04)) if i else 103.01+5.26*v
        p = fit(a,y,2.18+.37*i)
        c = mix('392037','8b4c43',.24+.31*i+.18*sin(6*a))
        surface(obj,p,c,CORE,'cloth',wrap=True)
        for line in [p[0],p[-1]]:
            tube(obj,line,.157 if not i else .102,GOLD,CORE,'gold',6,front=(0,1,0))
        a = np.arange(-pi,pi,.33)
        y = np.full_like(a,105.55) if not i else 101.91+3.22*sin(a-.04)
        for center in fit(a,y,2.28+.36*i):
            oval(obj,center,[.27,.26,.26],GOLD,CORE,'gold',6,4)
    rosette(obj,[0,104.63,11.92],4.53,CORE)
    for s in SIDES:
        center = fit(s*1.21,101.5,3.13)
        rosette(obj,center,2.33,CORE,(s*.84,0,.59))
        for i in range(2):
            t = np.linspace(0,1,28)
            a = s*(.074+t*1.14)
            y = 103.7-t*2.17-sin(pi*t)*(4.5+i*1.82)
            line = fit(a,y,3.42+i*.53)
            tube(obj,line,.112,GOLD,CORE,'gold',5)
            if i:
                for b in line[2:-1:3]:
                    oval(obj,b,[.249,.26,.25],LIGHT,CORE,'gold',6,5)


def train(obj):
    for s in SIDES:
        side = 'L' if s==1 else 'R'
        bind = [(54,'Hem'+side),(78,'Tail'+side),(88,'Tail'+side),(102,'Hips')]
        def sheet(u,v,lift=0):
            a = .83+u*2.37+.47*(1-v)+.052*sin(8*u+v*4)
            y = 102*v+(1-v)*(33.6+4*s+27*(1-u)**3+12*abs(2*u-1)+8*sin(2*pi*u+.43))
            t = (102-y)/67
            r = 2.21*t*cos(18*u-2*t)+lift
            width = 16.38+31.23*t-7.2*t*t+r
            depth = 13.34+20.61*t+r
            z = depth*cos(a)-14*t
            return vec(s*(width*sin(a)+3*t),y,z)
        u,v = grid(34,19)
        q = sheet(u,v)
        c = mix(NAVY,TEAL,clip((1-v)*.95+.116*cos(18*u-2+2*v),0,1))
        c = mix(c,BLACK,.47*smooth((v-.69)/.31)+.12*smooth(sin(u*27)))
        surface(obj,q,c,bind,'cloth',flip=s<0)
        for line in [q[0],q[:,0],q[:,-1]]:
            tube(obj,line,.191,GOLD,bind,'gold',6)
        for offset,thick in [(.047,.19),(.072,.093)]:
            tube(obj,sheet(u[0],np.full_like(u[0],offset),.16),thick,LIGHT,bind,'gold',6)
            tube(obj,sheet(np.full_like(v[:,0],offset),v[:,0],.17),thick,GOLD,bind,'gold',6)
        for i in range(6):
            a = i*.158+.112
            p0 = sheet(a,.152,.19)
            normal = (s*sin(a*2.37+1.27),.24,cos(a*2.37+1.27))
            star(obj,p0,3.6 if i%2==0 else 2.02,bind,normal,LIGHT)
        for j in (0,.37):
            t = np.linspace(0,1,31)
            a = .146+j+.157*sin(t*7.83)
            v = .23+.57*t
            tube(obj,sheet(a,v,.13),.106,BRASS,bind,'gold',6)

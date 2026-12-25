"""Swept volumes and single-layer cloth sharing a continuous joint parameter."""
import numpy as np
from scipy.interpolate import CubicSpline
from rig import BRUSH, STREAMER, NAMES
from shape import (TAU, SIDES, grid, loft, mix, oval, ramp, surface, tube,
                   vec, unit, smooth, sin, cos, pi, rz)


def joint_weights(prefix,knots,t):
    """Weights follow arc length, so an upturned tip never binds to the root."""
    d=np.linalg.norm(np.diff(knots,axis=0),axis=1)
    s=np.r_[0,np.cumsum(d)]
    k=np.interp(t.ravel(),s/s[-1],np.arange(len(knots)))
    i=np.minimum(k.astype(int),len(knots)-2)
    def bind(p):
        if len(p)!=len(k):
            raise ValueError('Bone domain and surface resolution differ')
        j=np.zeros((len(k),4),np.uint8)
        w=np.zeros((len(k),4),np.float32)
        j[:,0]=NAMES.index(prefix+'0')+i
        j[:,1]=j[:,0]+1
        w[:,1]=k-i
        w[:,0]=1-w[:,1]
        return j,w
    return bind


def transport(knots,t):
    # Rotation-minimizing frames. Avoid a half-turn where the tangent crosses an axis.
    d=np.linalg.norm(np.diff(knots,axis=0),axis=1)
    s=np.r_[0,np.cumsum(d)]
    curve=CubicSpline(s/s[-1],knots,bc_type='natural')
    line=curve(t)
    axis=unit(curve(t,1))
    lateral=[]
    v=np.array([1.,0.,0.])
    for tangent in axis:
        v=unit(v-tangent*np.dot(v,tangent))
        lateral.append(v)
    lateral=np.asarray(lateral)
    return line,lateral,np.cross(axis,lateral)


def brush(o):
    u,t=grid(38,48)
    a=TAU*u
    center,right,up=transport(BRUSH,t[:,0])
    radial=right[:,None]*cos(a)[...,None]+up[:,None]*sin(a)[...,None]
    radius=ramp(t,(0,2.4),(.19,4.7),(.43,7.3),(.64,8.1),(.82,6.2),(.94,3.3),(1,.04))
    furrow=sin(a*9+t*4)+.42*sin(a*13-t*6)
    radius*=1+.038*furrow
    base=mix('505376','eee5d9',smooth(t*2.5))
    ice=mix('c4d0df','fff9e7',smooth(.6+.38*cos(a)+.09*furrow))
    tint=mix(base,ice,smooth((t-.19)*4))
    pattern=t+.022*sin(a*5+2*t)+.012*cos(a*9)
    tint=mix(tint,'6880a5',.87*smooth((pattern-.60)*75)*smooth((.713-pattern)*64))
    tint=mix(tint,'35436b',smooth((pattern-.752)*90)*smooth((.79-pattern)*140))
    tint*=np.clip(.965+.052*furrow,.85,1.05)[...,None]
    p=center[:,None]+radial*radius[...,None]
    surface(o,p,tint,joint_weights('Brush',BRUSH,t),'fur',wrap=True)
    # Thin tapered tufts follow the same bone weights as the underlying volume.
    for k in range(17):
        i=8+(k*7)%26
        j=round((k*.381966%1)*38)
        ix=np.arange(i,i+9)
        v=np.linspace(0,1,len(ix))
        axis=radial[ix,j]
        strand=p[ix,j]+axis*(-.69+1.82*v**1.6)[:,None]
        strand+=right[ix]*(.47*sin(v*3.4+k))[:,None]
        n=7
        follow=np.repeat(t[ix,j],n+1)
        tone=tint[ix,j][:,None,:]*(.95+.08*v)[:,None,None]
        tube(o,strand,.025+1.26*(1-v**1.5),tone,joint_weights('Brush',BRUSH,follow),
             'fur',n=n,front=axis,aspect=.62)


def collar(o):
    def detail(p,a,y):
        p[:,:,1]+=np.sin(2.3*a+y*.55)*.42-1.44*np.cos(a)
        return p
    loft(o,[(137,11.61,11.21,1.22),(139.93,15.28,13.36,1.12),(143,13.45,11.16,.48),
            (145.4,11.86,10.16,.28),(147.8,9.,7.,0.),(148.1,5.2,4.8,0.)],
         lambda p,a,y:mix('751d36','dc4939',.4+.34*cos(y*1.9+a*1.8)+.21*cos(a)),
         'Chest','silk',n=64,m=20,shape=detail)
    for j in range(3):
        a=np.linspace(-pi,pi,68)
        y=140.23+2.28*j+(.9-.12*j)*sin(2*a+.75*j)-2.1*cos(a)
        track=vec((15.39-1.28*j)*sin(a),y,(13.17-1.31*j)*cos(a)+.76)
        tube(o,track,.67-j*.08,['94233a','cf3535','ec633e'][j],'Chest','silk',n=8,front=(0,1,0))
    oval(o,(-9,144,-5),(5.,4.1,4.7),'ca3538','Chest','silk',rot=rz(.55))
    oval(o,(6.9,141.5,12.49),(2.75,2.75,.92),'e9ac59','Chest','gold',n=24)
    oval(o,(6.9,141.5,13.36),(1.87,1.87,.72),'30274a','Chest','ink')
    for s in SIDES:
        tube(o,[(6.9,139.99,14.12),(6.9+1.2*s,141.56,14.08),(6.9,143.,14.15)],.2,
             'ffe9a3','Chest',steps=5,n=6)


def scarf(o):
    collar(o)
    u,t=grid(18,42)
    q=u*2-1
    center,_,_=transport(STREAMER,t[:,0])
    # Bias towards the camera-facing plane for a legible streaming silhouette.
    tangent=unit(np.gradient(center,axis=0))
    span=unit(np.cross(tangent,[0.,0.,-1.]))
    normal=np.cross(span,tangent)
    width=ramp(t,(0,1.5),(.16,5.5),(.62,6.7),(.92,8.),(1.,7.2))
    fold=(.84*np.sin(5*q+4*t)+.48*np.cos(8*q-7*t)+1.4*q*np.sin(t*8))
    notch=(1-np.abs(q))*smooth((t-.84)/.16)*6.5
    p=center[:,None]+span[:,None]*(width*q)[...,None]+normal[:,None]*fold[...,None]-tangent[:,None]*notch[...,None]
    tint=mix('821637','fa5733',.55+.17*q+.23*sin(6*q+4*t))
    tint=mix(tint,'ffd075',smooth((np.abs(q)-.865)*18))
    tint=mix(tint,'f5aa4c',smooth((t-.85)*118)*smooth((.89-t)*118))
    surface(o,p,tint,joint_weights('Silk',STREAMER,t),'silk')
    for j in [0,-1]:
        tube(o,p[:,j],.095,'ffc268',joint_weights('Silk',STREAMER,np.repeat(t[:,j],6)),'gold',n=5)

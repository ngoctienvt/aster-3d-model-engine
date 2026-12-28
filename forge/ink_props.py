"""Sheathed sword on a chest strap, the drawn blade, and the wine gourd."""
import numpy as np
from shape import TAU, pi, sin, cos, exp, clip, vec, grid, mix, smooth, surface, unit, path, tube, normals
CORE = 'Chest'
from ink_hair import strip, RIBBON, RIBBON_DEEP
from ink_robe import on_body, fit, around, LEATHER, INK, INK_LIGHT, GOLD, GOLD_DEEP, coat_line, hang

BRONZE = '8f8168'
BRONZE_DARK = '55493a'
GOURD = 'b06a33'
GOURD_DARK = '6d3d1a'
CORD = RIBBON
PLAIN = 25.

def CORE_HIP(p):
    """The gourd rides rigidly on the coat panel it rests against."""
    j,w = hang(np.array([[-16.,92.,13.]]))
    return np.repeat(j,len(p),0),np.repeat(w,len(p),0)



def sweep(obj,origin,axis,side,keys,c,bind,mat='ink-prop',n=20,power=2.,m=None,art=None):
    """Loft along an axis. Keys: distance, half width, half depth. Higher power gives a boxier section."""
    k = np.array(keys,float)
    d = np.linspace(k[0,0],k[-1,0],m) if m else k[:,0]
    if m:
        from scipy.interpolate import PchipInterpolator
        w,h = PchipInterpolator(k[:,0],k[:,1:])(d).T
    else:
        w,h = k[:,1],k[:,2]
    a = np.linspace(0,TAU,n+1)
    sx = np.sign(sin(a))*abs(sin(a))**(2/power); cx = np.sign(cos(a))*abs(cos(a))**(2/power)
    front = unit(np.cross(axis,side))
    p = origin+d[:,None,None]*axis+(w[:,None]*sx)[...,None]*side+(h[:,None]*cx)[...,None]*front
    # Orientation must stay outward whatever the hand of the axes.
    q = p.mean(1,keepdims=True); nn = normals(p,True)
    flip = float(((p-q)*nn).sum())<0
    col = c(d[:,None],a[None,:]) if callable(c) else c
    uv = vec(PLAIN+np.broadcast_to(a/TAU*.4,p.shape[:2]),np.broadcast_to(d[:,None]/20,p.shape[:2]))
    if art is not None:          # Carved fitting, projected from the front and mirrored on the back.
        along = (d-d[0])/(d[-1]-d[0])
        uv = metal_uv(art,.5+.485*np.broadcast_to(sx,p.shape[:2]),.02+.96*np.broadcast_to(1-along[:,None],p.shape[:2]))
    surface(obj,p,col,bind,mat,uv,wrap=True,flip=flip)
    return p


def metal_uv(i,u,v):
    """Cell of the carved-metal sheet: 0 guard, 1 pommel, 2 throat, 3 chape, 4 buckle, 5 medallion."""
    return vec(10+(i%3+u)/3,(i//3+v)/2)


def plate(obj,i,centre,right,up,width,height,thick,bind,rows=9):
    """Modelled fitting: the outline comes from the drawing, the faces swell like cast bronze."""
    from pathlib import Path
    top,low = np.load(Path(__file__).resolve().parents[1]/f'logs/ink-metal-{i}.npy')
    k = np.linspace(.012,.988,len(top)); v = np.linspace(0,1,rows)[:,None]
    y = low+(top-low)*v
    right,up = unit(np.asarray(right,float)),unit(np.asarray(up,float)); front = unit(np.cross(right,up))
    swell = thick*(.35+.65*sin(pi*v)**.5*np.clip(sin(pi*k)*3,0,1))
    for s in (1,-1):
        p = centre+((k-.5)*width)[None,:,None]*right+((.5-y)*height)[...,None]*up+(s*swell)[...,None]*front
        p[0] -= (s*swell[0])[:,None]*front; p[-1] -= (s*swell[-1])[:,None]*front
        surface(obj,p,BRONZE,bind,'ink-prop',metal_uv(i,np.broadcast_to(k,y.shape),np.clip(y,.004,.996)),flip=s<0)


def tassel(obj,top,length,c0,c1,bind,r=.95):
    top = np.asarray(top,float)
    u,v = grid(14,10)
    a = TAU*u
    keys = np.interp(v,[0,.05,.12,.2,.28,1],[.1,.55,.62,.42,.62,1.])*r
    keys = keys*(1+.12*sin(7*a)*smooth((v-.25)*3))
    p = top+vec(keys*sin(a),-length*v,keys*cos(a))
    surface(obj,p,mix(c0,c1,smooth(v)*.8+.15*sin(7*a)),bind,'ink-cloth',np.full((*p.shape[:2],2),PLAIN),wrap=True,flip=True)


def hilt(obj,o,axis,side,bind,s=1.):
    """Wrapped grip, winged guard and disc pommel. `o` is the mouth of the scabbard."""
    grip = lambda d,a: mix('1f2c29','43605a',.5+.5*np.sign(sin(d*2.6+a))*.8)
    sweep(obj,o,axis,side,[(.9*s,1.05*s,.72*s),(4*s,1.12*s,.8*s),(9*s,1.0*s,.72*s),(14.2*s,1.12*s,.8*s)],grip,bind,m=30,n=18)
    sweep(obj,o,axis,side,[(-.7*s,1.5*s,1.1*s),(-.4*s,1.75*s,1.3*s),(1.*s,1.7*s,1.25*s),(1.4*s,1.3*s,1.*s)],GOLD_DEEP,bind,n=20,power=2.6)
    plate(obj,0,o+axis*.5*s,side,axis,10.6*s,4.9*s,1.25*s,bind)
    sweep(obj,o,axis,side,[(13.2*s,1.2*s,.95*s),(13.5*s,1.45*s,1.1*s),(14.4*s,1.45*s,1.1*s),(14.7*s,1.2*s,.95*s)],GOLD,bind,n=18)
    plate(obj,1,o+axis*16.4*s,side,axis,4.3*s,5.3*s,1.7*s,bind)


def scabbard(obj,sheathed=True):
    axis = unit(np.array([-.52,.85,-.03])); side = unit(np.cross(axis,[0,0,1.]))
    o = np.array([-14.6,143.6,-14.2])
    wood = lambda d,a: mix('241d20','453437',clip(.35+.35*cos(2*a)+.12*sin(d*1.7),0,1))
    sweep(obj,o,axis,side,[(-72.5,1.75,.85),(-60,1.95,1.),(-30,2.1,1.1),(-1,2.2,1.2)],wood,CORE,m=46,n=20,power=2.8)
    metal = lambda d,a:mix(GOLD_DEEP,GOLD,clip(.4+.5*abs(cos(a))+.1*sin(d*4),0,1))
    for lo,hi,e,art in [(-8.4,-.6,.3,2),(-28.4,-24.8,.26,None),(-77.5,-65.5,.32,3)]:
        end = [(lo,.4,.3),(lo+1.4,1.75+e,.8+e)] if lo<-70 else [(lo,1.9+e,.95+e),(lo+.4,2.1+e,1.1+e)]
        sweep(obj,o,axis,side,end+[(hi-.4,2.1+e,1.12+e),(hi,2.0+e,1.05+e)],metal,CORE,n=22,power=2.8,art=art)
    if sheathed:
        hilt(obj,o,axis,side,CORE)
        pommel = o+axis*17.2
        cord = pommel+np.array([-1.4,-1.8,.5])
        tube(obj,[pommel,pommel+[-1.3,-.2,.3],cord],.17,RIBBON,CORE,'ink-cloth',6,steps=10)
        tassel(obj,cord,12.5,RIBBON,RIBBON_DEEP,CORE)
    # Strap: over her right shoulder, across the chest, under the left arm and back to the scabbard.
    front = on_body(np.array([-9.0,-5.2,-.6,4.2,8.6]),np.array([140,133.2,127,120.6,116.2]),3.7)
    pts = np.vstack([[-9.4,141.6,-10.6],[-11.2,146.0,-3.0],[-10.9,145.7,2.6],front,fit(np.array([1.35,1.9]),np.array([115.6,115.8]),4.0),[8.2,115.5,-13.9]])
    out = lambda q,_: unit(around(q)+smooth((q[:,1]-139)/5)[:,None]*np.array([0,1.2,0]))
    strip(obj,pts,1.35,out,CORE,LEATHER,LEATHER,m=84,thick=.4,cut=0,bulge=.1,mat='ink-prop')
    # Carved buckle on the chest, set flat on the strap.
    c = on_body(np.array(-3.6),np.array(131.4),4.35); n = unit(around(c[None]))[0]
    run = on_body(np.array(-1.6),np.array(128.5),4.35)-c; run = unit(run-n*(run@n))
    plate(obj,4,c,np.cross(-run,n),-run,4.5,4.3,.42,CORE)


def jian(obj):
    """Drawn sword, authored along +Y in the grip frame shared by every one-handed weapon."""
    from weapons import mount
    axis,side = np.array([0,1.,0]),np.array([1.,0,0]); o = np.array([0,7.6,0])
    hilt(obj,o,-axis,side,'WristR',.92)
    blade = lambda d,a: mix('7d878a','e4e9e6',clip(.35+.6*(sin(a)*cos(a)>0)+.1*sin(d*.4),0,1))
    sweep(obj,o,axis,side,[(.2,1.55,.42),(6,1.5,.4),(58,1.22,.3),(68,1.02,.24),(75,.03,.02)],blade,'WristR',m=48,n=16,power=1.2)
    mount(obj)


def gourd(obj):
    """Two-chambered gourd at her right hip, red cord and tassel."""
    y0 = 90.; a = -.66
    base = coat_line(np.array(a),np.array(y0),0)
    out = unit(base*np.array([1,0,1]))
    axis = unit(np.array([.2,.97,.1])); side = unit(np.cross(axis,out))
    o = base+out*6.0+np.array([-1.5,-6.5,0])
    k = [(0,.05),(.3,2.2),(1.6,4.5),(4.2,6.2),(7.0,6.35),(9.6,5.2),(11.5,3.3),(12.7,2.55),(14,3.0),(15.8,3.65),(17.6,3.3),(19.2,1.9),(20.2,1.05),(21.6,.85),(22.0,1.0)]
    leaf = lambda d,a_: mix(GOURD_DARK,GOURD,clip(.3+.55*smooth(d/16)+.25*cos(a_-2.6)+.05*sin(9*d),0,1))
    p = sweep(obj,o,axis,side,[(d,r,r) for d,r in k],leaf,CORE_HIP,m=60,n=36)
    sweep(obj,o,axis,side,[(21.4,1.0,1.0),(21.7,1.25,1.25),(23.2,1.15,1.15),(23.7,.8,.8),(23.9,.05,.05)],GOURD_DARK,CORE_HIP,n=18)
    ring = o+axis*12.7
    front = unit(np.cross(axis,side))
    th = np.linspace(0,TAU,37)
    for h,r in [(-.35,2.95),(.35,2.95)]:
        tube(obj,ring+axis*h+(sin(th)*r)[:,None]*side+(cos(th)*r)[:,None]*front,.36,CORD,CORE_HIP,'ink-cloth',7)
    knot = ring+out*3.1+np.array([1.6,0,.6])
    tube(obj,[ring+out*2.7,ring+out*4.2+[0,9,-1.5],base+out*2.6+[1.0,18.5,0]],.34,CORD,CORE_HIP,'ink-cloth',7,steps=18)
    tube(obj,[knot,knot+out*.9+[1.4,-3,.4],knot+out*.9+[1.6,-6.5,.5]],.3,CORD,CORE_HIP,'ink-cloth',7,steps=12)
    tassel(obj,knot+out*.9+np.array([1.6,-6.2,.5]),11,CORD,RIBBON_DEEP,CORE_HIP,.9)



"""Hair as a few carved masses with brush-like points: combed cap, swept forelock, high ponytail."""
import numpy as np
from scipy.spatial import cKDTree
from shape import SIDES, TAU, pi, sin, cos, exp, vec, grid, mix, smooth, surface, unit, path, clip, rz
from rig import NAMES
from ink_head import skull, hairline

DARK = '33262a'
LIGHT = '5d4544'
RIBBON = '2f938c'
RIBBON_DEEP = '1a6464'
TIE = np.array([0,172.9,-7.7])
AXIS = unit(np.array([0,.86,-.51]))
HUB = np.array([0,161.5,.2])

_a,_y = np.meshgrid(np.linspace(-pi,pi,140),np.linspace(150,173.3,110))
_p = skull(_a,_y).reshape(-1,3)-HUB
_tree = cKDTree(unit(_p))


def on_skull(d,gap):
    """Point on the skull along a direction from its centre, raised by `gap`."""
    d = unit(np.asarray(d,float))
    dist,i = _tree.query(d,k=8)
    w = 1/(dist+.004)
    r = (np.linalg.norm(_p,axis=1)[i]*w).sum(-1)/w.sum(-1)
    return HUB+d*(r+gap)[...,None]


def sway(p):
    """The long tail trails the head through the Mane joint, starting gently under the tie."""
    k = .42*smooth((168-p[:,1])/34)
    j = np.zeros((len(p),4),np.uint8); w = np.zeros((len(p),4),np.float32)
    j[:,0],j[:,1] = NAMES.index('Head'),NAMES.index('Mane')
    w[:,0],w[:,1] = 1-k,k
    return j,w


def leaf(t,peak=.34,root=.55,tip=1.35):
    """Width of a carved lock: full near the root, a long point at the end."""
    return np.where(t<peak,root+(1-root)*smooth(t/peak),np.clip(1-(np.maximum(t-peak,0)/(1-peak))**tip,0,1)**.82)


def lock(obj,pts,width,thick,out,bind='Head',tone=0.,m=34,n=14,w=None,twist=0.,mat='ink-hair',dark=DARK,light=LIGHT,ridge=.34):
    """Closed lens section with a soft off-centre ridge, so each mass shows two painted planes."""
    line = path(np.asarray(pts,float),m)
    t = np.linspace(0,1,m+1)
    tan = unit(np.gradient(line,axis=0))
    o = np.asarray(out(line,t) if callable(out) else np.broadcast_to(out,line.shape),float)
    o = unit(o-(o*tan).sum(-1,keepdims=True)*tan)
    side = unit(np.cross(o,tan))
    if twist:
        k = np.asarray(twist)*t
        o,side = o*cos(k)[:,None]+side*sin(k)[:,None], side*cos(k)[:,None]-o*sin(k)[:,None]
    span = (leaf(t) if w is None else w(t))*width
    a = np.linspace(0,TAU,n+1)
    x = -cos(a)
    lens = np.where(sin(a)>=0,(1-abs(x-ridge*0.6)**1.25/np.where(x>ridge*.6,1-ridge*.6,1+ridge*.6)**1.25),-.42*(1-x*x))
    lens = np.where(abs(x)>.999,0,lens)
    h = thick*np.minimum(1,span/width*1.25+.02)
    p = line[:,None]+side[:,None]*(x[None,:]*span[:,None])[...,None]+o[:,None]*(lens[None,:]*h[:,None])[...,None]
    c = mix(dark,light,clip(.2+tone+.32*(x[None,:]<ridge*.6)*(sin(a)[None,:]>0)+.12*sin(5*t)[:,None],0,1))
    return surface(obj,p,c,bind,mat,vec(np.broadcast_to(a/TAU,p.shape[:2]),np.broadcast_to(t[:,None],p.shape[:2])),wrap=True)


def cap(obj):
    u,v = grid(96,30)
    a = (u-.5)*TAU
    low = hairline(a)-.35
    p = skull(a,low+(173.3-low)*v)
    d = p-HUB
    q = on_skull(d,.25+.55*smooth(v/.22))
    surface(obj,q,mix(DARK,LIGHT,.12+.1*sin(9*a)),'Head','ink-hair',vec(u*6,1-v),wrap=True)


def combed(obj):
    """Overlapping masses combed from the hairline to the tie."""
    starts = [(.34,.62,3.1),(.8,.75,3.3),(1.16,.85,3.0),(1.68,.8,2.5),(2.2,.8,3.0),(2.68,.75,3.1)]
    goal = unit(TIE-HUB)
    for s in SIDES:
        for i,(a,gap,width) in enumerate(starts):
            begin = unit(skull(s*a,hairline(s*a)+.1)-HUB)
            t = np.linspace(0,1,9)[:,None]
            bend = np.array([s*.34*(1-a/3.2),.12,0])
            d = unit(begin*(1-t)+goal*t+bend*sin(pi*t))
            line = on_skull(d,gap*(.35+.8*sin(pi*np.clip(t[:,0]*.9+.08,0,1))))
            lock(obj,line,width,.95,lambda q,_:q-HUB,tone=.05*((i%2)*2-1),w=lambda t:(.2+.8*smooth(t/.3))*(1-.4*t)*1.05,n=14,m=30,ridge=.3*s)
    lock(obj,on_skull(unit(vec(0*t[:,0],np.interp(t[:,0],[0,.5,1],[.42,1,.8]),np.interp(t[:,0],[0,.5,1],[.62,.1,-.62]))),.75),2.8,.9,
         lambda q,_:q-HUB,tone=.04,w=lambda t:.8+.2*sin(pi*t)-.3*t,m=26)


def fringe(obj):
    front = lambda q,_: unit(q-np.array([0,160,-2]))
    # Parted near the middle: separate curved masses open the forehead and frame the eyes.
    for s in SIDES:
        k = 1. if s>0 else 1.04
        side = lambda pts: [(.5+s*x*k,y,z) for x,y,z in pts]
        for keys,w,h,tone in [
            ([(1.0,171.6,3.4),(4.4,172.7,5.4),(8.0,169.4,5.8),(10.0,164.0,4.4),(10.5,158.8,2.6),(9.6,155.6,1.4)],2.9,1.05,-.08),
            ([(.6,171.2,5.2),(3.2,172.2,8.1),(6.4,169.2,9.0),(8.8,164.4,7.7),(9.9,159.2,5.8),(9.5,155.0,5.0)],2.6,1.1,.05),
            ([(.4,170.7,6.6),(2.3,171.3,9.4),(4.9,168.2,10.7),(7.1,163.9,9.8),(8.6,159.6,7.9),(9.0,156.0,6.8)],1.65,.9,.16),
            ([(.5,170.5,7.2),(1.8,170.3,10.0),(3.4,167.2,11.2),(4.8,164.0,11.0),(5.5,161.9,10.5)],.62,.45,.1),
            ([(2.6,171.4,8.0),(6.2,169.4,9.9),(9.0,164.4,8.3),(10.6,159.8,6.3),(11.6,157.0,5.6)],.6,.45,.02)]:
            lock(obj,side(keys),w,h,front,tone=tone,m=38,n=14,ridge=.4*-s,w=lambda t:leaf(t,.42,.42,1.5))
    # Side locks in front of the ears.
    for s,x,tip in ((-1,8.1,137.8),(1,8.0,138.6)):
        lock(obj,[(s*x,163.4,3.4),(s*(x+.55),158.6,3.6),(s*(x-.15),152.2,4.1),(s*(x-1.0),145.2,5.0),(s*(x-1.5),tip,6.3)],.72,.45,
             (s*.8,0,.6),tone=.06,m=34,w=lambda t:leaf(t,.3,.7,1.7),ridge=.3*s)
        lock(obj,[(s*(x+.1),163,1.9),(s*(x+.75),157.8,1.6),(s*(x+.35),151.6,1.7),(s*(x-.2),146.6,2.3)],.55,.4,
             (s*.95,0,.2),tone=-.08,m=28,w=lambda t:leaf(t,.3,.7,1.7),ridge=.3*s)


CORE_PATH = [(0,172.6,-7.6,1.5,1.5),(0,178.4,-11.4,3.6,3.0),(0,177.2,-17.6,6.3,4.6),(0,169.5,-22.0,7.0,5.0),(0,158,-22.6,6.6,4.9),(0,146.5,-20.6,5.0,3.9),(0,137,-18.2,2.6,2.2)]


def tail(obj):
    """A solid swept core dressed with three tiers of pointed masses."""
    core = path(np.array(CORE_PATH,float),60)
    t = np.linspace(0,1,61)
    line,rx,rz = core[:,:3],core[:,3],core[:,4]
    tan = unit(np.gradient(line,axis=0))
    side = np.broadcast_to([1.,0,0],line.shape)
    outer = unit(np.cross(tan,side)); outer = outer*np.sign((outer*[0,.6,-1]).sum(-1,keepdims=True)[20])
    a = np.linspace(0,TAU,29)
    ring = line[:,None]+side[:,None]*(sin(a)[None]*rx[:,None]*.93)[...,None]+outer[:,None]*(cos(a)[None]*rz[:,None]*.9)[...,None]
    surface(obj,ring,DARK,sway,'ink-hair',vec(np.broadcast_to(a/TAU*3,ring.shape[:2]),np.broadcast_to(t[:,None],ring.shape[:2])),wrap=True,flip=True)
    def at(k,phi,lift):
        """Point on the core; past its end the mass continues along the last tangent."""
        k = np.asarray(k,float); q = np.clip(k,0,1)
        get = lambda f: np.stack([np.interp(q,t,f[:,i]) for i in range(3)],-1)
        ex,ez = np.interp(q,t,rx),np.interp(q,t,rz)
        over = np.maximum(k-1,0)[:,None]*62
        return get(line)+get(tan)*over+get(side)*(sin(phi)*(ex+lift))[:,None]+get(outer)*(cos(phi)*(ez+lift))[:,None]
    rows = [  # start, end, angle, half width, thickness, tone
        (.0,1.06,0,3.7,1.7,.0),(.0,1.0,.75,3.5,1.6,-.07),(.0,1.03,-.75,3.5,1.6,.08),(.0,.95,1.5,3.5,1.5,.03),(.0,.98,-1.5,3.5,1.5,-.05),
        (.0,1.04,2.3,3.4,1.4,-.1),(.0,1.0,-2.3,3.4,1.4,-.1),(.0,.98,pi,3.4,1.3,-.14),
        (.0,.80,.38,3.5,1.7,.12),(.0,.84,-.4,3.5,1.7,-.03),(.0,.76,1.12,3.3,1.6,.09),(.0,.73,-1.14,3.3,1.6,.13),
        (.02,.58,.02,3.4,1.6,.17),(.02,.55,.78,3.0,1.5,.02),(.02,.52,-.8,3.0,1.5,.05),(.0,.62,1.75,2.7,1.3,.12),(.0,.6,-1.78,2.7,1.3,-.02)]
    for i,(k0,k1,phi,w,h,tone) in enumerate(rows):
        k = np.linspace(k0,k1,9)
        q = np.linspace(0,1,9)
        lift = .15+(1.3 if k1<.7 else (.7 if k1<.9 else .1))*smooth(q*3)+2.3*smooth((q-.72)/.28)*(1.2 if k1<.9 else .55)
        fan = phi*(1+.10*smooth((q-.5)*2))
        pts = at(k,fan,lift)
        mid = at(k,phi*0,-rz.mean()*0-6.)
        centre = lambda p,_,c=mid: p-np.stack([np.interp(np.linspace(0,1,len(p)),q,c[:,j]) for j in range(3)],-1)
        lock(obj,pts,w,h,centre,bind=sway,tone=tone,m=52,n=16,w=lambda t:leaf(t,.52,.34,1.6),ridge=.35*(1 if i%2 else -1))


def fringe_re_ngoi(obj):
    """Parted middle bangs and side locks anchored cleanly to hairline()."""
    fringe(obj)


def back_duoi_ngua(obj):
    """High ponytail with combed cap anchored to hairline()."""
    cap(obj); combed(obj); tail(obj)


def hair(obj):
    back_duoi_ngua(obj); fringe_re_ngoi(obj)


def strip(obj,pts,width,out,bind,c0,c1,m=40,n=8,thick=.16,cut=1.4,mat='ink-cloth',shape=None,bulge=.12,uv0=30.,hem=None):
    """Flat cloth ribbon with thickness and an oblique cut end."""
    line = path(np.asarray(pts,float),m); t = np.linspace(0,1,m+1)
    tan = unit(np.gradient(line,axis=0))
    o = np.asarray(out(line,t) if callable(out) else np.broadcast_to(out,line.shape),float)
    o = unit(o-(o*tan).sum(-1,keepdims=True)*tan); side = unit(np.cross(o,tan))
    span = width*(np.ones_like(t) if shape is None else shape(t))
    x = np.linspace(-1,1,n+1)
    along = np.zeros((m+1,n+1)); along += np.where(t[:,None]>.9,(t[:,None]-.9)/.1,0)*x[None,:]*cut
    for sgn in (1,-1):
        p = line[:,None]+side[:,None]*(x[None,:]*span[:,None])[...,None]+o[:,None]*((bulge*(1-x*x)+sgn*thick*.5*(1-x**6))[None,:,None])+tan[:,None]*along[...,None]
        c = mix(c0,c1,np.broadcast_to(smooth(t)[:,None]*.8+.12*x[None,:],p.shape[:2]).clip(0,1))
        length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
        uv = vec(uv0+np.broadcast_to(x*width/20,p.shape[:2]),np.broadcast_to(length[:,None]/20,p.shape[:2]))
        if hem:      # Gold clouds embroidered on the free end.
            uv = vec(np.broadcast_to(3+x*width/hem,p.shape[:2]),np.broadcast_to(1.03-(length[-1]-length[:,None]+x*cut)/(hem*.62),p.shape[:2]))
        surface(obj,p,c,bind,mat,uv,flip=sgn<0)
    return line


def ribbon(obj):
    """Wide cloth tie with two long tails."""
    side = np.array([1.,0,0]); back = np.cross(side,AXIS)
    u,v = grid(48,12)
    a = (u-.5)*TAU
    r = 3.55+.28*(2*v-1)**2+.1*sin(5*a+4*v)
    p = TIE+AXIS*((v-.5)*3.7+.6)[...,None]+side*(sin(a)*r)[...,None]+back*(cos(a)*r*.96)[...,None]
    surface(obj,p,mix(RIBBON_DEEP,RIBBON,.55+.3*sin(v*3*pi+a)),'Head','ink-cloth',vec(30+u,v*.2),wrap=True)
    for i in (0,-1):
        ring = p[i]; inner = TIE+AXIS*(((i==0)*-1+.5)*3.7+.6)+(ring-(TIE+AXIS*(((i==0)*-1+.5)*3.7+.6)))*.55
        surface(obj,np.stack([ring,inner]) if i else np.stack([inner,ring]),RIBBON_DEEP,'Head','ink-cloth',vec(30+u[:2],v[:2]*.05),wrap=True)
    for s,end in ((1,127.5),(-1,131.5)):
        pts = [(s*2.6,172.0,-8.6),(s*5.6,170.2,-10.6),(s*8.0,163.5,-14.6),(s*8.8,153,-16.8),(s*9.0,141,-17.4),(s*9.9,end,-17.2)]
        strip(obj,pts,2.15,lambda q,t:np.broadcast_to((s*.5,.05,-.86),q.shape)+0,sway,RIBBON,RIBBON_DEEP,m=44,cut=2.1*s,
              shape=lambda t:.72+.5*smooth(t/.8))

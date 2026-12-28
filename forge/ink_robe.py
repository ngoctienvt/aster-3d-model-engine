"""Ink-wash hanfu: ivory crossed robe, open sleeveless coat, wide sleeves, long gown and sash.

UV contract of `ink-cloth`: u in [0,10) repeats the gold cloud hem once per unit, u in [10,11) is the embroidery
sheet (left half bamboo, top right the chest sprig), u >= 20 is damask cloth. V grows downward inside a print and
outside [0,1] prints nothing.
"""
import numpy as np
from shape import SIDES, TAU, pi, sin, cos, exp, clip, vec, grid, mix, smooth, surface, unit, path, tube, loft, oval
from rig import CORE, limb, weights, NAMES
from anatomy import TORSO, profile
from armour import wrap, ARMS, LEGS, section
from ink_hair import strip, RIBBON, RIBBON_DEEP

IVORY = 'f3ebdd'
IVORY_SHADE = 'd6cbb9'
INK = '2b292b'
INK_LIGHT = '3d3a3c'
WASH = '8b8685'
HEM = '6b6767'
LEATHER = '5a4036'
GOLD = 'd2a850'
GOLD_DEEP = 'a87a34'


def fit(a,y,gap):
    """Torso under loose cloth: the chest hangs as one soft plane and the waist is not pinched."""
    a,y = np.broadcast_arrays(np.asarray(a,float),np.asarray(y,float))
    rx,rz,z = profile(TORSO,y)
    ease = 1.25*exp(-((y-110)/8.)**2)
    p = vec((rx+gap+ease)*sin(a),y,(rz+gap+ease)*cos(a)+z)
    ax = abs(p[...,0])
    lobe = exp(-(np.maximum(ax-4.5,0)/6.2)**2-((y-127.5)/np.where(y<127.5,11.,6.2))**2)
    p[...,2] += 2.35*lobe*np.maximum(cos(a),0.)
    return p


def on_body(x,y,gap):
    """Front of the fitted torso at a given x, for bands drawn in the front view."""
    x,y = np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float))
    lo,hi = np.full(x.shape,-pi/2),np.full(x.shape,pi/2)
    for _ in range(26):
        mid = (lo+hi)/2
        less = fit(mid,y,gap)[...,0]<x
        lo,hi = np.where(less,mid,lo),np.where(less,hi,mid)
    return fit((lo+hi)/2,y,gap)


def around(q,_=None):
    """Outward direction of the torso ellipse."""
    return unit(vec(q[...,0]/1.7,.12+0*q[...,0],q[...,2]))


def plain(p,scale=20.):
    return vec(30+p[...,0]/scale,p[...,1]/scale)


def hang(p):
    """Skirt weights: panels share both thighs so they never split while walking."""
    j,w = weights(p,CORE)
    j[:,2:] = [NAMES.index('ThighL'),NAMES.index('ThighR')]
    f = smooth((101-p[:,1])/22)*.96
    k = smooth(p[:,0]/30+.5)
    w[:,:2] *= 1-f[:,None]
    w[:,2:] = vec(k*f,(1-k)*f)
    return j,w


def gown(a,y,gap=0.,flare=1.,sway=1.):
    """Broad quiet A-line. A few deep folds instead of many pleats."""
    a,y = np.broadcast_arrays(np.asarray(a,float),np.asarray(y,float))
    k = clip((109-y)/91,0,1.1)
    ridge = lambda q: 1-2*abs(sin(q))**.7
    folds = sway*(1.25*ridge(4.5*a+.6)+.55*ridge(8*a+1.9+.8*k))*smooth(1.5*k-.12)*k
    rx = 12.6+15.0*flare*k**.86+folds+gap
    rz = 9.9+13.6*flare*k**.86+folds+gap
    tuck = 1.1*smooth((y-102)/4)*(gap<.7)          # The waist of the inner gown stays below the sash.
    return vec((rx-tuck)*sin(a),y,(rz-tuck)*cos(a)-1.2*k)


def coat_line(a,y,gap):
    return gown(a,y,gap,1.03,.55)


def piping(obj,pts,width,out,bind,m,r=.17,lift=.16,above=None):
    """Raised gold cord along both edges of a band."""
    line = path(np.asarray(pts,float),m)
    tan = unit(np.gradient(line,axis=0)); o = out(line,None); side = unit(np.cross(o,tan))
    for e in (1,-1):
        q = line+side*width*e+o*lift
        tube(obj,q if above is None else q[q[:,1]>above],r,GOLD,bind,'ink-cloth',6)


# ---------------------------------------------------------------- crossed robe

def robe(obj):
    u,v = grid(64,34)
    a = (u-.5)*TAU
    # The neckline dips to the crossing of the collars.
    top = 144.4-5.2*exp(-(np.arctan2(sin(a),cos(a))/.55)**2)
    p = fit(a,106.5+(top-106.5)*v,.95)
    surface(obj,p,mix(IVORY_SHADE,IVORY,.55+.35*v+.1*cos(a)),CORE,'ink-cloth',plain(p),wrap=True)
    # Two layers of collar run from the back of the neck across the chest to the opposite waist.
    for layer,(gap,width,shift) in enumerate([(1.1,1.5,0.),(1.9,2.05,-2.9)]):
        for s in (-1,1):
            g = gap+(.4 if s>0 else 0)
            xs = np.array([4.9,2.7,-.2,-3.6,-7.2,-10.4]); ys = np.array([141.8,139.9,135.8,128.2,118.8,109.])+shift*np.array([.5,.8,1,1,1,1])
            front = on_body(s*xs,ys,g)
            neck = np.array([[0,147.4,-5.9],[s*3.6,147.2,-4.5],[s*5.4,146.0,-1.0],[s*5.9,143.6,3.2]])
            neck = neck+np.array([0,shift*.42,0])+unit(neck*[1,0,1])*(.45*layer+(.2 if s>0 else 0))
            def out(q,t):
                n = around(q); up = smooth((q[:,1]-139)/6)[:,None]
                return unit(n*(1-.25*up)+up*np.array([0,.32,0]))
            strip(obj,np.vstack([neck,front]),width,out,CORE,IVORY,IVORY,m=56,n=8,thick=.3,cut=0,bulge=.2)
            piping(obj,np.vstack([neck,front]),width,out,CORE,56,.17,above=139.5 if layer==0 else (134.8 if s<0 else 119.))


# ---------------------------------------------------------------- sleeves

def sleeves(obj):
    for s in SIDES:
        bind = limb(s)
        u,v = grid(56,34)
        a = (u-.5)*TAU
        out = .5+.5*cos(a-s*2.15)                       # Lowest point hangs outward and behind.
        low = 88.6-15.5*out**1.25
        y = low+(141.9-low)*v
        t = smooth((126-y)/39)
        pad = .8+t**1.1*(5.7+.5*sin(3*a+1))
        p = wrap(ARMS,s,a,clip(y,86,141.9),pad)
        p[...,1] = y
        p[...,0] += s*t*(2.5+1.4*out)
        p[...,2] -= t*2.2*out
        crease = exp(-((y-112)/5)**2)*.35*sin(7*a+y*.35)
        p[...,0] += crease*sin(a); p[...,2] += crease*cos(a)
        rise = y-low
        c = mix(IVORY_SHADE,IVORY,.62+.3*v)
        uv = vec(u*2.,1.03-rise/22.)
        surface(obj,p,c,bind,'ink-cloth',uv,wrap=True)
        rows = 13
        centre = p[:rows].mean(axis=1,keepdims=True)
        inner = centre+(p[:rows]-centre)*.93
        inner[0] = p[0]
        surface(obj,inner,mix(HEM,WASH,.25+.2*v[:rows]),bind,'ink-cloth',plain(inner),wrap=True,flip=True)
        tube(obj,p[0],.34,GOLD,bind,'ink-cloth',7,front=(0,1,0))
        # Close the shoulder over the deltoid.
        b = np.linspace(0,1,7)[:,None,None]
        close = p[-1][None]*(1-b)+np.array([s*15.4,142.7,.1])*b
        close[...,1] += .35*sin(pi*b[...,0])
        surface(obj,close,IVORY,bind,'ink-cloth',plain(close),wrap=True)


# ---------------------------------------------------------------- long gown

def trousers(obj):
    """Loose ink trousers under the gown, so a long stride shows cloth and never the bare body."""
    for s in SIDES:
        u,v = grid(36,34)
        a = (u-.5)*TAU
        y = 27+69*v
        p = wrap(LEGS,s,a,y,.3+.35*smooth((60-y)/25)+.12*sin(5*a+y*.3)*(1-v))
        surface(obj,p,mix('3a373a','5a5558',clip(.4+.3*cos(2*a)+.2*v,0,1)),limb(s,True),'ink-cloth',plain(p),wrap=True)


def skirt(obj):
    trousers(obj)
    u,v = grid(150,40)
    a = (u-.5)*TAU
    # Wrapped front: the right edge laps over the left with a clean vertical step.
    low = 17.2+1.1*cos(a)+1.2*smooth(abs(a)/pi)
    y = low+(109.5-low)*v
    p = gown(a,y)
    rise = y-low
    c = mix(IVORY_SHADE,IVORY,clip(.55+.42*v+.16*sin(9*a+1.2),0,1))
    c = mix(c,WASH,.16*smooth(1-rise/16.))
    surface(obj,p,c,hang,'ink-cloth',vec(u*5.,1.03-rise/23.),wrap=True)
    tube(obj,p[0],.32,GOLD,hang,'ink-cloth',6,front=(0,1,0))
    lining = p[:14].copy()
    lining[...,0] *= .955; lining[...,2] *= .955
    lining[0] = p[0]
    surface(obj,lining,HEM,hang,'ink-cloth',plain(lining),wrap=True,flip=True)
    u,v = grid(14,34)
    a = -.05+u*.42
    low = 16.4+.9*u
    y = low+(109.5-low)*v
    q = gown(a,y,.55)
    rise = y-low
    c = mix(mix(IVORY_SHADE,IVORY,.6+.35*v),WASH,.16*smooth(1-rise/16.))
    surface(obj,q,c,hang,'ink-cloth',vec((a/TAU+.5)*5.,1.03-rise/23.))
    tube(obj,q[:,0],.22,GOLD,hang,'ink-cloth',6)
    tube(obj,q[0],.32,GOLD,hang,'ink-cloth',6)


# ---------------------------------------------------------------- sleeveless coat

def shoulder(p):
    """The stiff shoulder follows the collar bone first and the arm a little."""
    j,w = weights(p,CORE)
    s = np.where(p[:,0]>0,0,1)
    k = smooth((abs(p[:,0])-9)/9)*smooth((p[:,1]-116)/16)
    names = np.array([[NAMES.index('ClavicleL'),NAMES.index('ArmL')],[NAMES.index('ClavicleR'),NAMES.index('ArmR')]])
    j[:,2:] = names[s]
    arm = k*.34*smooth((abs(p[:,0])-15)/7)
    w[:,:2] *= (1-k)[:,None]
    w[:,2] = k-arm; w[:,3] = arm
    return j,w


def opening(y):
    """Half angle left open at the front of the coat."""
    return np.interp(y,[36,60,85,99,104,112,120,130,138,143.5],[.62,.5,.33,.2,.15,.17,.24,.36,.5,.9])


def coat(obj):
    # Upper body with a deep front opening.
    from shape import normals
    u,v = grid(88,40)
    y = 105.+38.7*v
    o = opening(y)
    a = o+u*(TAU-2*o)
    p = fit(a,y,2.3)
    c = mix(INK,INK_LIGHT,clip(.35+.3*v+.18*cos(3*a),0,1))
    n = normals(p,False)
    # A sprig on each side of the chest. These panels have their own seams so the print never smears.
    cut = 22
    sprig = vec(10.5+.5*clip((abs(p[...,0])-9.3)/11.5+.5,.004,.996),.5*clip(.5-(y-128.6)/11.5,0,.996))
    for part,uv in ((slice(0,cut+1),sprig),(slice(cut,-cut),plain(p)),(slice(-cut-1,None),sprig)):
        surface(obj,p[:,part],c[:,part],shoulder,'ink-cloth',uv[:,part],norm=n[:,part])
    # Stiff shoulder wings: a free edge that lies over the sleeve and runs down to the armpit.
    for s in SIDES:
        u,w = grid(46,14)
        th = (u-.5)*2*2.62
        drop = smooth((abs(th)-1.35)/1.27)
        edge = vec(21.2-1.1*(1-cos(th))-6.2*drop,135.2+6.9*cos(th)+.7*cos(th/2)-7.6*drop,9.0*sin(th)-.4+1.2*drop*np.sign(th))
        yi = np.minimum(edge[...,1]-.2,143.3)
        ai = np.where(th>0,.74+.25*(1-drop)*0+.42*drop,pi-.74-.42*drop)
        ai = pi/2+(ai-pi/2)*smooth(abs(th)/.7)
        inner = fit(ai,yi,2.42)
        inner[...,0] = np.minimum(inner[...,0],11.5+4*drop)
        inner[...,1] = np.where(abs(th)<1,np.maximum(inner[...,1],142.6),inner[...,1])
        q = inner*(1-w[...,None])+edge*w[...,None]
        lift = sin(pi*w)*(.9+.5*drop)
        q[...,1] += lift*np.maximum(cos(th),0); q[...,2] += lift*np.sign(th)*smooth(abs(th)/.9)*2.6
        q[...,0] *= s
        c = mix(INK,INK_LIGHT,clip(.45+.3*cos(th)+.15*w,0,1))
        surface(obj,q,c,shoulder,'ink-cloth',plain(q),flip=s<0)
        under = q[-6:].copy(); under[:-1,:,1] -= .35
        surface(obj,under,INK,shoulder,'ink-cloth',plain(under),flip=s>0)
        tube(obj,q[-1],.34,GOLD,shoulder,'ink-cloth',7)
        tube(obj,q[-3]+np.array([0,.2,0]),.13,GOLD_DEEP,shoulder,'ink-cloth',5)
    # Lapels: one continuous band from hem to hem around the neck.
    for s in SIDES:
        ys = np.array([139.5,134,128,121,114,108.])
        f = fit(s*(opening(ys)+.02),ys,2.75)
        neck = np.array([[0,146.1,-7.2],[s*4.4,146.2,-5.9],[s*7.0,145.6,-1.8],[s*8.1,143.9,3.2]])
        def out(q,t):
            up = smooth((q[:,1]-138)/7)[:,None]
            return unit(around(q)*(1-.3*up)+up*np.array([0,.42,0]))
        strip(obj,np.vstack([neck,f]),1.9,out,CORE,INK,INK,m=52,thick=.42,cut=0,bulge=.22)
        piping(obj,np.vstack([neck,f]),1.85,out,CORE,52,.21,.36)
    # Skirt of the coat: two front panels over a wide back panel, all washed pale at the hem.
    def panel(lo,hi,gap,n,s,print_uv=None,hem=43.):
        u,v = grid(n,36)
        low = hem+2.2*cos((lo+(hi-lo)*u))*(-1)+0*v
        y = low+(110-low)*v
        a = (np.maximum(lo,opening(y)) if lo<1 else lo)
        a = s*(a+(hi-a)*u)
        p = coat_line(a,y,gap)
        rise = y-low
        fade = smooth(1-rise/27.)
        streak = .12*sin(37*a)*fade*(1-fade)*2
        c = mix(mix(INK,INK_LIGHT,.3+.25*v),WASH,clip(.2*fade**1.25+.3*streak,0,1))
        uv = print_uv(a,y,p) if print_uv else plain(p)
        surface(obj,p,c,hang,'ink-cloth',uv,flip=s<0)
        inner = p.copy(); inner[...,0] *= .975; inner[...,2] *= .975
        surface(obj,inner,INK,hang,'ink-cloth',plain(inner),flip=s>0)
        for line in (p[0],p[:,0],p[:,-1]):
            tube(obj,line,.32,GOLD,hang,'ink-cloth',7)
        near = np.stack([np.stack([np.interp(1.7,rise[:,i],p[:,i,j]) for j in range(3)]) for i in range(p.shape[1])])
        tube(obj,near[1:-1]+unit(near[1:-1]*[1,0,1])*.08,.12,GOLD_DEEP,hang,'ink-cloth',5)
        return p
    # Gold bamboo climbs from a bank of clouds on both front panels and one back panel; clouds alone fill the last.
    def tall(centre,mirror=1):
        return lambda a,y,p: vec(10+.5*clip(.5+mirror*(abs(p[...,0])-centre)/38.,.004,.996),.75*clip(1-(y-46.5)/57.,-.1,.996))
    clouds = lambda a,y,p: vec(4+a/TAU*5.,1.0-(y-46.)/25.)
    panel(.2,1.72,1.5,46,1,tall(17.)); panel(.2,1.72,1.35,46,-1,tall(17.))
    panel(1.6,pi+.02,.8,40,1,tall(13.,-1)); panel(1.6,pi+.02,.8,40,-1,clouds)


# ---------------------------------------------------------------- sash

def sash(obj):
    for lo,hi,gap,c0,c1 in [(105.2,115.2,2.7,INK,INK_LIGHT),(105.8,111.9,3.3,RIBBON_DEEP,RIBBON)]:
        u,v = grid(72,14)
        a = (u-.5)*TAU
        wave = .35*sin(a*2+1)
        y = lo+(hi-lo)*v+wave
        fold = .22*sin(v*3*TAU+1.4*sin(a))
        p = fit(a,y,gap+fold+.35*sin(pi*v))
        surface(obj,p,mix(c0,c1,.55+.4*sin(v*3*TAU+1.4*sin(a))),CORE,'ink-cloth',plain(p),wrap=True)
        for e in (0,-1):
            q = p[e].copy(); q[:,0] *= .93; q[:,2] *= .93
            surface(obj,np.stack([p[e],q]) if e else np.stack([q,p[e]]),c0,CORE,'ink-cloth',plain(np.stack([p[e],q])),wrap=True)
            tube(obj,p[e],.2,GOLD,CORE,'ink-cloth',6,front=(0,1,0))
    # Knot on her left front, two loops of cloth and the two uneven tails.
    k = on_body(3.4,109.2,4.3)
    u,v = grid(20,14); th,ph = TAU*u,pi*(v-.5)
    d = vec(sin(th)*cos(ph),sin(ph),cos(th)*cos(ph))
    q = k+d*np.array([2.0,2.3,1.35])*(1+.07*sin(5*th))[...,None]
    surface(obj,q,mix(RIBBON_DEEP,RIBBON,.6+.3*sin(5*th)),CORE,'ink-cloth',plain(q),wrap=True)
    for s in (1,-1):
        strip(obj,[k+[s*.6,.3,.2],k+[s*3.0,1.5,.5],k+[s*5.0,.6,-.6],k+[s*3.6,-1.3,-.2],k+[s*.8,-.5,.3]],1.15,(0,.55,1),CORE,RIBBON,RIBBON_DEEP,m=26,cut=0,thick=.2)
    for x0,x1,end,w in [(2.6,5.4,52.,2.35),(4.4,10.2,40.5,2.5)]:
        t = np.linspace(0,1,9)
        y = 108.4+(end-108.4)*t
        x = x0+(x1-x0)*t**.8
        z = []
        for xx,yy in zip(x,y):
            aa = np.linspace(-.2,1.2,400); g = coat_line(aa,np.full(400,yy),2.3)
            z.append(g[np.argmin(abs(g[:,0]-xx)),2])
        z = np.array(z); z[0] = k[2]+.4; z[1] = max(z[1],k[2]-.4)
        strip(obj,vec(x,y,z+(.5 if x0>3 else .1)),w,lambda q,_:unit(vec(q[:,0]*.7,0*q[:,0]+.1,q[:,2])),hang,RIBBON,RIBBON_DEEP,m=50,n=10,cut=2.6*(1 if x0>3 else -1),
              shape=lambda t:.62+.45*smooth(t/.35),bulge=.35,thick=.2,hem=18.)


# ---------------------------------------------------------------- soft boots

def boots(obj):
    for s in SIDES:
        bind = limb(s,True); foot = 'Foot'+('L' if s==1 else 'R'); x = 13.2*s
        sole = [(0,4.0,9.9,4.9,x),(.35,4.35,10.5,4.9,x),(1.5,4.4,10.6,4.9,x),(1.8,4.25,10.4,4.9,x)]
        loft(obj,sole,'1c1a1b',foot,'ink-cloth',28)
        keys = [(1.7,4.2,10.4,4.9,x),(3.4,4.3,10.2,4.9,x),(5.2,4.15,9.0,4.0,x),(7.2,3.95,6.6,1.9,13.18*s),(9.5,3.9,5.0,.4,13.12*s),
                (13,3.95,4.7,-.2,12.93*s),(20,4.55,5.3,-.6,12.5*s),(28,5.6,6.4,-.8,12.1*s),(33.5,6.1,6.9,-.8,11.9*s)]
        def cloth(p,a,y):
            wr = .3*sin(y*1.35+1.8*cos(a))*exp(-((y-12.5)/5.5)**2)
            p[...,0] += wr*sin(a); p[...,2] += wr*cos(a)
            return p
        p = loft(obj,keys,lambda p,a,y:mix('1f1d1f',INK_LIGHT,clip(.35+.35*cos(2*a)+.2*sin(y*.5),0,1)),bind,'ink-cloth',32,34,cloth)
        tube(obj,p[-1],.42,GOLD,bind,'ink-cloth',7,front=(0,1,0))
        for y0 in (15.5,17.2):
            i = np.argmin(abs(p[:,0,1]-y0))
            tube(obj,p[i],.3,GOLD_DEEP,bind,'ink-cloth',6,front=(0,1,0))

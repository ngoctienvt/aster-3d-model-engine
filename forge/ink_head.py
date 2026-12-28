"""Ink-wash head: sculpt measured from art/ink/head.png, features painted by ink_tex.py.

Bind space is the shared adult rig (cm, Y up, face toward +Z). The painted face is a planar
projection, so every relief below lines up with the picture through `face_uv`.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from shape import SIDES, TAU, pi, sin, cos, exp, vec, grid, mix, smooth, surface, unit

SKIN = 'f8dcc9'
SHADE = 'e2ae96'
SCALP = '32262a'

# y, half width, front without nose and lips, back
SKULL = np.array([
    (149.0,.2,7.2,6.9), (149.35,1.15,8.55,5.4), (150.2,2.25,9.4,3.9), (151.2,3.4,9.42,2.1),
    (152.1,4.4,9.5,.1), (153,5.2,9.68,-1.9), (154.06,5.9,9.86,-4.2), (155.4,6.55,9.98,-5.9),
    (157,7.08,9.9,-7.1), (158.5,7.4,9.88,-8.0), (160.4,7.78,9.96,-8.75), (162.5,8.1,10.15,-9.2),
    (165,8.18,9.8,-9.25), (167.7,7.72,8.72,-8.5), (170.3,6.38,6.4,-6.9), (172.1,4.28,4.0,-4.9),
    (173.1,1.85,1.2,-2.3), (173.3,.15,-.5,-.85)])
SECTION = PchipInterpolator(SKULL[:,0],SKULL[:,1:])
NOSE = PchipInterpolator([149,155.05,155.35,155.75,156.4,157.1,157.9,158.8,160,161.6,174],
                         [0,0,.4,1.12,1.42,1.18,.84,.54,.27,0,0])
BRIDGE = PchipInterpolator([149,155,156.4,157.9,160,162,174],[.9,.95,.86,.74,.66,.9,.9])
FACE_PX, FACE_MID, CHIN_PX, CM_PX = 1254, 632, 1163, .01923


def bump(x,y,a,b,w,h):
    return exp(-((x-a)/w)**2-((y-b)/h)**2)


def relief(x,y):
    ax = abs(x)
    nose = NOSE(y)*exp(-abs(x/BRIDGE(y))**2.3)+.38*bump(ax,y,1.0,155.95,.45,.5)
    lips = exp(-(x/1.15)**2)          # Fades out before the painted corners at 1.8 cm.
    mouth = .24*lips*exp(-((y-153.95)/.5)**2)+.24*lips*exp(-((y-153.2)/.55)**2)
    return (nose+mouth-.62*bump(ax,y,3.35,160.75,2.1,1.45)+.34*bump(ax,y,3.75,160.3,1.75,.82)
            +.2*bump(ax,y,3.4,162.6,2.6,.6)+.24*bump(ax,y,4.8,157.3,2.5,1.9)
            -.06*bump(x,y,0,151.9,1.7,.7)+.2*bump(x,y,0,150.4,1.7,.8))


def skull(a,y,gap=0.):
    """Closed section. The front is squarer at the cheekbones and pointed at the chin."""
    a,y = np.broadcast_arrays(np.asarray(a,float),np.asarray(y,float))
    w,front,back = np.moveaxis(SECTION(np.clip(y,149,173.3)),-1,0)
    mid = back+(front-back)*np.interp(y,[149,152,156,162,173.3],[.5,.42,.43,.47,.5])
    n = np.interp(y,[149,151,155,160,166,173.3],[2.,2.,2.18,2.3,2.15,2.])
    s,c = sin(a),cos(a)
    x = (w+gap)*np.sign(s)*abs(s)**(2/np.where(c>0,n,2.))
    z = mid+np.where(c>0,(front-mid+gap)*abs(c)**(2/n),-(mid-back+gap)*abs(c))
    return vec(x,y,z+relief(x,y)*smooth((c-.12)/.3))


def hairline(a):
    return np.interp(abs(a),[0,.25,.55,.85,1.12,1.34,1.5,1.86,2.08,2.45,pi],
                     [167.1,167.5,167.3,166.1,163.7,161.6,162.6,161.4,157.2,154.0,152.8])


def face_uv(p):
    return vec((FACE_MID+p[...,0]/CM_PX)/FACE_PX,(CHIN_PX-(p[...,1]-149.)/CM_PX)/FACE_PX)


def grid_normals(p):
    from shape import normals
    return normals(p,True)


def head(obj):
    # Denser columns across the face, a shared seam at the temples.
    half = np.concatenate([np.linspace(0,1.72,58),np.linspace(1.72,pi,24)[1:]])
    a = np.concatenate([-half[:0:-1],half])
    t = np.linspace(0,1,132)
    y = 149+24.3*np.interp(t,[0,.05,.12,.9,.97,1],[0,.006,.035,.93,.989,1])
    a,y = np.meshgrid(a,y)
    p = skull(a,y)
    n = grid_normals(p)
    under = smooth((151.6-y)/2.2)*smooth((7.2-p[...,2])/3.)
    c = mix(SKIN,SHADE,.62*under)
    c = mix(c,SCALP,smooth((y-hairline(a))/.7+.5)[...,None][...,0])
    front = abs(a[0])<=1.7201
    uv = face_uv(p)
    lo,hi = np.where(front)[0][[0,-1]]
    for block,texture in ((slice(0,lo+1),False),(slice(lo,hi+1),True),(slice(hi,None),False)):
        q = uv[:,block] if texture else np.full((*p[:,block].shape[:2],2),.002)
        surface(obj,p[:,block],c[:,block],'Head','ink-face',q,norm=n[:,block])
    for s in SIDES:
        ear(obj,s)


def ear(obj,s):
    """Auricle: rolled helix, inner fold and a painted hollow, tilted with the jaw."""
    u,r = grid(40,14)
    th = TAU*u
    egg = 1+.16*cos(th)-.1*sin(th)
    ex,ey = 1.72*sin(th)*r*egg, 3.15*cos(th)*r*(1+.05*cos(th))
    rim = exp(-((r-.88)/.13)**2)*smooth((cos(th-.35)+.86)/.7)
    fold = exp(-((r-.56)/.12)**2)*smooth((cos(th-1.1)+.45)/.6)
    hollow = exp(-((ex-.25)/.62)**2-((ey+.15)/1.0)**2)
    lift = .46*rim+.27*fold-.5*hollow+.18*(1-r)
    # ex runs backward, the front edge joins the cheek.
    tilt = .2
    z = -1.55-(ex*cos(tilt)+ey*sin(tilt))
    y = 158.95+ey*cos(tilt)-ex*sin(tilt)*.5
    out = 7.62+.62*(ex+1.5)*.55+lift
    p = vec(s*out,y,z)
    c = mix(SKIN,SHADE,np.clip(.95*hollow+.4*exp(-((r-.72)/.08)**2)*smooth((cos(th-.6)+.6)),0,.95))
    uv = np.full((*p.shape[:2],2),.002)
    surface(obj,p,c,'Head','ink-skin',uv,wrap=True,flip=s<0)
    b = p.copy()
    b[...,0] = s*(7.5+.3*(ex+1.5)*.55-.35*(1-r))
    b[-1] = p[-1]
    surface(obj,b,mix(SKIN,SHADE,.5),'Head','ink-skin',uv,wrap=True,flip=s>0)

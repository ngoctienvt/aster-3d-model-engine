"""Anime template in centimetres. Shared welded rings, separate articulated ink strokes."""
import numpy as np
from shape import vec, grid, sin, cos, pi, surface, mix, unit, smooth
from portrait import SK, gauss, relief, face_z, line

EYE_STEPS = 44
STROKE_STEPS = 24
LASH_STEPS = 10
# Anchor, length, rise, base half width. Store in the same order on both eyes.
UPPER = ((.24,.28,.18,.056),(.5,.45,.28,.088),(.69,.44,.36,.093),(.81,.57,.42,.105),(.936,.75,.41,.154))
LOWER = ((.19,.12,-.105,.03),(.37,.14,-.14,.037),(.56,.18,-.16,.04),(.71,.23,-.16,.049),(.84,.26,-.09,.05))


def shell(obj, p, colors, low, high, uv):
    # No duplicate seam or collapsed polar rows. Caps share the last latitude.
    h, w = p.shape[:2]
    poles = np.array([low, high])
    vertices = np.vstack((p.reshape(-1, 3), poles))
    i = np.arange(h*w).reshape(h, w)
    j = np.roll(i, -1, 1)
    faces = np.vstack((vec(i[:-1], j[:-1], i[1:]).reshape(-1, 3),
                       vec(j[:-1], j[1:], i[1:]).reshape(-1, 3),
                       vec(i[0], h*w, j[0]), vec(i[-1], j[-1], h*w+1)))
    a, b, c = vertices[faces].transpose(1, 0, 2)
    n = np.zeros_like(vertices)
    for col in faces.T:
        np.add.at(n, col, np.cross(b-a, c-a))
    def flatten(field):
        return np.vstack((field.reshape(-1, field.shape[-1]), field[[0,-1]].mean(axis=1)))
    obj.add(vertices, unit(n), flatten(colors), flatten(uv), faces, 'Head', 'anime-skin')


def head(obj):
    # Densify the muzzle, lids and chin. Keep the hair and neck attachment profile.
    a = (np.arange(96)/96-.5)*2*pi
    a -= .53*sin(a)
    y = np.unique(np.r_[149.8, 150.1, np.linspace(150.4,163,57),
                        np.linspace(163.4,172.6,21), 173., 173.3])[:,None]
    w, f, b = np.moveaxis(SK(y), -1, 0)
    x = w*sin(a)
    z = (b+f)*.5+(f-b)*.5*cos(a)+relief(x,y)*np.maximum(0,cos(a))
    ax = abs(x)
    tint = (.37*gauss(ax,y,4.52,157.45,2.23,1.1)+.31*gauss(ax,y,3.61,160.5,2.4,1.3)
            +.18*gauss(x,y,0,156.24,.84,.69)+.23*gauss(x,y,0,153.56,1.6,.56))
    skin = mix('ffe1cf','f67568',tint*smooth(cos(a)*3))
    # Soften the profile, blending the bridge into a short plane at the nose tip.
    z -= .42*gauss(x,y,0,156.37,.79,.91)*np.maximum(0,cos(a))
    z += .5*gauss(x,y,0,150.18,3.25,1.54)*np.maximum(0,cos(a))
    # Ease the contour into a narrower, rounded chin at the bottom pole.
    x *= 1.+.092*smooth((152.38-y)/2.58)
    shell(obj,vec(x,y,z),skin,[0,149.77,7.42],[0,173.305,-.635],vec(x/18+.5,(y-149.77)/23.56))
    for side in [-1,1]:
        ear(obj,side)
        eye(obj,side)
        line(obj,[(side*4.1,157.51,.004),(side*4.24,157.56,.052),(side*4.37,157.59,.002)],'fff3df',.06)

    mouth(obj)


def ear(obj,s):
    a = np.arange(32)*pi/16
    b = np.linspace(-.47,.47,22)[:,None]*pi
    u, v = sin(a)*cos(b), sin(b)
    x = s*(8+.55*v)+1.12*u
    bowl = gauss(u,v,.16*s,.12,.47,.58)*smooth(cos(a)*3)
    z = .36+.91*cos(a)*cos(b)-.51*bowl*cos(b)**2
    shell(obj,vec(x,158.1+2.06*v,z),mix('ffd7bf','ac5050',bowl),
          [s*7.45,156.04,.36],[s*8.55,160.16,.36],vec(x/18+.5,(158.1+2.06*v-149.77)/23.56))


def arc(t):
    return np.maximum(.001,1-t*t)**.76


def eye(obj,s):
    u,v = grid(EYE_STEPS,12)
    t = 1.996*u-.998
    x = s*(3.53+2.14*t)
    curve = arc(t)
    mid = 159.49+.29*t
    top = mid+1.07*curve
    bottom = mid-.97*curve
    y = bottom+(top-bottom)*v
    z = face_z(x,y)+.086+.17*curve*sin(pi*v)
    uv = vec((x-s*3.37)/2.43+.5,.5-(y-159.62)/2.61)
    # Two stable attributes for the iris shader. They are independent of skinning.
    obj.secondary_uv['anime-eye'].append(vec(v,float(s>0)).reshape(-1,2))
    surface(obj,vec(x,y,z),'ffffff','Head','anime-eye',uv,flip=s<0)

    def stroke(points, color, lift=.18, label='anime-lid'):
        line(obj,[(s*a,b,w) for a,b,w in points],color,lift,STROKE_STEPS,label)
    for edge,width,color in [(top,.166,'2e1929'),(bottom,.036,'753e46')]:
        center = edge[0]
        half = .009+width*curve[0]*(1+.60*t[0])
        yy = center+half*np.array([[-1],[0],[1]])
        xx = np.broadcast_to(x[0],yy.shape)
        pigment = mix(color,'ac544b',np.maximum(0,-t[:3]-.51)*.85)
        uv=vec(u[:3],(0. if width>.1 else 1.)+(np.arange(3)[:,None]-1)*.2)
        surface(obj,vec(xx,yy,face_z(xx,yy)+.16),pigment,'Head','anime-lid',uv,flip=s<0)
    for edge,fan,color in [(top,UPPER,'331c2b'),(bottom,LOWER,'5b2a3c')]:
        for root,length,rise,thickness in fan:
            b = np.linspace(0,1,LASH_STEPS+1)[:,None]
            start = np.interp(root,t[0],edge[0])
            midline = start+rise*b**1.85+(.03 if rise>0 else -.03)*b
            yy = midline+thickness*(1-b**1.38+.012)*np.array([[-1,0,1]])
            xx = np.broadcast_to(s*(3.53+2.14*root+b*length),yy.shape)
            uv=vec(b+0*xx,2. if rise>0 else 3.)
            surface(obj,vec(xx,yy,face_z(xx,yy)+.19+b*.038),color,'Head','anime-lid',uv,flip=s>0)
    stroke([(1.8,160.53,.004),(2.48,160.95,.042),(3.67,161.12,.038),
            (4.74,161.01,.004)],'b86861',.065,'ink')
    stroke([(1.38,162.01,.009),(2.43,162.41,.16),(3.69,162.61,.174),
            (4.8,162.56,.112),(5.97,162.16,.004)],'57313a',.11,'anime-brow')


def mouth(obj):
    u,v = grid(36,8)
    t = u*1.996-.998
    x = 1.53*t
    y = 153.83+.055*t*t+(.013+.045*arc(t))*(2*v-1)
    surface(obj,vec(x,y,face_z(x,y)+.105),'6d2532','Head','anime-mouth',vec(u,v))
    for sign in [-1,1]:
        xx = x[:3]
        band = np.array([[0],[.5],[1]])
        width = (.18 if sign<0 else .125)*arc(t[:3])
        yy = 153.83+.055*t[:3]**2+sign*(.04+band*width)
        color = mix('ed8277','ffc4ae',band+0*xx)
        surface(obj,vec(xx,yy,face_z(xx,yy)+.073),color,'Head',
                'anime-upper' if sign>0 else 'anime-lower',flip=sign<0)

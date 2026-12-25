"""Sculpt a stylized adult face. All feature patches follow the same curved cheek surface."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from shape import vec, grid, exp, cos, sin, pi, clip, smooth, mix, oval, surface, tube, ramp, path, rz
from palette import INK, LASH, SKIN, ROSE, SHADE, PEARL

# y, half-width, front, rear
SKULL = np.array([
    [149.8,.14,7.1,6.82],[150.1,1.46,7.8,4.5],[150.9,3.12,8.22,1.6],
    [152.4,5.0,8.63,-2.9],[154.6,6.65,9.03,-6.1],[156.2,7.38,9.39,-7.35],
    [158.1,7.94,9.36,-8.25],[159.7,8.12,9.16,-8.91],[161.1,8.21,9.24,-9.38],
    [162.6,8.24,9.5,-9.64],[165,8.16,9.28,-9.53],[167.7,7.67,8.42,-8.94],
    [170.3,6.36,6.37,-7.54],[172.1,4.24,3.97,-5.21],[173.1,1.8,1.13,-2.42],[173.3,.15,-.47,-.8]
])
SK = PchipInterpolator(SKULL[:,0],SKULL[:,1:])


def gauss(x,y,a,b,w,h):
    return exp(-((x-a)/w)**2-((y-b)/h)**2)


def relief(x,y):
    a = abs(x)
    return (1.13*gauss(x,y,0,156.35,.78,.91)+.5*gauss(x,y,0,157.9,.66,2.2)
            +.21*gauss(x,y,0,153.82,1.78,.7)-.26*gauss(a,y,3.33,159.7,2.32,1.55)
            +.17*gauss(a,y,4.22,157.37,1.85,1.15))


def face_z(x,y):
    w,f,b = np.moveaxis(SK(y),-1,0)
    co = np.sqrt(clip(1-(x/w)**2,0,1))
    return (b+f)*.5+(f-b)*.5*co+relief(x,y)*co


def eyelid_delta(v,layer):
    # Local deltas let lashes move with the sclera without scaling the head itself.
    x,y,z = (100*v).T
    u = clip((abs(x)-1.26)/4.56,0,1)
    base = 158.55+1.06*((u-.43)*1.62)**2+.56*u
    if layer=='lashes':
        # Collapse each lash stroke onto the closed lid without losing its ink width.
        centers = np.repeat(y.reshape(-1,3)[:,1],3)
        base += (y-centers)*.88
    target = face_z(x,base)+(.235 if layer=='lashes' else .043)
    return vec(base-y,target-z)*.01


def head(obj):
    u,v = grid(78,65)
    y = 149.8+23.5*v
    a = (u-.5)*2*pi
    a -= .48*sin(a)
    w,f,b = np.moveaxis(SK(y),-1,0)
    x = w*sin(a)
    z = (b+f)*.5+(f-b)*.5*cos(a)+relief(x,y)*np.maximum(0,cos(a))
    ax = abs(x)
    blush = (.45*gauss(ax,y,4.75,157,2.5,1.25)+.35*gauss(x,y,0,156.25,.91,.66)
             +.38*gauss(ax,y,3.75,160.47,2.72,1.54)+.25*gauss(x,y,0,153.57,1.9,.64))
    c = mix('ffe3cd','fc817c',blush*smooth(cos(a)*3))
    c = mix(c,'cb7278',.55*smooth((7.65-z)/6.0))
    surface(obj,vec(x,y,z),c,'Head','face',vec(x/18+.5,(y-150)/23),wrap=True)
    for s in [1,-1]:
        oval(obj,[s*7.94,158,0],[1.16,1.94,.86],SKIN,'Head','skin',18,12,rz(-.32*s))
        oval(obj,[s*8.22,158.13,.56],[.69,1.17,.38],SHADE,'Head','skin',14,9,rz(-.32*s))
        oval(obj,[s*8.17,157.67,.79],[.44,.61,.26],SKIN,'Head','skin',12,8)
        eye(obj,s)
        line(obj,[(s*.68,156.15,.005),(s*.36,155.91,.043),(s*.18,155.87,.002)],'c4756a',.045)
        for i in range(3):
            x0 = s*(4.25+i*.34)
            line(obj,[(x0,157.1,.004),(x0-.14,156.93,.029),(x0-.28,156.74,.003)],'f29783',.04,5)
    line(obj,[(-1.66,154.04,.005),(-1.05,153.88,.09),(-.35,153.83,.165),
              (0,153.8,.14),(.46,153.84,.17),(1.14,153.91,.093),(1.66,154.08,.003)],'d97573',.055)
    line(obj,[(-1.66,154.04,.007),(-.95,153.83,.069),(-.24,153.81,.04),
              (.27,153.82,.035),(1,153.88,.053),(1.68,154.11,.012)],'742e49',.08)
    line(obj,[(-.98,153.66,.01),(-.22,153.56,.14),(.56,153.62,.095),(.97,153.68,.005)],'f69184',.068)
    line(obj,[(-.63,153.57,.006),(-.32,153.56,.049),(.02,153.56,.01)],'fff6dd',.09)
    line(obj,[(-.74,153.12,.004),(-.15,153.04,.075),(.52,153.09,.004)],'e6a18d',.035)
    line(obj,[(-.23,156.48,.01),(-.05,156.5,.062),(.21,156.49,.002)],'fff9e5',.05)


def line(obj,keys,c,lift=.1,steps=16,mat='ink'):
    x,y,w = path(keys,steps).T
    y = y[:,None]+w[:,None]*np.array([-1,0,1])
    x = np.broadcast_to(x[:,None],y.shape)
    p = vec(x,y,face_z(x,y)+lift)
    surface(obj,p,c,'Head',mat,flip=x[-1,0]>x[0,0])


def eye(obj,s):
    u,v = grid(38,20)
    t = u*2-1
    x = s*(3.54+2.28*t)
    top = ramp(u,(0,159.04),(.16,160.12),(.47,160.72),(.74,160.75),(1,160.18))
    bottom = ramp(u,(0,159.04),(.18,158.48),(.43,158.26),(.7,158.44),(.91,159.16),(1,160.18))
    y = bottom+(top-bottom)*v
    depth = .125+.31*(1-t*t)*sin(pi*v)
    dx = (abs(x)-3.36)/1.31
    dy = (y-159.69)/1.51
    uv = vec(dx*s*.5+.5,.5-dy*.5)
    surface(obj,vec(x,y,face_z(x,y)+depth),PEARL,'Head','eyes',uv,flip=s<0)
    def stroke(points,c,z=.17,mat='lashes'):
        line(obj,[(s*a,b,w) for a,b,w in points],c,z,20,mat)
    stroke([(1.24,159.01,.006),(1.95,160.18,.089),(3,160.73,.15),(4.06,160.87,.193),
            (5.21,160.67,.24),(5.83,160.26,.241),(6.34,160.52,.105),(6.65,160.96,.006)],LASH,.23)
    stroke([(4.86,160.74,.007),(5.53,160.61,.138),(6.1,160.81,.08),(6.41,161.14,.007)],LASH,.25)
    stroke([(5.2,160.58,.02),(5.57,160.86,.081),(5.88,161.4,.006)],LASH,.24)
    stroke([(4.05,158.46,.012),(4.8,158.67,.066),(5.38,159.12,.102),
            (5.82,160.02,.15),(6.33,160.53,.025)],LASH,.214)
    stroke([(4.8,158.71,.01),(5.25,158.71,.06),(5.51,158.83,.01)],LASH,.205)
    stroke([(1.38,159.17,.002),(1.8,158.48,.051),(2.46,158.29,.005)],'ad5c59',.16)
    stroke([(1.81,160.71,.002),(2.66,161.22,.039),(3.9,161.46,.045),(5.01,161.38,.004)],'a25158',.12,'ink')
    stroke([(1.46,162.09,.018),(2.31,162.32,.183),(3.68,162.72,.154),
            (4.89,162.86,.109),(6.02,162.46,.008)],'674363',.118,'ink')

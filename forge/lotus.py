"""Flowing silk pieces with a crossover collar and cloud embroidery."""
import numpy as np
from shape import vec, grid, mix, smooth, tube, surface, path, sin, cos, pi, exp, clip, TAU, SIDES, oval
from rig import CORE, limb, weights, NAMES
from palette import NAVY, BLUE, TEAL, GOLD, PEARL, LIGHT, BLACK
from jacket import fit
from armour import wrap, ARMS
from ornament import rosette, stone, blade, star

JADE = '399e8e'
RUST = 'a64035'
WINE = '742638'


def petals(obj,pt,scale,bind,front=(0,0,1)):
    for angle in np.linspace(0,TAU,6)[:-1]:
        x = sin(angle)*scale
        y = cos(angle)*scale
        def pt_at(t,r):
            return (*(pt+np.array([x*t,y*t,.155*t])),scale*r)
        blade(obj,[pt_at(.01,.037),pt_at(.6,.265),pt_at(.79,.21),pt_at(1.,.008)],PEARL,bind,front,'cloth',6,5)
    oval(obj,pt+[0,0,.26],[.29*scale,.29*scale,.19*scale],GOLD,bind,'gold',8,5)


def top(obj):
    u,v = grid(52,32)
    a = (u-.5)*TAU
    y = 99.4+45.1*v
    p = fit(a,y,.91)
    light = clip(.52+.21*cos(8*a)+.21*v-.26*exp(-((y-121)/3)**2),0,1)
    surface(obj,p,mix(NAVY,JADE,light),CORE,'cloth',wrap=True)
    tube(obj,p[-1],.287,GOLD,CORE,'gold',6,front=(0,1,0))
    # Embroidered back yoke.
    x,v = grid(28,8)
    a = pi+(x-.5)*2.82
    y = 128.55+7.6*abs(2*x-1)
    y = y+(141.-y)*v
    r = fit(a,y,1.26)
    surface(obj,r,mix(NAVY,'2d786e',.62+.21*sin(a*5)),CORE,'cloth')
    tube(obj,r[0],.137,GOLD,CORE,'gold',6)
    rosette(obj,[0,132.68,-9.95],2.95,CORE,(0,0,-1))
    for s in SIDES:
        u,v = grid(12,30)
        y = 107.11+37.63*v
        a = s*(.89-1.63*v+.18*sin(pi*v)+(u-.5)*.415)
        gap = 1.08+(.44 if s>0 else 0)
        p = fit(a,y,gap)
        c = mix(WINE,RUST,.47+.23*sin(11*u))
        c = mix(c,PEARL,smooth((u-.43)*14))
        surface(obj,p,c,CORE,'cloth',flip=s<0)
        for line in [p[:,0],p[:,6],p[:,-1]]:
            tube(obj,line,.149,GOLD,CORE,'gold',6)
        for i in range(3):
            a0 = s*(.86+.09*i)
            y = np.linspace(110,132,42)
            p = fit(a0-.18*s*sin(.17*y+i*.52),y,1.14)
            tube(obj,p,.104,GOLD,CORE,'gold',5)
    rosette(obj,[0,132.54,12.56],2.45,CORE)
    for i in range(4):
        pt = fit(-.64+.115*i,113.1+i*3.11,1.91)
        petals(obj,pt,1.14 if i%2==1 else 1.77,CORE)
    # A snug obi stays on with the top, leaving the optional belt as its own module.
    for lower,upper,color in [(101.7,110.56,WINE),(105,108,RUST),(109.07,109.55,LIGHT)]:
        u,v = grid(42,4)
        p = fit((u-.5)*TAU,lower+v*(upper-lower),1.87 if lower<103 else 2.09)
        surface(obj,p,color,CORE,'gold' if color==LIGHT else 'cloth',wrap=True)
        tube(obj,p[-1],.135,GOLD,CORE,'gold',6,front=(0,1,0))


def sleeves(obj):
    for s in SIDES:
        bind = limb(s)
        u,v = grid(36,19)
        a = (u-.5)*TAU
        drop = (1-cos(a))*.5
        y = 88.91-17.54*drop
        y = y+(141.78-y)*v
        t = smooth((121-y)/31)
        pad = .87+(1.+.17*sin(8*a))*t*4.01
        p = wrap(ARMS,s,a,clip(y,86,141.9),pad)
        p[:,:,1] = y
        p[:,:,0] += s*t*(1.58+drop*.42)
        p[:,:,2] -= drop*(3+11*t)*smooth((141.78-y)/9)
        c = mix(NAVY,JADE,clip(.51+.27*v+.15*cos(8*a),0,1))
        c = mix(c,WINE,1.-smooth((v-.052)/.046))
        surface(obj,p,c,bind,'cloth',wrap=True)
        for idx in [0,1,2,12,14]:
            tube(obj,p[idx],.187 if idx==0 else .133,GOLD,bind,'gold',6,front=(0,1,0))
        for i in range(3):
            x = 18+s*(5+i*2)
            tube(obj,p[2:15,x],.107 if i else .18,LIGHT,bind,'gold',6)
        for j in range(3):
            petals(obj,p[4+j*2,18+s*((j%2)*2)]+[0,0,.17],1.93-j*.22,bind)
        # Overlapping half-cape folds around the upper arm.
        q = wrap(ARMS,s,a,137.78+v*4.21,.97+.17*sin(6*a))
        surface(obj,q,mix(JADE,NAVY,.26+.13*sin(6*a)),bind,'cloth',wrap=True)
        # Cap the seam around the deltoid and overlap both the arm and diagonal collar.
        b = np.linspace(0.,1.,6)[:,None,None]
        tip = np.array([s*16,142.61,.12])
        cap = q[-1][None]*(1-b)+tip*b
        cap[:,:,1] += .29*sin(pi*b[:,:,0])
        surface(obj,cap,JADE,bind,'cloth',wrap=True)
        tube(obj,q[0],.22,GOLD,bind,'gold',6,front=(0,1,0))
        rosette(obj,[s*17.83,138.2,6.32],2.23,bind)


def drape_weights(p):
    j,w = weights(p,CORE)
    j[:,2:] = [NAMES.index('ThighL'),NAMES.index('ThighR')]
    # Spread the front fold across both legs to keep the silk panel continuous.
    f = smooth((100-p[:,1])/20)*.58
    k = smooth(p[:,0]/41+.5)
    w[:,:2] *= (1-f[:,None])
    w[:,2:] = vec(k*f,(1-k)*f)
    return j,w


def drape(a,y,offset=0):
    a,y = np.broadcast_arrays(a,y)
    k = (103-y)/82
    folds = (1.81*sin(15*a+1.3*k)+.48*cos(31*a+1.73*k))*smooth(2.17*k)
    radius = 15.41+25.18*k-4.71*k*k+folds+offset
    depth = 10.87+21.93*k+folds+offset
    return vec(radius*sin(a),y,depth*cos(a)-3*k)


def skirt(obj):
    u,v = grid(110,18)
    a = (u-.5)*TAU
    low = 21.51+3.13*cos(a)+2.04*sin(15*a)
    y = low+(103-low)*v
    p = drape(a,y)
    c = mix('79729b',PEARL,.68+.27*sin(15*a-1.3*v))
    surface(obj,p,c,drape_weights,'cloth',wrap=True)
    for idx in [0,1]:
        tube(obj,p[idx],.181,GOLD,drape_weights,'gold',6,front=(0,1,0))
    for s in SIDES:
        u,v = grid(57,17)
        a = s*(.088+.396*(1.-v)**2+u*(3.12-.442*(1.-v)**2))
        low = 31.4+6.11*cos(a)-4.36*sin(3*a)+.69*sin(15*a)
        y = low+(103-low)*v
        p = drape(a,y,1.12)
        c = mix(NAVY,JADE,.64+.17*sin(15*a-1.3*v)+.08*cos(31*a))
        c = mix(c,WINE,1-smooth(19*u-.24))
        surface(obj,p,c,drape_weights,'cloth',flip=s<0)
        for line in [p[0],p[:,0],p[:,3],p[1]]:
            tube(obj,line,.201,GOLD,drape_weights,'gold',6)
        t = np.linspace(0,1,44)
        line = drape(s*(.61+.24*sin(7*t)),41.36+36*t,1.37)
        tube(obj,line,.141,LIGHT,drape_weights,'gold',6)
        for i in range(5):
            petals(obj,line[4+6*i]+[0,0,.12],2.12-.16*i,drape_weights)
    u,v = grid(22,16)
    a = (u-.5)*.54
    y = (31.1+7*abs(u-.5))*(1-v)+103*v
    p = drape(a,y,2.26)
    surface(obj,p,mix(BLUE,TEAL,.63+.13*cos(a*15)),drape_weights,'cloth')
    for line in [p[0],p[:,0],p[:,-1]]:
        tube(obj,line,.22,GOLD,drape_weights,'gold',6)
    for j in range(3):
        star(obj,drape(0,39.7+11*j,2.83),3.75-j*.76,drape_weights)

"""Separate fitted tunics. Darts and trim sample the body rather than a render projection."""
import numpy as np
from shape import SIDES, grid, vec, sin, cos, pi, exp, clip, mix, smooth, surface, tube, oval, path
from palette import NAVY, BLUE, GOLD, LIGHT, BRASS, PEARL, WHITE, TEAL, MIST, BLACK, GEM
from anatomy import chest, profile, TORSO
from rig import CORE
from ornament import star, rosette, stone, blade

def fit(a,y,gap):
    a,y = np.broadcast_arrays(a,y)
    rx,rz,z = profile(TORSO,y)
    p = vec((rx+gap)*sin(a),y,(rz+gap)*cos(a)+z)
    return chest(p,a,y)


def bodice(obj,variant=False):
    def panel(left,right,lo,hi,c,gap,n=24,m=15,edge='',mat='cloth'):
        u,t = grid(n,m)
        a = left+(right-left)*u
        low = lo(a) if callable(lo) else lo
        high = hi(a) if callable(hi) else hi
        y = low+(high-low)*t
        p = fit(a,y,gap)
        surface(obj,p,c(a,t,y) if callable(c) else c,CORE,mat,wrap=right-left>6.28)
        for marker,line in [('l',p[:,0]),('r',p[:,-1]),('b',p[0]),('t',p[-1])]:
            if marker in edge:
                tube(obj,line,.156,GOLD,CORE,'gold',7)
        return p
    def braid(points,gap=.94,w=.118,c=GOLD):
        a,y = path(points,22).T
        tube(obj,fit(a,y,gap),w,c,CORE,'gold',6)

    base = NAVY if variant else PEARL
    shade = BLACK if variant else 'b0a5cb'
    contrast = 'a23447' if variant else NAVY
    accent = 'd0504b' if variant else TEAL
    panel(-pi,pi,100,142.64,lambda a,t,y: mix(shade,base,clip(.34+.6*abs(cos(a))+.045*cos(a*22)
          -.42*exp(-((y-122.)/3.8)**2),0,1)),.63,48,26)
    # Raised neck and scalloped yoke.
    panel(-pi,pi,140.7,147,contrast,.87,36,9,'bt')
    panel(-pi,pi,145.92,146.28,LIGHT,.94,36,1,mat='gold')
    panel(-1.19,1.19,lambda a:134.4+6.14*abs(sin(a)),141.62,contrast,.92,32,7,'b')
    panel(-.69,.69,lambda a:136.14+5.44*abs(sin(a)),142.07,accent,1.09,24,8,'b')
    for s in SIDES:
        for i in range(3):
            braid([(s*(.033+.085*i),127.66),(s*(.39+i*.086),130.36),
                   (s*(.764+.104*i),135.96),(s*(.86+i*.14),139.96)],.94,.082 if i!=1 else .193)
        braid([(s*.041,126.83),(s*.42,125.79),(s*.78,125.91),(s*1.27,129.23)],.97,.121)
        braid([(s*.48,126.31),(s*.64,130),(s*.91,133.42)],.94,.09)
        panel(*sorted([s*.97,s*1.47]),115,lambda a:128.1+8.3*(abs(a)-.97),
              contrast,.98,8,12,'t')
    panel(-pi,pi,100,lambda a:119.67+4.9*(abs(sin(a))**.83)+4*exp(-((a/.22)**2)),
          lambda a,t,y:mix(BLACK,contrast,.53+.26*cos(a*8)+.16*t),1.08,56,15,'t')
    panel(-.40,.40,103,lambda a:120.03+2.77*(1-abs(a)/.4),accent,1.31,14,12,'lrt')
    for s in SIDES:
        for a in [.55,.63,.99,1.46,2.15,2.79]:
            braid([(s*(a-.1),103),(s*a,112),(s*(a+.08),119.53+3.06*abs(sin(a)))],1.26,.097)
        for i in range(3):
            braid([(-s*.25,110+i*2.8),(0,111+i*2.8),(s*.25,112.42+i*2.8)],1.49,.079,LIGHT)
        for i in range(4):
            center = fit(.287*s,110.2+i*2.74,1.55)
            oval(obj,center,[.306,.31,.23],GOLD,CORE,'gold',8,4)
    # Pendant and company insignia.
    rosette(obj,[0,138.53,9.06],3.16,CORE)
    stone(obj,[0,143.91,6.44],[.68,1.46,.38],CORE,sides=4)
    for i in range(3):
        z = fit(0,133.47-2.21*i,1.21)[2]
        star(obj,[0,133.47-i*2.21,z+.25],.79-i*.11,CORE)
    rosette(obj,[0,122,10.84],1.92,CORE)
    if variant:
        jabot(obj)


def jabot(obj):
    for i in range(3):
        u,t = grid(20,5)
        a = (u-.5)*(.68+i*.16)*(1-t*.42)
        y = 126.84+3.31*i+5.1*t+abs(a)*3.37+.37*cos(u*6*pi)
        p = fit(a,y,1.7+.72*(1-t)+.43*sin(8*pi*u)+i*.22)
        surface(obj,p,mix(MIST,PEARL,.48+.45*sin(8*pi*u)),CORE,'cloth')
        tube(obj,p[0],.113,LIGHT,CORE,'gold',6)
    rosette(obj,[0,138.45,11.54],2.4,CORE)

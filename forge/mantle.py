"""Layered shoulder plates and gathered half-mantle."""
import numpy as np
from shape import SIDES, grid, vec, loft, oval, sin, cos, pi, mix, exp, tube, surface, path, smooth
from rig import CORE,limb
from palette import PEARL, MIST, BLUE, TEAL, BLACK, NAVY, GOLD, LIGHT, BRASS, GEM
from ornament import blade,rosette,star,stone

def mantle(obj,red=False):
    # Soft folded collar. The plate roots overlap this collar at the shoulder joints.
    a,v = grid(48,8)
    a = (a-.5)*pi*2
    y = 135.22+3.08*abs(sin(a))-1.06*cos(a)*cos(3*a)
    hi = 145.39-1.44*cos(a)
    y = y+(hi-y)*v
    r = 1.38*sin(pi*v)+.17*cos(4*a+5*v)
    p = vec((18.76-13.32*v+r)*sin(a),y,(10.28-4.62*v+r)*cos(a)-.08)
    dark = '762242' if red else NAVY
    mid = 'da4c53' if red else TEAL
    surface(obj,p,mix(dark,mid,.29+.18*sin(v*11+2*cos(a))+.28*v),CORE,'cloth',wrap=True)
    for line in [p[0],p[-1]]:
        tube(obj,line,.244,GOLD,CORE,'gold',6,front=(0,1,0))
    tube(obj,p[-3],.133,BRASS,CORE,'gold',6,front=(0,1,0))
    rosette(obj,[0,137.89,10.66],3.75,CORE)
    for s in SIDES:
        bind = limb(s)
        for j in [0,1]:
            u,v = grid(32,6)
            a = (u-.5)*2*pi
            y = 129.82+3.86*j+1.92*abs(cos(a))-2.42*s*sin(a)
            y = y+v*(137.27+6.11*j-y)
            x = (18.45-.56*j-2.39*v)*s
            r = 6.45+j*1.17+1.11*(1-v)**2-.77*v
            if j==1:
                r *= 1-.992*v**4
                y += 1.86*sin(a)*s*v*(1-v)
            p = vec(x+sin(a)*r,y,r*cos(a)-.15)
            c = mix(dark,mid,.26+.32*cos(a*4)*s+.24*v)
            if j:
                c = mix('756688' if red else '8895b3',PEARL,.34+.28*cos(a*4)+.36*v)
            surface(obj,p,c,bind,'cloth',wrap=True)
            tube(obj,p[0],.261,GOLD,bind,'gold',7,front=(0,1,0))
            tube(obj,p[1]+vec(.081*sin(a[1]),0,.091*cos(a[1])),.111,BRASS,bind,'gold',6,front=(0,1,0))
        for i in range(3):
            a=s*(.52+i*.62)
            x=17.7*s
            line = [(x+sin(a)*8.32,132.78+1.29*cos(a),8.24*cos(a),.09),
                    (x+sin(a)*7.74,137.31,7.37*cos(a),.36),
                    (x+sin(a)*6.13-s,141.41,6.12*cos(a),.28),
                    (x-1.02*s,143.41,0,.061)]
            blade(obj,line,GOLD,bind,(sin(a),0,cos(a)))
        rosette(obj,[s*20.16,136.23,7.61],3.34,bind,(s*.44,.12,.96))
        for i in range(2):
            t = np.linspace(0,1,20)
            line = vec((3.21+14.76*t)*s,137.36+1.05*t-(2.63+i*1.26)*sin(t*pi),
                       10.22-2.33*t+1.31*sin(t*pi))
            tube(obj,line,.118,GOLD,'Chest','gold',5)
            if i==1:
                for center in line[1:-1:2]:
                    oval(obj,center,[.239,.245,.25],PEARL,'Chest','gold',6,4)
        # Pinions echo the hair comb.
        for i in range(3 if s<0 else 1):
            blade(obj,[(19.26*s,136.61,5.47,.34),(21.32*s,137-i*1.01,5.02,1.2),
                       ((23.81+i*.7)*s,140.51-i*2.32,4.21,1.11),
                       ((25.03+i*1.73)*s,144.12-i*3.22,3.38,.017)],
                  [GOLD,mid,LIGHT][i],bind,(s*.29,0,.97),'gold' if i!=1 else 'cloth')

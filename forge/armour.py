"""Arm and leg armour in matching pairs. No item includes a copy of the body."""
import numpy as np
from shape import SIDES, vec, grid, profile, sin, cos, pi, exp, mix, smooth, oval, loft, tube, surface, clip
from anatomy import ARMS, LEGS, section, ring_at
from rig import limb
from palette import BLACK, NAVY, MIST, PEARL, LIGHT, GOLD, BRASS, BLUE, TEAL
from ornament import star, stone, rosette, blade


def wrap(keys,s,a,y,pad):
    a,y = np.broadcast_arrays(a,y)
    rx,rz,z,x = profile(keys,y)
    return vec(x*s+(rx+pad)*sin(a),y,z+(rz+pad)*cos(a))


def band(obj,keys,s,y,height,pad,c,bind,mat='gold'):
    p = loft(obj,section(keys,y,y+height,pad,s),c,bind,mat,22)
    if height>1.54:
        for line in [p[0],p[-1]]:
            tube(obj,line,.141,GOLD,bind,'gold',5,front=(0,1,0))


def boots(obj,high=False):
    for s in SIDES:
        bind = limb(s,True)
        foot = 'Foot'+('L' if s==1 else 'R')
        # The sole wraps the soft slipper on the base avatar.
        sole = [(0,4.08,9.68,4.94,13.2*s),(.42,4.36,10.39,4.94,13.2*s),
                (1.51,4.42,10.54,4.94,13.2*s),(2.03,4.35,10.44,4.94,13.2*s)]
        loft(obj,sole,BLACK,foot,'cloth',24)
        oval(obj,[13.2*s,.32,4.94],[4.13,.34,9.96],BLACK,foot,'cloth',18,7)
        keys = [(1.97,4.22,10.44,4.94,13.2*s),(3.66,4.38,10.38,4.95,13.21*s),
                (5.07,4.23,9.55,4.25,13.21*s),(6.72,3.9,6.97,2.21,13.2*s),
                (8.16,3.67,4.94,.6,13.15*s),(10.51,3.66,4.29,-.02,13.11*s),
                (13.31,3.56,4.13,-.21,12.93*s)]
        shoe = loft(obj,keys,NAVY if not high else BLACK,bind,'cloth',24,12)
        tube(obj,shoe[0],.141,BRASS,foot,'gold',6,front=(0,1,0))
        for j in (1,-1):
            blade(obj,[(s*13.24,4.01,15.31,.09),(s*13.24+j*1.47,5.72,12.28,.22),
                       (s*13.3+j*2.46,6.65,9.08,.24),(s*13.33+j*3.28,7.51,4.41,.08)],
                  GOLD,foot,(0,1,0))
        top = 68 if high else 43.7
        keys = section(LEGS,9.28,top,.48,s)
        def shade(p,a,y):
            return mix(BLACK,NAVY,.42+.32*cos(a*3)+.13*cos(a*10)+.31*smooth((y-35)/27))
        loft(obj,keys,shade,bind,'cloth',24,21 if high else 13)
        if not high:
            band(obj,LEGS,s,61,2.35,.38,NAVY,bind,'cloth')
            band(obj,LEGS,s,64,.46,.32,BRASS,bind)
            star(obj,wrap(LEGS,s,.47*s,62.1,.65),2.19,bind,(s*.4,0,.9))
        else:
            band(obj,LEGS,s,65.7,2.4,.78,'8a3454',bind,'cloth')
        for y,h in [(10,1.8),(14,.55),(40,2.08)]:
            band(obj,LEGS,s,y,h,1.03,GOLD if h<1 else NAVY,bind,'gold' if h<1 else 'cloth')
        # Knee guard in two folded facets with a pointed upper rim.
        u,v = grid(16,14)
        a = (u-.5)*2.84
        low = 14.6+8.71*abs(a)
        hi = 51.2-6.31*abs(a)
        y = low+(hi-low)*v
        p = wrap(LEGS,s,a,y,.77+.93*(1-abs(a)/1.43))
        col = mix('372947' if high else BLUE, 'cc4c4f' if high else MIST,
                  .18+.24*v+.45*exp(-abs(a)*2.4))
        surface(obj,p,col,bind,'cloth')
        for line in [p[:,0],p[:,-1],p[-1],p[0],p[:,8]]:
            tube(obj,line,.152,GOLD,bind,'gold',6)
        rosette(obj,p[-3,8]+[0,0,.19],3.35,bind)
        for sign in SIDES:
            line = p[3:11,8+sign*4]+[0,0,.13]
            tube(obj,line,.133,LIGHT,bind,'gold',5)
        star(obj,p[3,8]+[0,0,.31],1.63,bind)
        stone(obj,wrap(LEGS,s,0,11,1.44),(1.14,1.71,.63),bind,sides=4)


def sleeves(obj,red=False):
    for s in SIDES:
        bind = limb(s)
        main = '9b2a49' if red else NAVY
        # High sleeve, band above elbow, ruched forearm and open cuff.
        p = loft(obj,section(ARMS,86.1,136.01,.52,s),lambda p,a,y:mix(BLACK,main,.63+.27*cos(6*a)),
                 bind,'cloth',24,18)
        for y,h in [(114.63,2.25),(118.21,.64),(111.14,.48)]:
            band(obj,ARMS,s,y,h,.89,GOLD if h<1 else BLUE,bind,'gold' if h<1 else 'cloth')
        u,v = grid(28,10)
        a = (u-.5)*pi*2
        y = 118.17+v*18
        p = wrap(ARMS,s,a,y,.7+(2.11+.36*cos(8*a))*sin(v*pi)**.72)
        surface(obj,p,mix(MIST,PEARL,.5+.28*cos(a*8)+.19*sin(v*pi)),bind,'cloth',wrap=True)
        for line in [p[1],p[-2]]:
            tube(obj,line,.253,GOLD,bind,'gold',6,front=(0,1,0))
        # Bracer
        for y,h in [(85.57,2.49),(89.1,.62),(104.81,1.7)]:
            band(obj,ARMS,s,y,h,1.05,GOLD if h<1 else main,bind,'gold' if h<1 else 'cloth')
        u,v = grid(16,8)
        a = s*.96+(u-.5)*3.23
        y = 87.64+(20.91-2.81*abs(2*u-1))*v+1.54*abs(2*u-1)
        p = wrap(ARMS,s,a,y,.87+.92*(1-abs(2*u-1)))
        surface(obj,p,mix(main,'e67864' if red else TEAL,.46+.31*cos(6*u)),bind,'cloth')
        for line in [p[0],p[-1],p[:,0],p[:,-1]]:
            tube(obj,line,.158,GOLD,bind,'gold',6)
        for j in (3,13):
            tube(obj,p[:,j]+vec(.11*s,0,.13),.117,LIGHT,bind,'gold',5)
        rosette(obj,p[5,8]+vec(.21*s,0,.13),3.04,bind,(s*.76,0,.64))
        side = 'L' if s==1 else 'R'
        wrist = 'Wrist'+side
        glove = [(79,1.97,3.84,3.53,26.82*s),(81.7,2.11,3.91,3.4,26.66*s),
                 (84,2.48,3.6,3.07,26.29*s),(86.91,2.69,2.92,2.61,26.16*s)]
        g = loft(obj,glove,BLACK,wrist,'cloth',16,6)
        tube(obj,g[0],.108,BRASS,wrist,'gold',5,front=(0,1,0))
        star(obj,[s*28.96,82.6,3.21],2.32,wrist,(s,0,0))

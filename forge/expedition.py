"""Separate field outfits. Plate harness, ranger leathers, fitted trousers and mage's mantle."""
import numpy as np
from shape import vec, grid, tube, loft, path, mix, smooth, clip, surface, oval, sin, cos, pi, TAU, SIDES, exp
from palette import PEARL,GOLD,LIGHT,TEAL,NAVY,BLUE,BRASS,BLACK,MIST
from jacket import fit
from anatomy import section, LEGS, ARMS, TORSO
from armour import wrap, band
from rig import CORE, limb, weights, NAMES
from ornament import rosette,stone,blade,star
from weapons import STEEL,EDGE,WOOD,VIOLET,RUBY
from gear import cuboid


def coat(obj):
    steel = obj.name=='cuirass'
    ranger = obj.name=='jerkin'
    main = STEEL if steel else ('4c7359' if ranger else VIOLET)
    accent = '263855' if steel else (WOOD if ranger else '583877')
    mat = 'steel' if steel else 'cloth'
    u,v = grid(46,27)
    a = (u-.5)*TAU
    y = 94.54+49.54*v
    if not steel:
        y -= 4.6*smooth((.14-v)/.14)*abs(cos(3*a))
    p = fit(a,y,1.19)
    c = mix(BLACK,accent,.614+.24*cos(10*a)-.21*exp(-((y-122)/3.16)**2))
    surface(obj,p,c,CORE,'cloth',wrap=True)
    for line in [p[0],p[1],p[-1]]:
        tube(obj,line,.18,GOLD,CORE,'gold',6,front=(0,1,0))
    for i in range(3 if steel else 1):
        u,v = grid(40,7)
        a = (u-.5)*TAU
        y = 103.1+5.24*i+6.77*v+2.6*abs(sin(a))
        p = fit(a,y,1.72+i*.15)
        surface(obj,p,mix(accent,main,.38+.36*v+.21*cos(a*6)),CORE,mat,wrap=True)
        tube(obj,p[0],.173,BRASS,CORE,'gold',6,front=(0,1,0))
    u,v = grid(48,16)
    a = (u-.5)*TAU
    low = (117.3 if steel else 108.1)+7.34*abs(sin(a))-.56*cos(8*a)
    y = low+(141.23-low)*v
    gap = 1.81+.22*cos(8*a)+.57*smooth((.2-abs(a))/.2)
    q = fit(a,y,gap)
    surface(obj,q,mix(accent,main,.41+.35*v+.18*cos(a*6)),CORE,mat,wrap=True)
    for line in [q[0],q[1],q[-1],q[:,24]]:
        tube(obj,line,.21,GOLD,CORE,'gold',7,front=(0,1,0))
    if steel:
        for s in SIDES:
            for i in range(4):
                t = np.linspace(0,1,23)
                a = s*(.081+.94*t+.106*i)
                y = 120.73+4.14*i+8.91*t
                p = fit(a,y,2.49+.43*cos(a*7))
                tube(obj,p,.143+i*.041,LIGHT if i%2 else GOLD,CORE,'gold',6)
        rosette(obj,[0,130,14.1],5.52,CORE)
    else:
        u,v = grid(6,34)
        a = .941-1.85*v+.33*(u-.5)
        y = 101.89+39.77*v
        strap = fit(a,y,2.96)
        surface(obj,strap,WOOD,CORE,'cloth')
        for line in [strap[:,0],strap[:,-1]]:
            tube(obj,line,.162,BRASS,CORE,'gold',6)
        for i in range(4,31,4):
            oval(obj,strap[i,3],[.39,.37,.34],GOLD,CORE,'gold',7,4)
        rosette(obj,strap[22,3]+[0,0,.64],3.91,CORE)
    for s in SIDES:
        line = fit(np.linspace(.41,1.11,23)*s,np.linspace(120.48,140.31,23),2.46)
        tube(obj,line,.149,GOLD,CORE,'gold',6)
    band(obj,TORSO,1,142.,3.5,1.34,main,CORE,mat)


def pants(obj):
    armored = obj.name=='cuisses'
    for s in SIDES:
        bind = limb(s,True)
        u,v = grid(26,24)
        a = (u-.5)*TAU
        y = 11.1+85.12*v
        gap = .19+.27*smooth((y-49)/17)+.05*sin(7*a+v*42)
        p = wrap(LEGS,s,a,y,gap)
        c = mix(BLACK,'474362' if armored else '543647',.66+.19*cos(7*a+v*3))
        surface(obj,p,c,bind,'cloth',wrap=True)
        for y0 in [57.6,65,73,76.6]:
            band(obj,LEGS,s,y0,1.42,.68,BRASS if y0!=73 else GOLD,bind)
        if armored:
            for i in range(4):
                u,v = grid(16,6)
                a = .58*s+3.48*(u-.5)
                y = 52.9+7.25*i+8.21*v+4.71*abs(2*u-1)
                p = wrap(LEGS,s,a,y,1.01+.16*i+.81*(1.-v))
                surface(obj,p,mix(NAVY,STEEL,.24+.44*v+.17*cos(a*4)),bind,'steel')
                for line in [p[0],p[:,-1],p[:,0]]:
                    tube(obj,line,.161,GOLD,bind,'gold',6)
        else:
            for k in [-.1,.1]:
                y = np.linspace(49,91,24)
                q = wrap(LEGS,s,s*(1.27+k),y,.58)
                tube(obj,q,.14,BRASS,bind,'gold',6)
            p = wrap(LEGS,s,s*.54,74.83,.88)
            star(obj,p,2.11,bind,(s*.54,0,1))
    # Seat, yoke and central fly cover the base athletic layer.
    keys = section(TORSO,84.31,102.23,.71)
    loft(obj,keys,BLACK,CORE,'cloth',32,13)
    band(obj,TORSO,1,99.1,2.83,.97,WOOD,CORE,'cloth')
    u,v = grid(11,6)
    y = 81.63+19*v+4.11*abs(2*u-1)
    a = (u-.5)*.63
    r = fit(a,np.maximum(y,84.),1.23)
    r[:,:,1] = y
    surface(obj,r,NAVY if armored else WOOD,CORE,'cloth')
    tube(obj,r[0],.149,BRASS,CORE,'gold',5)


def bracers(obj):
    plate = obj.name=='plate-arms'
    for s in SIDES:
        bind=limb(s)
        keys = section(ARMS,87.03,141.89,.67,s)
        keys = np.vstack((keys,(142.62,.08,.08,.01,s*16.57)))
        loft(obj,keys,BLACK,bind,'cloth',24,25)
        cap = [(131.8,5.74,6.04,.01,18.13*s),(135.7,6.37,6.47,.1,17.47*s),
               (139.22,5.74,5.86,0,16.69*s),(142.,3.73,4.67,0,16.*s),
               (142.56,.03,.03,.01,15.66*s)]
        q=loft(obj,cap,lambda p,a,y:mix(NAVY,STEEL if plate else WOOD,.42+.24*cos(a*8)),
               bind,'steel' if plate else 'cloth',26,10)
        for line in [q[0],q[2]]:
            tube(obj,line,.18,GOLD,bind,'gold',6,front=(0,1,0))
        for y in [87.21,94,104.31,112.9,121,128,132.3]:
            band(obj,ARMS,s,y,1.87,1.07,WOOD if not plate else NAVY,bind,'cloth')
        for lo,hi in [(86.6,108.01),(115,136.8)]:
            u,v = grid(20,9)
            a=.78*s+(u-.5)*3.69
            y=lo+(hi-lo)*v+2.44*abs(2*u-1)
            p=wrap(ARMS,s,a,y,1.41+.72*(1-abs(2*u-1)))
            c = mix(BLACK,STEEL if plate else WOOD,.58+.28*cos(a*5))
            surface(obj,p,c,bind,'steel' if plate else 'cloth')
            for line in [p[0], p[-1],p[:,0],p[:,-1]]:
                tube(obj,line,.163,GOLD,bind,'gold',6)
            for i in [2,4,6]:
                stone(obj,p[i,10],[.77,1.39,.31],bind,(s*.77,0,.79),LIGHT if plate else TEAL,4)


def hood(obj):
    for s in SIDES:
        pts=[(s*10.88,147,-2,2.1),(s*14.12,141.3,3.05,3.15),
             (s*18.1,131.1,6.32,2.2),(s*13.14,117.7,10.1,.03)]
        blade(obj,pts,VIOLET,'Chest',mat='cloth',steps=19)
    u,v=grid(40,26)
    a=(u-.5)*TAU
    half=.31+.77*smooth((.87-v)/.37)
    a=np.sign(a)*(abs(a)/pi*(pi-half)+half)
    r=1+4*smooth((.31-v)/.31)-.64*smooth((v-.89)/.11)
    y=140.72+38.46*v-7.38*abs(cos(a))*smooth((.27-v)/.27)
    d=.84+sin(v*pi)*.28
    x=(11.23*d+r)*sin(a)
    z=(12.21*d+1)*cos(a)-1.97+2*smooth((v-.8)/.2)
    p=vec(x,y,z)
    bind=[(139,'Chest'),(149,'Neck'),(157,'Head')]
    surface(obj,p,mix(BLACK,VIOLET,.6+.23*cos(8*a)),bind,'cloth')
    for line in [p[0],p[:,19],p[:,20],p[-1]]:
        tube(obj,line,.194,GOLD,bind,'gold',6)

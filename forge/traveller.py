"""Loose everyday set. Each garment uses the same shared limb profiles as the field kit."""
import numpy as np
from shape import SIDES, TAU, grid, sin, cos, smooth, mix, surface, tube, oval, loft, vec, profile
from anatomy import TORSO, ARMS, LEGS, section
from rig import CORE, limb
from armour import wrap, band
from palette import PEARL, MIST, BLACK, NAVY, GOLD, BRASS, BLUE, TEAL, LIGHT
from ornament import star, stone


def smock(obj):
    # A curved yoke over a loosely pleated coat. Keep a straight line at the sternum.
    u,v = grid(56,36)
    a = TAU*(u-.5)
    y = 82.2+62.3*v-2.25*cos(a*3)*smooth((.16-v)/.16)
    keys = [(79,19.5,13.9,0),(85,19.8,13.9,0),(95,18.9,12.91,.1),
            (105,14.2,10.8,.52),(114,14.6,11.9,1.17),(122,15.58,12.61,1.93),
            (130,16.78,12.91,1.82),(136,17.91,10.43,.82),(140,17.51,8.16,.05),
            (142.4,12.81,7.86,.03),(144.5,5.62,5.41,0)]
    rx,rz,z = profile(keys,y)
    fold = (.46+.5*cos(14*a+.51*v))*smooth((104-y)/19.)
    p = vec((rx+fold)*sin(a),y,(rz+fold)*cos(a)+z)
    surface(obj,p,mix(BLUE,TEAL,.37+.29*cos(8*a)+.21*v),CORE,wrap=True)
    for row in [0,2,13,-1]:
        tube(obj,p[row],.21,GOLD,CORE,'gold',7,front=(0,1,0))
    for col in [25,31]:
        tube(obj,p[:,col],.26,NAVY,CORE,'cloth',6)
    for row in [16,19,22,25,28]:
        oval(obj,p[row,28]+[0,0,.29],[.57,.52,.31],GOLD,CORE,'gold',10,6)
    # Large rolled scarf and triangular kerchief.
    scarf = [(137.4,7.2,7.24,1.43),(140,13.38,10.71,1.21),
             (143.45,10.9,8.27,.74),(146.55,8.3,7.71,.02),(147.1,5.3,4.62,.0)]
    r = loft(obj,scarf,lambda p,a,y:mix(MIST,PEARL,.61+.29*cos(6*a+.53*y)),CORE,'cloth',32,14)
    tube(obj,r[2],.22,BRASS,CORE,'gold',7,front=(0,1,0))
    for s in SIDES:
        u,v = grid(9,11)
        x = s*(v*5.1+(u-.5)*(5.-4.6*v))
        z = 11.6+v*3.97+.46*sin(u*5.1)
        q = vec(x,141.28-(14.31+s*3.16)*v,z)
        surface(obj,q,PEARL,CORE)
        tube(obj,q[:,0],.18,GOLD,CORE,'gold',6)
    star(obj,[0,140.42,12.61],3.04,CORE)
    stone(obj,[0,140.42,13.16],[1.07,1.42,.68],CORE,(0,0,1),TEAL,6)


def sleeves(obj):
    for s in SIDES:
        bind = limb(s)
        u,v = grid(26,26)
        a = TAU*(u-.5)
        y = 86.2+55.85*v
        pad = .81+1.42*sin(v*3.1416)**2+.28*cos(a*6+v*3)+.18*sin(30*v)
        p = wrap(ARMS,s,a,y,pad)
        surface(obj,p,mix(MIST,PEARL,.44+.16*cos(a*6+v*3)+.14*sin(30*v)),bind,wrap=True)
        for h,length,c in [(85.83,5.14,BLUE),(122.43,2.11,NAVY),(131.8,5.1,TEAL)]:
            band(obj,ARMS,s,h,length,2.44 if h>100 else 1.56,c,bind,'cloth')
        star(obj,wrap(ARMS,s,s*.63,134.43,2.81),2.1,bind,(s*.65,.1,1))


def slacks(obj):
    for s in SIDES:
        bind = limb(s,True)
        u,v = grid(30,33)
        a = TAU*(u-.5)
        y = 8.1+88.61*v
        drape = smooth((y-41.)/13.)*smooth((92.-y)/21.)
        pad = .57+drape*(1.28+.24*cos(a*9+v*3))+.16*sin(v*47)
        p = wrap(LEGS,s,a,y,pad)
        surface(obj,p,mix(BLACK,NAVY,.56+.3*cos(a*7)+.1*sin(v*47)),bind,wrap=True)
        for row in [13,14]:
            tube(obj,p[row],.226,BRASS,bind,'gold',6,front=(0,1,0))
        tube(obj,p[:,21 if s==1 else 9],.19,GOLD,bind,'gold',6)
    loft(obj,section(TORSO,83.41,101.81,.88),NAVY,CORE,'cloth',32,16)
    band(obj,TORSO,1,97.31,4.38,1.17,BRASS,CORE,'cloth')

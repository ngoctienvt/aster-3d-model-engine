"""Off-hand implements, packs, and back attachments."""
import numpy as np
from shape import vec, unit, path, tube, oval, grid, surface, mix, smooth, pi, sin, cos, clip, TAU, SIDES
from palette import BLACK, NAVY, BLUE, GOLD, BRASS, LIGHT, MIST, PEARL, TEAL, GEM
from ornament import rosette, star, stone, blade
from weapons import grip, rod, mount, forged, STEEL, EDGE, WOOD, VIOLET, RUBY, BONE
from rig import CORE

LEFT = 'WristL'


def shield(obj):
    grip(obj,-7,7,LEFT)
    for i in (-1,1):
        tube(obj,[(0,i*5.7,0),(0,i*5.7,5.74)],1.37,BRASS,LEFT,'gold')
    u,v = grid(40,7)
    a = TAU*u
    radius = .05+.95*(1.-v)
    width = 16.+3.1*cos(a)
    y = 22.34*cos(a)+1.48*cos(4*a)+1.63
    p = vec(width*sin(a)*radius,y*radius,4.82+4.*v)
    surface(obj,p,mix(NAVY,BLUE,.45+.26*cos(6*a)),LEFT,'cloth',wrap=True)
    surface(obj,p-vec(0,0,1.94),WOOD,LEFT,'cloth',wrap=True,flip=True)
    for i in [0,1,4]:
        tube(obj,p[i],.44 if i else 1.37,GOLD,LEFT,'gold',7)
    for i in range(10):
        angle = i*4
        tube(obj,p[:,angle],.32,BRASS,LEFT,'gold',6)
        oval(obj,p[1,angle],[.59,.59,.68],LIGHT,LEFT,'gold',8,5)
    rosette(obj,[0,1,9.36],11.74,LEFT)
    for s in SIDES:
        blade(obj,[(0,.1,9.23,.33),(s*6,9.6,8.11,1.68),(s*9.74,13.43,7.48,1.04),
                   (s*10.66,18.37,6.09,.015)],PEARL,LEFT,mat='steel')
    mount(obj,front=(.63,.04,.86))


def fan(obj):
    grip(obj,-6.74,5.76,LEFT)
    u,v=grid(44,11)
    a=(u-.5)*2.46
    radius=6.2+26.43*v
    p=vec(radius*sin(a),radius*cos(a)-.7,.73*cos(22*pi*u)*v+.11)
    c=mix('ab453d',PEARL,.51+.19*cos(22*pi*u)+.31*sin(3*v))
    surface(obj,p,c,LEFT,'cloth')
    for i in range(0,45,4):
        tube(obj,np.vstack(([0,-2.6,0],p[:,i])),.237 if i%44 else .784,BRASS,LEFT,'gold',5)
    for i in [1,9,11]:
        tube(obj,p[i],.22,GOLD,LEFT,'gold',5)
    for i in range(6,44,8):
        star(obj,p[8,i]+[0,0,.34],2.18,LEFT)
    rosette(obj,[0,2.38,1.8],3.3,LEFT)
    mount(obj)


def cuboid(obj,center,size,c,bind,mat='cloth'):
    for i in range(3):
        for side in SIDES:
            u,v = grid(1,1)
            coords = [0,0,0]
            coords[i] = side*.5
            coords[(i+1)%3]=u-.5
            coords[(i+2)%3]=v-.5
            surface(obj,vec(*coords)*size+center,c,bind,mat,flip=side<0)


def book(obj):
    cuboid(obj,[0,2,3.2],[18.,23.77,4.9],PEARL,LEFT)
    for s in SIDES:
        cuboid(obj,[0,2,3.2+2.94*s],[19.1,25.1,.98],VIOLET,LEFT)
        for x in SIDES:
            cuboid(obj,[8.38*x,2,3.2+3.44*s],[.44,24.,.142],GOLD,LEFT,'gold')
            cuboid(obj,[0,2+11*x,3.2+3.44*s],[18.,.34,.136],GOLD,LEFT,'gold')
    cuboid(obj,[-9.02,2,3.2],[1.2,25.,7.2],BRASS,LEFT,'gold')
    rosette(obj,[.1,2.8,6.7],6.62,LEFT)
    for s in SIDES:
        star(obj,[0,2+s*9.12,6.84],1.32,LEFT)
    grip(obj,-6,6,LEFT)
    mount(obj,front=(.51,0,.92))


def hammer(obj):
    grip(obj,-11.34,21.31)
    rod(obj,20.1,49.1,1.44,BLUE,'cloth')
    for i in range(3):
        rod(obj,43+i*2,44.18+2*i,2.12,GOLD)
    cuboid(obj,[0,53,0],[24,15.2,12.2],NAVY,BONE)
    for s in SIDES:
        cuboid(obj,[s*12.48,53,0],[2.16,17.62,14.14],STEEL,BONE,'steel')
        cuboid(obj,[s*9.71,53,0],[1.69,16.13,13.3],GOLD,BONE,'gold')
        rosette(obj,[0,53,s*6.28],6.74,BONE,(0,0,s))
        stone(obj,[s*13.61,53,0],[4.7,5.45,1.4],BONE,(s,0,0),GEM,sides=4)
    mount(obj)


def quiver(obj):
    tube(obj,[(0,-31,0),(0,-30,0),(0,27,0),(0,28,0)],[.09,6.14,8.41,8.44],WOOD,'Chest','cloth',16)
    for i in (1,3):
        for y in (-31+i,28-i):
            rod(obj,y-.61,y+.61,8.55 if y>0 else 6.69,GOLD,bind='Chest')
    for i in range(7):
        a=i*TAU/7
        x,z=4.41*sin(a),4.41*cos(a)
        end=45.12+6*cos(a*2)
        tube(obj,[(.76*x,16,.76*z),(1.54*x,end,1.54*z)],.41,BRASS,'Chest','gold',7)
        for s in SIDES:
            blade(obj,[(x*1.29,end-10,z*1.29,.14),(x*1.45+.72*s,end-6,z*1.45,.91),
                       (x*1.51+1.43*s,end-2,z*1.52,.14)],TEAL if i%2 else RUBY,'Chest',mat='cloth')
    mount(obj,(-.49,.87,-.08),(-4.,122.91,-17.78),(0,0,-1))
    # Loops and a broad leather strap catch the projecting rim of the case.
    for sign in SIDES:
        trace=[(sign*10.8+1.12,127.-10.2*sign,-5.48),(sign*13.1,126.-11.6*sign,-9.01),
               (sign*11.5-3.1,123.81-12.3*sign,-14.46),(sign*8.47-3.71,122.01-12.77*sign,-17.5)]
        tube(obj,path(trace,12),1.4,WOOD,'Chest','cloth',8,front=(0,1,0))
        oval(obj,trace[1],[2.33,2.16,2.19],BRASS,'Chest','gold',12,8)
        tube(obj,path(trace,12)+[0,.97,0],.21,GOLD,'Chest','gold',6,front=(0,1,0))


def wings(obj):
    for s in SIDES:
        for i in range(9):
            x = s*(66.-i*3.17)
            y = 57.-i*10.08
            z = -7.-1.31*i
            pts = [(9*s,0,-.48*i,.58),(s*22,15.-2.7*i,z*.28,4.12),
                   (s*(41.-i*1.5),23.7-i*6.49,z*.88,4.83),(x,y,z,.01)]
            blade(obj,pts,mix(MIST,PEARL,.52+.46*cos(i*1.16)),'Chest',mat='steel',n=8,steps=15)
        for i in range(6):
            p=[(6*s,-i,-6,.78),(s*(16-i*.27),8.-i*4.,-7.14,4.91),
               (s*(26-i*.51),16.6-i*7.69,-11.17,4.38),(s*(48-i*2.41),30-i*9.75,-17.11,.16)]
            blade(obj,p,BLUE if i%2 else TEAL,'Chest',mat='cloth')
            tube(obj,path([v[:3] for v in p],14)-[0,0,1.53],.26,GOLD,'Chest','gold',6)
        blade(obj,[(2*s,-7.2,-9,.52),(s*13.17,4.1,-9.83,2.1),
                   (s*17.44,17.94,-10.72,1.11),(s*29.44,28.1,-16.28,.15)],GOLD,'Chest')
        rosette(obj,[s*17.16,6,-11.97],7.25,'Chest',(0,0,-1))
    rosette(obj,[0,0,-13.2],9.02,'Chest',(0,0,-1))
    # Raised centre plate ties both banks of feathers into one removable harness.
    tube(obj,[(-15.,.36,-8.12),(0,1.2,-11.),(15.,.36,-8.12)],2.43,NAVY,'Chest','cloth',9)
    mount(obj,(0,1,0),(0,123,-17.2))
    for s in SIDES:
        trace=[(s*11.44,134.41,-5.13),(s*15.71,131.42,-8.96),
               (s*16.34,127.94,-17.22),(s*14.77,126.21,-23.63)]
        tube(obj,path(trace,15),1.95,BLUE,'Chest','steel',9,front=(0,1,0))
        rosette(obj,[s*16.01,130.22,-11.1],4.5,'Chest',(s,.2,0))
        blade(obj,[(s*11.9,133,-5.2,1.4),(s*16.39,135,-11.7,2.41),
                   (s*18.35,132.71,-17.92,1.57),(s*20.11,132.02,-23.5,.03)],
              GOLD,'Chest',steps=13)
        for dy in (-1.48,1.48):
            tube(obj,path(trace,15)+[0,dy,0],.23,GOLD,'Chest','gold',6,front=(0,1,0))


def bag(obj):
    bind = 'Hips'
    cuboid(obj,[0,0,0],[13.71,14.26,6.74],WOOD,bind)
    cuboid(obj,[0,4.31,.74],[14.2,6.47,7.11],BRASS,bind)
    for s in SIDES:
        cuboid(obj,[s*4,0.,4.12],[1.47,14.4,1.05],NAVY,bind)
        cuboid(obj,[s*4,6.51,0],[1.46,6.4,1.47],WOOD,bind)
        cuboid(obj,[s*4,1.21,4.61],[1.9,1.66,.94],GOLD,bind,'gold')
    star(obj,[0,2.04,4.58],2.48,bind)
    mount(obj,(-.13,.94,0),(15.62,93.21,10.),(.77,0,.76))

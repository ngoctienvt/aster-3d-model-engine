"""Original equipment drawn in a grip frame, transformed into the common rig bind space."""
import numpy as np
from shape import unit, vec, cos, sin, TAU, pi, grid, surface, tube, path, mix, oval, SIDES, clip
from grasp import SOCKETS, SOCKET_BY_PROP
from palette import BLACK, NAVY, GOLD, LIGHT, BRASS, GEM, BLUE, TEAL, PEARL, MIST
from ornament import rosette, star, blade, stone

STEEL = '9dbdde'
EDGE = 'e1f6fc'
VIOLET = '5d4081'
RUBY = 'c94053'
WOOD = '64354a'
BONE = 'WristR'

def mount(obj,axis=None,center=None,front=(0,0,1)):
    if obj.name in SOCKET_BY_PROP:
        center,axis = SOCKETS[SOCKET_BY_PROP[obj.name]]
    y = unit(np.array(axis))
    x = unit(np.cross(y,front))
    basis = np.array([x,y,np.cross(x,y)])
    for items in obj.surfaces.values():
        for v,n,*_ in items:
            v[:] = v@basis+np.asarray(center)*.01
            n[:] = n@basis


def rod(obj,lo,hi,r,c,mat='gold',bind=BONE,n=10):
    keys = [(0.,lo,0.),(0.,lo+.12,0.),(0.,hi-.12,0.),(0.,hi,0.)]
    tube(obj,keys,[.018,r,r,.018],c,bind,mat,n)


def grip(obj,lo,hi,bind=BONE):
    rod(obj,lo,hi,1.49,WOOD,'cloth',bind)
    t=np.linspace(0,1,max(24,round((hi-lo)*3.8)))
    a=t*TAU*(hi-lo)/2.59
    tube(obj,vec(1.49*sin(a),lo+(hi-lo)*t,1.49*cos(a)),.186,BRASS,bind,'gold',5,front=(0,1,0))
    for y in (lo,hi):
        rod(obj,y-.81,y+.81,1.92,GOLD,bind=bind)


def forged(obj,profiles,bind=BONE,shade=BLUE):
    """Cross sections give blade offset, fullers and bevels on both sides."""
    v = np.array(profiles)
    a,y,w,h = [v[:,i,None] for i in range(4)]
    for s in SIDES:
        for k in SIDES:
            q = np.array([0,.18,.74,.91,1.])
            p = vec(a+k*w*q,y,s*h*np.array([1,.79,.52,.31,0.]))
            c = np.stack([mix(GOLD,LIGHT,.52),mix(shade,STEEL,.33),mix(shade,STEEL,.69),
                          mix(STEEL,EDGE,.89),mix(PEARL,EDGE,.69)])[None]
            surface(obj,p,c,bind,'steel',flip=k*s<0)
    for i in [0,-1]:
        oval(obj,[a[i,0],y[i,0],0],[max(w[i,0],.13),.21,max(h[i,0],.12)],STEEL,bind,'steel',8,5)


def sword(obj,heavy=False,knife=False):
    length = 39 if knife else (101 if heavy else 79)
    grip(obj,-15 if heavy else -11,10)
    pommel = -16.61 if heavy else -12.74
    oval(obj,[0,pommel,0],[2.12,2.81,2.11],GOLD,BONE,'gold',12,8)
    stone(obj,[0,pommel,1.83],[1.13,1.39,.45],BONE,sides=4)
    width = 7.44 if heavy else (2.64 if knife else 3.54)
    forged(obj,[(0,9.55,width*.79,1.51),(0,16,width,1.91),(0,22,width*.78,1.42),
                (.42,length*.74,width*.59,1.1),(.72,length*.93,width*.39,.62),
                (0,length,.02,.03)],shade=VIOLET if heavy else BLUE)
    size = .71 if knife else (1.31 if heavy else 1.)
    for s in SIDES:
        points = [(0,10,0,1.64),(s*4,9,0,1.35),(s*8,10,.15,1.21),(s*14.5,16,0,.06)]
        blade(obj,[tuple(size*x if i!=1 else 10+size*(x-10) for i,x in enumerate(t)) for t in points],
              GOLD,BONE,steps=13)
        blade(obj,[(s*2,11,1,1.1),(s*6,10.06,1,.9),(s*10,13.84,1,.48),
                   (s*10.26,17.3,1.02,.038)],RUBY if heavy else TEAL,BONE,mat='cloth')
        blade(obj,[(s*width*.92,16,.71,.24),(s*width*.43,22.83,1.22,.61),
                   (s*width*.31,length*.71,1.02,.13),(s*.28,length*.86,.94,.016)],
              LIGHT,BONE,mat='crystal')
        if heavy:
            blade(obj,[(s*3.34,13,.1,1.41),(s*7.41,17,0,2.36),(s*8.09,26.61,0,1.14),
                       (s*4.77,35,0,.02)],GOLD,BONE,steps=13)
    for s in SIDES:
        rosette(obj,[0,11.71,1.95*s],5.12*size,BONE,(0,0,s))
        for i in range(3):
            star(obj,[0,19.94+i*3.72,1.97*s],1.89-.33*i,BONE,(0,0,s),LIGHT)
    mount(obj)


def pole(obj,kind='staff'):
    grip(obj,-13,16)
    rod(obj,-60,77,1.38,NAVY,'cloth')
    for y,width in [(-60,1.42),(-53,1.1),(-49,.41),(23,.7),(29,.74),(32,.41),(63,1.51),(67,.57),(71,2.72)]:
        rod(obj,y-width*.5,y+width*.5,1.81,GOLD)
    forged(obj,[(0,-66,.1,.14),(0,-60.25,1.85,1.34),(0,-57.51,1.36,1.21)])
    if kind=='staff':
        for s in SIDES:
            a = np.linspace(-pi*.88,pi*.88,38)
            pts = vec(s*10.71*sin(a),86.2-12.5*cos(a),s*1.92*sin(a))
            tube(obj,pts,.94,GOLD,BONE,'gold',8)
            blade(obj,[(s*1.21,71.48,0,1.06),(s*7.1,76.1,.51,2.21),
                       (s*13.71,81.19,.45,1.45),(s*18.23,91.53,.01,.012)],TEAL,BONE,mat='cloth')
            blade(obj,[(s*2.1,71.,.3,.58),(s*6.02,73.31,0,1.1),
                       (s*14.32,76.99,0,.78),(s*17.5,82.,0,.02)],LIGHT,BONE)
            stone(obj,[0,86,0],[4.23,8.74,3.17],BONE,(0,0,s),sides=6)
            rosette(obj,[0,73,2.13*s],4.81,BONE,(0,0,s))
        star(obj,[0,100.63,0],4.58,BONE)
    else:
        forged(obj,[(0,73.4,1.91,1.3),(0,82.02,5.21,2.11),(0,97.43,2.11,1.02),(0,113,.01,.03)])
        for s in SIDES:
            blade(obj,[(0,73,0,1.3),(s*7,76.32,0,1.61),(s*12.43,83,0,.92),
                       (s*11.81,93.1,0,.01)],GOLD,BONE)
            rosette(obj,[0,77,s*1.84],4.63,BONE,(0,0,s))
        forged(obj,[(-10,62,.01,.01),(-9,70,2.84,1.38),(-9,77.42,4.98,1.56),
                    (-14.7,87.6,2.71,.82),(-14.34,97.4,.03,.04)],shade=VIOLET)
    mount(obj)


def bow(obj):
    grip(obj,-9,9)
    for s in SIDES:
        g=path([(0,s*8,0,1.64),(-6,s*18,0,2.32),(-4,s*34,0,1.88),
                (2,s*51,0,1.42),(8,s*59,0,.82),(6,s*67,0,.06)],22)
        tube(obj,g[:,:3],g[:,3],BLUE,BONE,'cloth',9)
        tube(obj,g[:,:3]+vec(.2,0,g[:,3]),.34,GOLD,BONE,'gold',6)
        blade(obj,[(0,s*10,0,.44),(-7,s*17,1,1.7),(-11,s*26,0,1.23),
                   (-10,s*39,0,.03)],GOLD,BONE)
        rosette(obj,[-5,s*19,2.31],4.14,BONE)
    tube(obj,[(8,-59,0),(8,59,0)],.103,LIGHT,BONE,'crystal',5)
    mount(obj)

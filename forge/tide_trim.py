"""Moon-tide palette and small, interchangeable pieces of filigree. Centimetres."""
import numpy as np
from shape import SIDES, TAU, vec, sin, cos, tube, oval, unit, mix, path, surface, grid
from ornament import basis, star, stone, blade

ABYSS = '16162e'
INK = '242244'
NAVY = '273566'
LAPIS = '2850a3'
SEA = '168dc6'
JADE = '26d6d7'
FOAM = 'a1fff6'
SNOW = 'fff9ef'
PEARL = 'ebf2ff'
LILAC = 'a9a9d4'
GOLD = 'f6c77a'
WHITE_GOLD = 'ffedbe'
COPPER = 'a66347'
CORAL = 'fa564c'


def drop(obj, center, size, bind, normal=(0,0,1), color=JADE):
    # Faceted pendant with a tapered point and an off-centre specular chip.
    frame = basis(normal)
    radii = np.array([.02,.37,.45,.32,.012])*size
    y = np.array([-.91,-.28,.16,.54,.79])*size
    u,v = grid(8,4)
    a = TAU*u
    q = vec(sin(a)*radii[:,None],y[:,None],cos(a)*radii[:,None]*.71)
    shades = mix(color,LAPIS,np.clip(.07+.82*v+.09*cos(3*a),0,1))
    p = np.array(center)+q@frame
    surface(obj,p,shades,bind,'crystal',wrap=True)
    for j in [2,6]:
        tube(obj,p[:,j],size*.042,GOLD,bind,n=5)
    star(obj,np.asarray(center)+size*np.array([-.13,.13,.31])@frame,.22*size,bind,normal,FOAM)


def crescent(obj, center, size, bind, normal=(0,0,1), tilt=0.):
    # A swept C-shaped metal channel. The jewel sits in its open space.
    frame=basis(normal)
    a=np.linspace(.34,5.72,28)+tilt
    wide=np.sin(np.linspace(0,np.pi,len(a)))**.83
    p=vec(sin(a),cos(a),.1*sin(a*2))
    line=np.asarray(center)+size*p@frame
    tube(obj,line,size*(.015+.108*wide),GOLD,bind,n=7,front=normal,aspect=.69)
    ridge=np.asarray(center)+size*(p*vec(1.-wide*.12,1.-wide*.12,1.)+[0,0,.056])@frame
    tube(obj,ridge,size*(.014+.032*wide),WHITE_GOLD,bind,n=5,front=normal)
    drop(obj,np.asarray(center)+frame[2]*.32*size,.82*size,bind,normal)
    star(obj,line[4]+frame[2]*.15*size,.45*size,bind,normal,WHITE_GOLD)


def plume(obj, spine, bind, base=SEA, tip=FOAM, normal=(0,0,1), split=True):
    """A curved folded fin. Width is carried in the fourth coordinate."""
    guide=path(spine,13)
    u,t=grid(6,len(guide)-1)
    tangent=unit(np.gradient(guide[:,:3],axis=0))
    side=unit(np.cross(tangent,normal))
    front=unit(np.cross(side,tangent))
    width=np.maximum(.011,guide[:,3:4])
    lateral=u*2-1
    p=guide[:,None,:3]+side[:,None]*(lateral*width)[...,None]
    p+=front[:,None]*((.29-.36*abs(lateral))*width)[...,None]
    color=mix(base,tip,np.clip(t**1.4*.87+.16*(u>.5)+.14*np.cos(lateral*2),0,1))
    surface(obj,p,color,bind,'cloth',flip=True)
    tube(obj,p[:,0],.089,GOLD,bind,n=5)
    if split:
        tube(obj,p[:,3],.068,WHITE_GOLD,bind,n=5)
        tube(obj,p[:,-1],.069,GOLD,bind,n=5)


def cable(obj,points,bind,beads=5,color=GOLD,r=.08):
    curve=path(points,20)
    tube(obj,curve,r,color,bind,'gold',5)
    for k in np.linspace(.1,.9,beads):
        p=curve[round(k*20)]
        oval(obj,p,[.20,.24,.20],WHITE_GOLD,bind,'gold',6,4)
    return curve

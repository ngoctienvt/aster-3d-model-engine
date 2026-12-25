"""Faceted gems and the compass rose motif recur across all wardrobe slots."""
import numpy as np
from shape import SIDES, clip, vec, pi, cos, sin, tube, unit, oval, path, surface, mix, TAU, grid
from palette import GOLD, LIGHT, BRASS, GEM, BLUE, TEAL, NAVY, PEARL, BLACK


def basis(normal):
    front = unit(np.asarray(normal,float))
    right = unit(np.cross([0.,1.,0.],front))
    up = np.cross(front,right)
    return np.array([right,up,front])


def stone(obj,center,radii,bind,normal=(0,0,1),color=GEM,sides=6,trim=True):
    frame = basis(normal)
    rx,ry,rz = radii
    if trim:
        a = np.linspace(0,TAU,sides+1)
        border = vec(rx*sin(a),ry*cos(a),0.)
        tube(obj,center+border@frame, min(rx,ry)*.18,GOLD,bind,'gold',6,front=normal)
    # Ring to a raised, asymmetric central facet.
    u,t = grid(sides,2)
    f = 1-t
    a = u*TAU
    p = vec(sin(a)*rx*f,cos(a)*ry*f+.12*t*ry,rz*(1-f*f))
    c = mix(BLUE,color,.89-.87*(p[...,1]/ry+.26)+.16*sin(3*a)*f)
    surface(obj,center+p@frame,c,bind,'crystal',wrap=True)
    oval(obj,np.asarray(center)+np.array([-.22*rx,.24*ry,.917*rz])@frame,
         [rx*.143,ry*.153,.061],PEARL,bind,'ink',7,4,frame.T)


def star(obj,center,size,bind,normal=(0,0,1),c=GOLD,aspect=.71):
    frame = basis(normal)
    u,t = grid(8,1)
    r = np.where(np.arange(9)%2==0,1,.257)*size*(1-t)
    p = vec(sin(TAU*u)*r*aspect,cos(TAU*u)*r,t*size*.21)
    surface(obj,center+p@frame,c,bind,'gold',wrap=True)


def rosette(obj,center,size,bind,normal=(0,0,1)):
    frame = basis(normal)
    for s in SIDES:
        a = np.array([(0,-.31,.06),(s*.62,-.07,0),(s*1.09,.57,.02),(s*.43,.46,.03),(0,.07,.05)])
        tube(obj,center+size*a@frame,size*.057,GOLD,bind,'gold',6,front=normal)
    star(obj,center,size,bind,normal,LIGHT,.81)
    stone(obj,center+frame[2]*size*.25,(.261*size,.52*size,.19*size),bind,normal,sides=4)


def blade(obj,keys,c,bind,normal=(0,0,1),mat='gold',n=8,steps=9):
    g = path(keys,steps)
    return tube(obj,g[:,:3],np.maximum(.016,g[:,3]),c,bind,mat,n,front=normal,aspect=.38)


def ornaments(obj):
    # Wing and dial on the character's right temple.
    anchor = np.array([-8.94,164.01,5.53])
    normal = (-.81,.01,.68)
    for i in range(4):
        tip = (-10.91-i*.46,171.66-i*2.49,1.03-i)
        blade(obj,[(*anchor,.1),(-9.56,165.12-i*.2,4.07,.67),
                   (-10.19-i*.27,167.58-i*1.35,2.63-i*.78,.83),(*tip,.018)],
              [LIGHT,TEAL,NAVY,GOLD][i],'Head',normal,'gold' if i in [0,3] else 'cloth')
    for i in range(2):
        a = np.linspace(0,TAU,28)
        p = vec((1.83+i*.47)*sin(a),(1.83+i*.47)*cos(a),0)
        tube(obj,anchor+p@basis(normal),.131-i*.054,GOLD,'Head','gold',7,front=normal)
    rosette(obj,anchor+np.array([-.27,0,.24]),2.99,'Head',normal)
    for s in SIDES:
        side = 'L' if s==1 else 'R'
        bind = 'Pendant'+side
        oval(obj,[s*8.65,156.84,1.31],[.51,.52,.49],GOLD,'Head','gold',10,7)
        g = path([(8.65*s,156.84,1.32),(8.98*s,155.73,1.37),
                  (9.05*s,154.26,1.42),(8.95*s,152.84,1.63)],11)
        tube(obj,g,.081,GOLD,bind,'gold',6)
        for i in range(2):
            oval(obj,g[4+5*i],[.24,.27,.24],LIGHT,bind,'gold',8,6)
        stone(obj,[8.95*s,151.9,1.63],[.58,1.4,.42],bind,(.45*s,0,.9),sides=4)
        # A small circlet over the side locks.
        for i in range(2):
            g = path([(8.36*s,162.49+.97*i,6.11),(8.97*s,162.64+i,4.67),
                      (9.49*s,163.37+i,2.75),(9.77*s,164.4+.81*i,-.4),
                      (9.38*s,165.05+.79*i,-3.02),(8.11*s,165.88+i,-5.51)],21)
            tube(obj,g,.135-i*.072,GOLD,'Head','gold',6,front=(s,0,0))
    for j in range(2):
        blade(obj,[(-9.74,163.46,5.67,.51),(-10.54,161.31,4.1,.66),
                   (-10.29,158.88,3.8,.36),(-10.1,155-j*2,3.09+j,.13),
                   (-10.85,152-j*2,3.67+j,.02)],GOLD if j else TEAL,'Head',(-.62,0,.74),'gold' if j else 'cloth')

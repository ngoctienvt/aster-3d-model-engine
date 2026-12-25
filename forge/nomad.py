"""Roomy travelling trousers, foot wraps, split toes and paws for the beastfolk."""
import numpy as np
from shape import (SIDES, TAU, grid, loft, mix, oval, ramp, surface, tube, path,
                   vec, smooth, sin, cos, rz, pi, profile, rgb, clip)
from rig import CORE, limb
from anatomy import ARMS, LEGS, TORSO, section
from armour import wrap
from jacket import fit
from fur import fan
from wolf import strand, FROST, BLUE, INK, DUSK

MIDNIGHT='161a34'
INDIGO='41477b'
WRAP='76604f'
COPPER='c68649'
SAND='f6d99e'


def trousers(o):
    for s in SIDES:
        u,t=grid(48,46)
        angle=TAU*(u-.5)
        y=23.+70.5*t
        # Hang in long folds, gathering at the shin. Flatten the inside seam.
        bulge=ramp(t,(0,1.8),(.034,2.38),(.093,4.41),(.155,5.24),
                    (.31,4.35),(.55,4.6),(.71,4.03),(.92,2.04),(1,.74))
        inside=smooth((-s*sin(angle)-.26)/.71)
        creases=sin(9*angle+2.44*sin(t*4))+cos(4*angle+5*t)*.47
        dart=.76*cos(21*t+2.6*sin(3*angle))*smooth((.46-t)/.32)
        folds=.68*creases+dart+.2*sin(15*angle+21*t)
        gap=.78+(bulge+folds)*(1-inside*smooth((t-.29)/.46))
        p=wrap(LEGS,s,angle,y,gap)
        p[...,1]+=(1.21*cos(4*angle)+.86*cos(3*angle+2))*sin(pi*t)
        p[...,0]+=1.27*s*sin(pi*t)
        dye=mix(MIDNIGHT,INDIGO,.39+.21*creases+.18*dart+.17*cos(angle))
        dye=mix(dye,'202342',smooth((t-.68)/.21)*.54)
        surface(o,p,dye,limb(s,True),'denim',wrap=True)
        for col in [12,36]:
            if (s==1)==(col==36):
                tube(o,p[2:41,col]+[.048*s,0,0],.09,'ac835c',limb(s,True),'leather',n=6)
        for a in [1.16,1.61]:
            # Two woven gold-edged stripes at the outside cuff.
            angle=s*a+.066*sin(np.linspace(0,4,12))
            q=wrap(LEGS,s,angle,np.linspace(21.4,25.3,12),2.27)
            tube(o,q,.142,COPPER,limb(s,True),'gold',n=5)
    # The seat covers the athletic liner when either thigh lifts.
    loft(o,section(TORSO,83.84,103.8,1.38),MIDNIGHT,CORE,'denim',40,19)
    u,v=grid(23,12)
    a=(u-.5)*1.72
    y=75.7+20*v+9.4*abs(2*u-1)**1.6
    p=fit(a,np.maximum(y,84.),2.52)
    p[...,1]=y
    surface(o,p,mix(MIDNIGHT,INDIGO,.29+.17*cos(a*8+v)) ,CORE,'denim')


def footwraps(o):
    for s in SIDES:
        x0=s*13.2
        foot='Foot'+('L' if s>0 else 'R')
        bind=limb(s,True)
        def rows(values):
            return [(y,w,d,z,x0) for y,w,d,z in values]
        sole=loft(o,rows([(0.,4.73,10.6,5.24),(.43,5.44,11.39,5.25),
                       (1.79,5.41,11.33,5.24),(2.16,5.18,11.17,5.17)]),
                  '252438',foot,'leather',36)
        oval(o,(x0,.68,5.24),(5.03,.68,11.07),'211f33',foot,'leather',30,12)
        tube(o,sole[-1],.19,WRAP,foot,'leather',n=6,front=(0,1,0))
        p=loft(o,rows([(1.99,5.22,10.63,5.17),(4.,5.16,10.46,5.),
                       (5.68,4.77,9.42,4.11),(7.32,4.32,7.63,2.64),(10.6,3.89,4.6,.17),
                       (14.,3.62,4.37,.01)]),'36334c',foot,'leather',32,14)
        for j in [-1,0,1]:
            x=x0+j*2.97
            z=12.04-1.53*abs(j)
            oval(o,(x,3.98,z),(2.23,2.22,4.16),'ebe8dc',foot,'fur',16,10)
            strand(o,[(x,4.,z+2.94),(x,3.64,z+3.96),(x+.09*j,2.6,z+4.83)],
                   .81,[DUSK,INK],foot,.69,'leather')
        for y in [6.62,7.89]:
            tube(o,[(x0-4.53,3.67,y+1.6),(x0-3.1,6.64,y+.9),(x0,7.44,y),
                    (x0+3.1,6.64,y-.42),(x0+4.6,3.67,y-1.11)],.61,COPPER if y<7 else WRAP,
                 foot,'leather',steps=18,n=7)
        loft(o,section(LEGS,8.,27.,1.47,s),'423948',bind,'leather',32,16)
        for j in range(5):
            u,t=grid(32,5)
            a=TAU*(u-.5)
            y=9.+3.1*j+4.13*t+1.27*sin(a+j*1.24)
            p=wrap(LEGS,s,a,y,1.59+.32*sin(t*pi)+.17*j)
            surface(o,p,mix('5a4641','a27854',.31+.39*t+.12*cos(4*a)),bind,'leather',wrap=True)
            tube(o,p[-1],.099,SAND if j==4 else 'c59967',bind,'leather',n=6,front=(0,1,0))
        for i in range(9):
            a=i*TAU/9
            b=wrap(LEGS,s,a,25.86,2.)
            strand(o,[b+[0,1.,0],b+np.array([sin(a),-.52,cos(a)])*1.54,
                      b+np.array([sin(a)*1.91,-3.12-.62*sin(i*1.5),cos(a)*1.91])],
                   1.92,[BLUE,FROST],bind,.86)


def gloves(o,s):
    # Reuse the fingers' wrap arcs so claws and palms grip the same weapons.
    bind='Wrist'+('L' if s>0 else 'R')
    loft(o,[(77.17,1.98,3.87,3.48,26.85*s),(80,2.42,4.39,3.66,26.76*s),
            (83.18,2.46,3.83,3.15,26.4*s),(87.1,2.62,2.73,2.64,26.14*s)],
         '495273',bind,'skin',20,10)
    for i,(z,l) in enumerate([(6.1,6.9),(4.26,7.57),(2.32,7.13),(.64,5.7),(7.06,3.4)]):
        if i==4:
            keys=[(25.8*s,84.,4.2,1.43),(25.24*s,82.,6.2,1.49),(24.7*s,80.,7.35,1.25),
                  (24.3*s,77.75,7.89,1.02),(23.67*s,76.22,8.1,.04)]
        else:
            y=79.23-.21*i
            keys=[(s*26.97,y+1.2,z,1.17),(s*27.12,y-1,z,1.21),
                  (s*(26.81-i*.21),y-l*.56,z+.22,1.14),(s*(26.02-i*.32),y-l+.72,z+.41,.86),
                  (s*(25.17-i*.34),y-l,z+.55,.66),(s*(24.22-i*.34),y-l-.65,z+.58,.024)]
        g=path(keys,11)
        c=mix('59627c',FROST,smooth((np.linspace(0,1,len(g))-.44)/.11))
        c[-3:]=rgb('263551')
        o.fingers.append((s,i,len(o.surfaces['skin'])))
        tube(o,g[:,:3],g[:,3],c[:,None,:],bind,'skin',9 if i==4 else 8)

def sleeves(o):
    for s in SIDES:
        bind=limb(s)
        u,v=grid(36,32)
        a=TAU*(u-.5)
        y=85.+56.8*v
        pad=ramp(v,(0,1.2),(.32,1.12),(.44,2.),(.55,2.76),(.84,2.04),(1,.35))
        pad+=.45*cos(7*a+v*12)*smooth((v-.32)/.23)*smooth((1-v)/.16)
        p=wrap(ARMS,s,a,y,pad)
        col=mix('1b223e','525d86',.42+.18*sin(6*a+v*14)+.17*v)
        surface(o,p,col,bind,'denim',wrap=True)
        for y0,h,pad in [(85.14,2.45,1.82),(86.19,14.2,1.61),(99.9,2.3,1.97),(102.2,4.32,2.46)]:
            u,t=grid(28,6)
            a=TAU*(u-.5)
            y=y0+h*t+min(.86,y0-85.)*s*cos(a+1.1)
            q=wrap(ARMS,s,a,y,pad+.15*sin(pi*t))
            surface(o,q,mix('482d38','8a5039',.35+.34*t+.21*cos(a*5)),bind,'leather',wrap=True)
            for line in [q[0],q[-1]]:
                tube(o,line,.16,COPPER,bind,'gold',n=6,front=(0,1,0))
        for i in range(3):
            a=s*(.13+.42*i)
            y=np.linspace(88.9,98,9)
            tube(o,wrap(ARMS,s,a,y,1.89),.081,'c79461',bind,'leather',n=5)
        # Fur flows around and over the shoulder instead of terminating at a ring.
        for i in range(9):
            a=(-1.77+i*.46)*s
            x,z=cos(a)*s,sin(a)
            base=np.array([s*16.7,138.,0.])
            start=base+np.array([x*2,2.,z*2])
            mid=base+np.array([x*5.83,.84+.77*cos(i*1.4),z*6.21])
            tip=base+np.array([x*9.46+1.87*s,-5.5-2.51*cos(i*4.06),z*9.05-2.4])
            fan(o,start,mid,tip,2.93+.34*cos(i),('95abc7',FROST),(x,.75,z),bind,i+4)
        oval(o,[17.*s,138.,0.],[6.34,5.11,6.4],'b1c7db',bind,'fur',24,14)
        gloves(o,s)


def vest(o):
    u,v=grid(64,37)
    a=TAU*(u-.5)
    y=92.+51.1*v
    y-=4.*smooth((.26-v)/.26)*cos(2*a)
    p=fit(a,y,1.31+.14*sin(a*16+v*8)+.21*sin(3*a+v*30))
    dye=mix('212136','42547a',.3+.14*cos(a*10+v*3)+.25*v)
    surface(o,p,dye,CORE,'denim',wrap=True)
    for side in SIDES:
        u,v=grid(26,29)
        a=(.05+u*2.81)*side
        y=92.+v*50.-4*cos(a*2)*(1-v)
        p=fit(a,y,2.24+.27*cos(a*8+v*4)+.26*cos(a*4+v*27))
        c=mix('1e284c','42568a',.49+.19*cos(6*a+v*17)+.23*sin(v*6))
        surface(o,p,c,CORE,'denim',flip=side<0)
        for edge in (p[0],p[:,0],p[:,-1]):
            tube(o,edge,.162,COPPER,CORE,'gold',n=6)
        # Coat tails with a woven inset, secured beneath the waist band.
        hem=limb(side,True)
        u,v=grid(16,19)
        a=side*(.22+u*1.21+.26*(1-v))
        y=75.1+26.*v+7.*abs(2*u-1)**1.45+2.6*side
        p=fit(a,np.maximum(89.,y),2.85+4.42*(1-v)+.62*cos(u*9.4+v))
        p[...,1]=y
        p[...,2]+=1.89*(1-v)
        c=mix('15203a','434983',.44+.29*v+.2*sin(u*16))
        surface(o,p,c,hem,'denim',flip=side<0)
        for row in (p[0],p[:,0],p[:,-1]):
            tube(o,row,.115,COPPER,hem,'gold',n=6)
        tube(o,p[2],.22,'9a3731',hem,'leather',n=6)
        # Wide folded lapels cross over the sternum.
        u,v=grid(9,24)
        a=side*(-.49+1.15*v+u*.44)
        y=108.+30.6*v+.94*u
        q=fit(a,y,3.5+.39*side+.29*sin(pi*u))
        surface(o,q,mix('4b1d31','a64236',.33+.39*u+.18*v),CORE,'leather',flip=side<0)
        for j in (0,1,-1):
            tube(o,q[:,j],.088 if j==1 else .172,SAND if j!=1 else COPPER,CORE,'gold',n=6)
    for i in range(3):
        u,v=grid(54,7)
        a=TAU*(u-.5)
        y=96.14+i*3.03+4.26*v+1.62*sin(a+1.4*i)
        p=fit(a,y,3.58+.48*i+.31*cos(pi*v-.4))
        c=mix('491f29','97553d',.56+.13*sin(a*7)+.2*v)
        surface(o,p,c,CORE,'leather',wrap=True)
        tube(o,p[-1],.13,'e7bc7c',CORE,'leather',n=6,front=(0,1,0))
    for s in SIDES:
        tube(o,[(0,97.01,15.6),(s*4.86,101.6,15.4),(0,106.,15.23)],
             .59,'d99e51',CORE,'gold',n=8,steps=9)
    oval(o,(0,101.57,15.15),(2.46,2.63,1.16),'369698',CORE,'crystal',18,10)
    for i in range(4):
        oval(o,fit(.86,109.+i*5.6,3.12),(.62,.61,.44),COPPER,CORE,'gold',12,7)

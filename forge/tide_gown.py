"""Layered skirt, paired swallow-tail trains, moonstone hip clasp and pearl boots."""
import numpy as np
from shape import SIDES, TAU, pi, cos, sin, vec, smooth, clip, grid, loft, tube, oval, surface, path, mix
from rig import CORE, limb
from jacket import fit
from anatomy import LEGS, section
from armour import wrap
from skirt import hem_weights, pleat
from ornament import star, stone, blade
from tide_coat import silver, STEEL, RIM, DUSK
from tide_trim import PEARL, GOLD, FOAM, LAPIS, WHITE_GOLD, NAVY, drop, cable, plume


def cinch(obj):
    # Folded satin belt and silver cords sit over the roots of both the skirt and train.
    u,v=grid(40,6)
    a=(u-.5)*TAU
    y=100.21+2.76*sin(a*1.51)**2-2.08*cos(a)+v*5.23
    p=fit(a,y,3.+.35*sin(pi*v))
    c=mix('384775','b2dffa',clip(.22+.21*cos(6*a+v*3)+.32*v,0.,1.))
    surface(obj,p,c,CORE,'satin',wrap=True)
    for i in (0,1,5,6):
        silver(obj,p[i],.137 if i in (0,6) else .084,CORE,GOLD if i in (1,5) else RIM)
    for s in SIDES:
        t=np.linspace(0,1,20)
        a=s*(.03+1.39*t)
        for j in (0,1):
            y=102.72+2.64*t-(7.03+j*2.7)*sin(t*pi)
            points=fit(a,y,5.46+.46*j)
            silver(obj,points,.11,CORE,WHITE_GOLD if j else PEARL)
            for i in [4,8,12,16]:
                oval(obj,points[i],[.21,.28,.21],FOAM,CORE,'filigree',5,4)
        center=fit(s*1.31,104.17,3.89)
        stone(obj,center,[1.34,2.27,.59],CORE,(s,.04,.22),FOAM,4)
        plume(obj,[(.12*s,102.44,13.68,.13),(s*1.97,103.34,14.13,1.14),
                   (s*4.61,105.37,12.86,1.17),(s*6.37,108.92,11.49,.02)],CORE,NAVY,PEARL)
        plume(obj,[(.15*s,102.14,13.77,.13),(s*2.16,101.84,14.49,1.31),
                   (s*3.33,100.85,14.18,.92),(s*4.17,99.16,13.92,.02)],CORE,LAPIS,FOAM,split=False)
    drop(obj,[0.,102.14,14.73],2.67,CORE,color=FOAM)
    for y,size in [(99.02,1.1),(96.94,.74),(94.65,1.17)]:
        star(obj,[0.,y,14.61],size,hem_weights,(0,0,1),WHITE_GOLD)


def skirt(obj):
    u,v=grid(48,12)
    a=(u-.5)*TAU
    hem=68.5+2.68*cos(a)-1.07*cos(a*8.)
    y=hem+(104.2-hem)*v
    under=pleat(a,y)
    c=mix('344375','8caee9',clip(.15+.54*(1-v)+.117*cos(16*a),0.,1.))
    surface(obj,under,c,hem_weights,'satin',wrap=True)
    for step,col in [(0,RIM),(1,FOAM)]:
        silver(obj,under[step],.113,hem_weights,col)
    # Overlapping asymmetric petals are narrow at the waist and scalloped at the hem.
    for j in range(8):
        u,v=grid(11,11)
        k=j*pi/4.
        tip=[62.7,70.5,62.8,60.1,59.4,60.,62.2,70.5][j]
        r=2.*u-1.
        y0=tip+(6.68+2.37*cos(k))*abs(r)**1.68+2.15*r*sin(k)
        y=y0+(104.81-y0)*v
        a=k+r*(.457-.047*v)+sin(k)*(.146+.057*r)*(1.-v)
        ridge=(.99+.48*cos(u*TAU*2.))*smooth(1.56-v)
        q=pleat(a,y,1.17+ridge+.44*(j%2))
        bright=clip(.43+.2*cos(k)+.16*(1-v)+.146*sin(u*14.+v)+.08*cos(4*a),0.,1.)
        c=mix('39508a','f8fbff',bright)
        c=mix(c,'8aeaff',.32*smooth((.34-v)*3.8))
        surface(obj,q,c,hem_weights,'tide-brocade' if j%2==0 else 'satin',vec(u,v))
        for line in [q[0],q[:,0]]:
            silver(obj,line,.122,hem_weights)
        silver(obj,q[1],.052,hem_weights,PEARL)
        if j%2:
            star(obj,q[3,5],1.72,hem_weights,(sin(k),.14,cos(k)),WHITE_GOLD)
    for s in SIDES:
        u,v=grid(11,8)
        a=s*(.23+u*1.41+.31*(1-v))
        low=83.-6.54*sin(pi*u)+4.32*cos(4*pi*u)
        y=low+(104.13-low)*v
        q=pleat(a,y,2.85+1.33*(1.-v)+.63*sin(pi*u*7)*(1-v))
        surface(obj,q,mix('8696c5','e4f3ff',.38+.24*cos(u*21.99)+.13*v),hem_weights,'satin',flip=s<0)
        silver(obj,q[0],.13,hem_weights)
        silver(obj,q[:,0],.087,hem_weights,GOLD)


def train(obj):
    for s in SIDES:
        side='L' if s==1 else 'R'
        bind=[(59,'Hem'+side),(80,'Tail'+side),(90,'Tail'+side),(102,'Hips')]
        # Fold the panels lengthwise. Bias the lower hem back to clear the walk cycle.
        u,v=grid(18,16)
        k=1.-v
        a=1.04+2.14*u+k*(.18-.27*u+.071*sin(k*7.1))
        tip=16.38+43.61*(2*u-1.)**2+8.1*sin(3*pi*u+.68*s)-1.64*s
        y=tip+(103.78-tip)*v
        t=(104.-y)/85.
        fold=sin(26*u+4*t)*(1.17+1.77*t)
        w=17.07+27.41*t+5.32*sin(pi*t)+fold
        z=(13.62+9.1*t+fold)*cos(a)-31.3*t
        q=vec(s*(w*sin(a)+4.31*t),y,z)
        bright=clip(.41+.169*fold+.25*v+.085*sin(12.2*u),0,1)
        c=mix('102352','568ed7',bright)
        c=mix(c,'c7e8ff',smooth((v-.36)*1.52)*.88)
        c=mix(c,'67eaff',smooth((.21-v)*5.)*.69)
        surface(obj,q,c,bind,'tide-brocade',vec(u*2,v),flip=s<0)
        for line in (q[0],q[:,0],q[:,-1],q[1]):
            silver(obj,line,.112,bind,'afe4ff')
        for i in [3,7,12,16]:
            star(obj,q[2,i],1.48,bind,(s*.66,.1,-.81),PEARL)
        plume(obj,[(s*16.13,101.19,-2.71,.72),(s*22.53,88.6,-8.41,3.24),
                   (s*28.87,69.42,-12.62,3.05),(s*32.44,46.61,-17.22,2.15),
                   (s*37.88,28.41,-14.93,1.53),(s*44.81,23.52,-11.76,.02)],bind,
              LAPIS,'8bfbff',normal=(s*.56,.1,1),split=False)


def boots(obj):
    for s in SIDES:
        bone='Foot'+('L' if s==1 else 'R')
        bind=limb(s,True)
        base=[(0.,4.08,9.68,4.94,13.2*s),(.43,4.34,10.28,4.94,13.2*s),
              (1.43,4.37,10.46,4.94,13.2*s),(1.92,4.31,10.42,4.94,13.2*s)]
        sole=loft(obj,base,DUSK,bone,'satin',18)
        oval(obj,[13.2*s,.32,4.94],[4.13,.34,9.96],DUSK,bone,'satin',12,5)
        silver(obj,sole[-1],.119,bone,GOLD)
        shape=[base[-1],(3.18,4.39,10.34,4.95,13.21*s),(5.11,4.23,9.56,4.24,13.21*s),
               (6.91,3.9,6.97,2.11,13.2*s),(8.28,3.67,4.94,.6,13.15*s),
               (10.51,3.66,4.29,-.02,13.11*s),(13.31,3.47,4.03,-.21,12.93*s)]
        loft(obj,shape,lambda p,a,y:mix('47558b',PEARL,.54+.32*cos(4*a)),bind,'satin',18,10)
        loft(obj,section(LEGS,10.31,36.86,.37,s),lambda p,a,y:
             mix('526299',PEARL,.45+.37*cos(a*3.)-.16*sin(y*.32)),bind,'satin',20,11)
        for j in SIDES:
            t=np.linspace(0.,1.,22)
            y=10.08+28.51*t
            p=wrap(LEGS,s,j*(t*7.06-.31),y,.72)
            silver(obj,p,.22,bind,STEEL)
            silver(obj,p+[0.,0.,.13],.079,bind,RIM)
            blade(obj,[(13.21*s,3.01,15.31,.118),(13.21*s+1.32*j,5.03,13.24,.22),
                       (13.12*s+2.31*j,6.92,8.83,.17),(13.12*s+3.22*j,8.94,2.91,.08)],
                  WHITE_GOLD,bone,(0.,1.,0.),'filigree',5)
        u,v=grid(20,6)
        a=(u-.5)*TAU
        y=33.52+v*(5.56+3.43*cos(a)+1.32*sin(a*4.))
        q=wrap(LEGS,s,a,y,.87+1.14*v**2)
        surface(obj,q,mix('334174','82cefa',.2+.61*v),bind,'satin',wrap=True)
        silver(obj,q[-1],.134,bind)
        silver(obj,q[0],.14,bind)
        drop(obj,wrap(LEGS,s,.21*s,36.9,1.86),1.83,bind,color=FOAM)

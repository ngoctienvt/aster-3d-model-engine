"""Sculpted swept hair, pin curls and independent facial accessories in head space."""
import numpy as np
from shape import SIDES, grid, vec, mix, sin, cos, pi, TAU, smooth, surface, oval, tube, path
from tresses import lock
from palette import HAIR_BASE, HAIR_SHADE, GOLD, BRASS, LIGHT, NAVY
from ornament import stone, star


def swept(obj):
    tied = obj.name=='coiled'
    # Raise the hairline above the brows. Layer the front wave over a separate skull cap.
    u,t = grid(56,28)
    a = (u-.5)*TAU
    ang = .001+(1-t)*(2.57-1.14*smooth((cos(a)+.07)/.81))
    ang += .071*cos(a*3.16-.4)*smooth((cos(a)-.04)/.8)*(1.-t)**2
    ang += .025*sin(19*a)*smooth((cos(a)-.04)/.8)*(1.-t)**3
    edge = .26*cos(a*22+.71*t)*sin(ang)**2
    p = vec((9.02+edge)*sin(a)*sin(ang),162.94+11.61*cos(ang)+.26*cos(a*3),
            -.75+(10.98+edge)*cos(a)*sin(ang))
    surface(obj,p,mix(HAIR_SHADE,HAIR_BASE,.33+.51*t+.091*cos(27*a+t)), 'Head','hair',
            vec(sin(a*9),1-t),wrap=True)
    for side in SIDES:
        for j in range(9):
            k = j/8
            t = np.linspace(.19,1.,19)
            a = .69+2.39*k+.32*t
            theta = t*(2.24-.39*cos(a)+.2*cos(1.61*j))
            x = side*9.24*sin(a)*sin(theta)
            z = 10.58*cos(a)*sin(theta)-.77
            y = 163.4+11.8*cos(theta)
            w = 2.57*sin(t*pi)**.58+.1
            pts = np.stack([x,y,z,w,.46*w],axis=1)
            lock(obj,pts,(cos(a[-1]),0,-side*sin(a[-1])),m=18,n=9,shade=.093*k)
        # Neatly tapered hair before and behind the ear.
        lock(obj,[(6.21*side,170,5.23,.43,.39),(7.91*side,165.2,5.48,1.55,.63),
                  (8.23*side,161.17,4.32,1.19,.65),(7.93*side,157.66,4.01,.87,.42),
                  (8.23*side,154.13 if tied else 156.72,3.54,.03,.02)],(.5,0,-side),m=17)
        for i in range(6):
            k = i/5.
            start = 2.1 if not tied else 0.
            keys = [(start+side*(.1+k),165.61+3.04*k,9.48-2.37*k,.37,.37),
                    (start+side*(1.78+k*2.36),167.1+4.36*k,10.72-3.11*k,1.19,.92),
                    (side*(6.64-1.28*k),165.83+7.18*k,8.11-3.91*k,1.73,1.02),
                    (side*(8.61-.87*k),163.71+7.22*k,5.53-5.16*k,1.21,.85),
                    (side*8.56,164.1+3.21*k,1.24-6.7*k,.42,.62),
                    (side*7.33,164.51,-4.31-3*k,.02,.02)]
            if not tied and side<0:
                keys[1]=(start-1.51-2.1*k,168.1+5.78*k,11.06-4.26*k,1.72,1.01)
                keys[2]=(-5.42-.74*k,166.6+7.31*k,9.78-5.23*k,1.69,1.25)
            lock(obj,keys,(0.,1.,.13),m=23,n=12,shade=.062*(1.-k))
        for i in range(3):
            x=side*(1.1+2.23*i)
            lock(obj,[(x*.21,174.19,.31,.59,.39),(x*.68,172.4,-5.2,2.21,1.04),
                      (x,167.3,-10.14+i*.61,2.62,1.02),(x,159,-10.66+i*.68,2.46,.98),
                      (x*1.21,154.62+i,-8.94,.95,.57),(x*.82,152.36+i,-7.11,.03,.02)],shade=.082*i)
    if tied:
        oval(obj,[0.,171.16,-9.73],[6.27,6.63,6.21],HAIR_SHADE,'Head','hair',26,14)
        for j in range(12):
            a=j*pi/6
            x,z=sin(a),cos(a)
            lock(obj,[(.21,175.1,-9,.15,.15),(x*4.66,176.1,-10+3.78*z,2.36,1.04),
                      (x*6.42,171.71,-10+6.51*z,2.21,1.21),(x*4.32,167.1,-10+4.19*z,2.11,.86),
                      (.45,165.61,-9.41,.11,.11)],(z,0,-x),m=18,n=11,shade=.05*cos(3*a))
        tube(obj,[(-11.81,168.1,-9.1),(10.31,175.39,-8.39)],.245,GOLD,'Head','gold',8)
        for s in SIDES:
            stone(obj,[s*10.63,171.93+s*3.6,-8.34],[1.32,1.92,.93],'Head',(0,0,1),NAVY,6)
    else:
        lock(obj,[(1.69,169.58,8.34,.42,.38),(.51,169.93,10.62,1.12,.78),
                  (-1.34,167.36,11.6,1.07,.64),(-1.37,164.34,10.62,.43,.29),
                  (-.56,162.54,10.19,.02,.01)],m=22)


def glasses(obj):
    for s in SIDES:
        a = np.linspace(0.,TAU,39)
        x=3.71+2.86*cos(a)
        y=159.31+2.09*sin(a)
        z=11.07-.048*x*x
        tube(obj,vec(s*x,y,z),.077,GOLD,'Head','gold',7)
        bridge = [(6.49*s,159.36,9.13),(7.51*s,159.61,7.39),(8.36*s,159.12,2.11),(8.28*s,158.95,.42)]
        tube(obj,path(bridge,18),.112,BRASS,'Head','gold',7,front=(0,1,0))
        oval(obj,[s*6.48,159.34,9.14],[.29,.23,.22],LIGHT,'Head','gold',8,6)
    tube(obj,path([(-.92,159.71,11.12),(0,160.2,11.33),(.92,159.71,11.12)],10),.106,GOLD,'Head','gold',7)


def beard(obj):
    # Moustache and soft pointed goatee tucked around the jaw, clear of the lips.
    for s in SIDES:
        for j in range(3):
            k=j/2
            lock(obj,[(.15*s,155.12-.16*k,9.17,.11,.12),
                      (1.58*s,154.91-.66*k,9.71, .58,.45),
                      (3.23*s,154.32-.75*k,9.08,.74,.44),
                      (4.06*s,153.76-1.42*k,8.37,.43,.35),
                      (5.24*s,154.12-1.82*k,7.46,.02,.02)],(0,1,0),shade=.13*k)
        for j in range(6):
            k=j/5.
            x=s*(.42+6.29*k)
            lock(obj,[(x*1.12,151.29+6.1*k,7.63-4.32*k*k,.14,.17),
                      (x,150.64+3.9*k,8.46-3.7*k*k,1.61,.68),
                      (x*.91,148.71+3.87*k,8.47-3.19*k*k,1.44,.96),
                      (x*.61,146.09+3.98*k,7.8-1.69*k,1.24,.96),
                      (x*.68,143.32+5.51*k+.77*sin(j),8.71-1.12*k,.04,.03)],
                 (1,0,-s*k),m=18,n=10,shade=.16*k)
    lock(obj,[(0,152.58,8.21,.21,.12),(0,151.11,8.92,1.76,.64),(-.24,147.61,9.01,1.58,.7),
              (.53,144.16,9.32,.93,.42),(.61,142.44,8.87,.019,.017)],shade=-.11)

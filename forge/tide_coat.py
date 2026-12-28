"""Moonlit organza, high silver torc and flutter sleeves for the tide wardrobe."""
import numpy as np
from shape import SIDES, grid, vec, sin, cos, pi, mix, smooth, tube, oval, loft, surface, path, clip, unit
from armour import wrap
from anatomy import ARMS, section
from jacket import fit
from rig import CORE, limb
from ornament import star, stone
from tide_trim import GOLD, WHITE_GOLD, PEARL, SNOW, NAVY, LAPIS, FOAM, drop

STEEL='7183a4'
RIM='bacffa'
DUSK='39396a'


def silver(obj,p,r,bind=CORE,color=RIM):
    tube(obj,p,r,color,bind,'filigree',5)


def collar(obj):
    # Herringbone torc. The metal and the neck share the same NeckWidth field.
    u,v=grid(36,5)
    a=(u-.5)*2*pi
    y=149.37+v*1.74+1.28*smooth(abs(a)/.99)
    p=fit(a,y,.29+.1*sin(v*pi))
    c=mix('293352','8e9db4',clip(.44+.33*v+.14*cos(a*7),0,1))
    surface(obj,p,c,CORE,'filigree',wrap=True)
    for i,r,col in [(0,.091,'464a6a'),(1,.052,RIM),(4,.052,STEEL),(5,.090,RIM)]:
        silver(obj,p[i],r,CORE,col)
    for s in SIDES:
        curve=path([(s*.24,149.98,4.58,.23),(s*.97,148.26,4.97,.51),
                    (s*1.66,145.97,5.21,.73),(s*2.51,145.12,5.67,.74),
                    (s*2.2,143.76,6.04,.051)],12)
        axis=unit(np.cross(np.gradient(curve[:,:3],axis=0),[0,0,1.]))
        u,v=grid(6,12)
        q=curve[:,None,:3]+axis[:,None]*((2*u-1)*curve[:,3:4])[...,None]
        q[...,2]+=.15*sin(pi*u)
        surface(obj,q,mix('293460','9aaec7',.37+.23*sin(u*5.64)+.24*(1-v)),CORE,'filigree',flip=True)
        for i in [0,6]:
            silver(obj,q[:,i],.11,CORE,'536182')
            silver(obj,q[:,i]+[0,0,.076],.059)
        silver(obj,q[:,4]+[0,0,.031],.044,CORE,'bacce6')
    oval(obj,[0.,150.16,4.82],[.78,1.04,.32],'494b70',CORE,'filigree',10,6)
    oval(obj,[0.,150.16,5.05],[.56,.81,.3],'c39d5c',CORE,'filigree',10,6)
    oval(obj,[-.08,150.29,5.28],[.26,.36,.087],WHITE_GOLD,CORE,'filigree',6,4)
    # Back fastening, facing away from the camera.
    stone(obj,[0,151.8,-4.98],[.64,1.02,.37],CORE,(0,0,-1),FOAM,4)


def bodice(obj):
    u,v=grid(40,20)
    a=(u-.5)*2*pi
    y=98.+v*(41.95+.55*cos(4*a))
    p=fit(a,y,.55)
    glint=.81-.17*cos(4*a)-.34*(1.-v)**3+.23*smooth((v-.68)/.21)
    c=mix('51649f','f1f5ff',clip(glint,.1,1))
    surface(obj,p,c,CORE,'satin',wrap=True)
    for line in [p[-1],p[0]]:
        silver(obj,line,.13)
    # Narrow silver neckline, with the edge raised where it meets each shoulder.
    for s in SIDES:
        q=path([(s*1.42,141.84,1.49),(s*.83,141.79,1.16),(s*.48,140.31,1.3),
                (s*.38,136.68,1.91),(s*.22,133.35,2.89)],14)
        strap=fit(q[:,0],q[:,1],q[:,2])
        silver(obj,strap,.231,CORE,'7b849c')
        silver(obj,strap+[0.,0.,.14],.122)
    for s in SIDES:
        # The over-bodice descends to a point at centre front.
        u,v=grid(14,16)
        a=s*(.048+.23*sin(pi*v)**2+u*(1.35-.37*v)+.35*v**4)
        y0=99.9+6.9*u+4.1*sin(u*pi)
        y=y0+(139.71-2.81*u+2.1*sin(u*pi)-y0)*v
        q=fit(a,y,1.08+.24*sin(pi*u))
        c=mix('3d538a','f4f7ff',clip(.28+.66*v-.21*u+.135*cos(u*13.),.04,1))
        surface(obj,q,c,CORE,'tide-brocade',vec(u,v),flip=s<0)
        for line in [q[:,0],q[:,-1],q[-1]]:
            silver(obj,line,.146)
        # Laminate three pleated scallops over the front, tapering back onto the ribs.
        for k in range(3):
            u,v=grid(11,8)
            a=s*(.084+u*1.22+.26*v+.13*k)
            y0=115.7+4.66*k+11.3*(u-.6)**2-3.*sin(pi*u)
            y=y0+(137.51+1.38*k-3.06*u-y0)*v
            q=fit(a,y,1.57+.28*k+(.58+.32*cos(u*pi*8))*(1-v))
            val=clip(.55+.22*cos(u*pi*8.)+.19*v-.38*(1.-v)**2+.06*k,0,1)
            surface(obj,q,mix('5d719c',PEARL,val),CORE,'satin',flip=s<0)
            silver(obj,q[0],.12,CORE,'c4dafe')
            silver(obj,q[:,0],.104,CORE,'839ac3')
        # Narrow dark side gussets continue into the back lacing.
        u,v=grid(12,13)
        a=s*(1.56+u*1.58+.23*v*(1-u))
        y=102.+v*(33.69+4.21*cos(u*pi*1.58))
        q=fit(a,y,1.77+.14*cos(u*pi*4))
        surface(obj,q,mix(DUSK,'7ab6ee',.31+.22*sin(u*pi*4)+.34*v),CORE,'tide-brocade',flip=s<0)
        silver(obj,q[:,0],.14)
        silver(obj,q[-1],.11)
        # Thin shoulder straps trace the torso and disappear into the ruffle.
        for width,pad,col in [(.246,1.57,STEEL),(.105,1.76,RIM)]:
            strap=path([(s*.381,129.),(s*.48,137.),(s*.68,141.35),(s*1.19,142.1),
                        (s*1.76,142.1),(s*2.36,140.31),(s*2.73,135.)],18)
            silver(obj,fit(strap[:,0],strap[:,1],pad),width,CORE,col)
        center=fit(.46*s,137.91,2.22)
        oval(obj,center,[.91,.97,.69],STEEL,CORE,'filigree',8,5)
        oval(obj,center+[0.,0.,.39],[.65,.69,.51],GOLD,CORE,'filigree',8,5)
    # Constellation on the sternum. Place the shards on the actual profile.
    bridge=path([(0,144.2),(0,141.51),(0,138.2),(0,132.7),(0,125.77),(0,114)],18)
    silver(obj,fit(bridge[:,0],bridge[:,1],1.11),.064,CORE,'e1e7ff')
    for y,size in [(141.11,.61),(139.03,.31),(135.26,1.68),(129.6,.68),(124.61,1.1),(118.87,.52)]:
        center=fit(0.,y,1.39)
        star(obj,center,1.33*size,CORE,(0,0,1),'71a5ff',.46)
        star(obj,center+[0,0,.16],.92*size,CORE,(0,0,1),'d2feff',.31)
    drop(obj,fit(0.,108.15,3.14),2.17,CORE,color='55eaff')


def sleeves(obj):
    for s in SIDES:
        bind=limb(s)
        # Two folded petals standing proud of the shoulder, fastened at the strap.
        for k in (0,1):
            u,v=grid(16,10)
            a=pi*(u-.5)*1.37
            width=(4.92+2.8*v)*(.88+.12*cos(pi*2*u))
            x=s*(11.82+width*cos(a)+.58*k-1.26*v**4-1.26*sin(pi*u*2.))
            y=132.7+v*(11.72+1.69*cos(a*1.32)+.51*s)-2.15*k+2.23*(1.-v)*sin(a)
            z=1.1+8.51*sin(a)-v*1.02+.52*k
            fold=.67*sin(u*7*pi+.64)*(.28+.72*v)+.19*cos(u*18*pi)
            q=vec(x+fold*s*cos(a),y,z+fold*sin(a))
            color=mix('425888','edf6ff',clip(.4+.20*v-.19*k+.187*cos(u*7*pi+.68)+.061*sin(19*u*pi),0,1))
            surface(obj,q,color,bind,'satin',flip=s>0)
            silver(obj,q[-1],.107,bind)
        # Slim upper-arm cuffs and separate flared gauntlets.
        for y,h in [(123.,2.7),(121.2,.71)]:
            q=loft(obj,section(ARMS,y,y+h,.51,s),PEARL,bind,'satin',18,3)
            for line in [q[0],q[-1]]:
                silver(obj,line,.102,bind,GOLD if y>122 else RIM)
        u,v=grid(22,11)
        a=(u-.5)*pi*2
        y=85.2+v*(21.9+2.88*sin(a)*s+2.1*cos(a*2.))
        q=wrap(ARMS,s,a,y,.58+1.16*v**2+.32*cos(6*a)*v)
        c=mix('415297','dcecff',.26+.56*v+.078*cos(8*a))
        surface(obj,q,c,bind,'tide-brocade',vec(2*u,v),wrap=True)
        for line in [q[0],q[-1],q[-2]]:
            silver(obj,line,.117,bind)
        gem=wrap(ARMS,s,.56*s,90.02,1.08)
        stone(obj,gem,[.95,1.78,.53],bind,(.48*s,0.,1.),FOAM,4)

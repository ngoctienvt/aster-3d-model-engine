"""Aster snow wolf. Markings, eyelids and muzzle are attached in skull space."""
import numpy as np
from fur import lock, fan
from shape import (SIDES, TAU, grid, loft, mix, oval, ramp, surface, tube, path,
                   vec, smooth, sin, cos, rz, pi, profile, rgb, clip)


FROST='fcfaf2'
BLUE='a4bcd3'
INK='17223e'
DUSK='495978'
SKULL=[(148.1,.18,.15,3.),(148.9,5.,5.2,3.3),(151,8.1,8.3,2.2),
       (154,10.3,10.,1.),(158,11.4,10.4,.4),(161.5,11.45,10.5,.25),
       (165.5,10.33,9.8,-.2),(169,8.2,8.,-.4),(172,4.79,5.,-.51),(173.3,.07,.08,-.52)]


def depth(x,y):
    rx,rz0,z=profile(SKULL,y)
    return z+rz0*np.sqrt(clip(1-(x/rx)**2,0,1))


def strand(o,keys,r,c,bind='Head',f=.54,mat='fur'):
    t=np.linspace(0,1,10)
    width=r*np.interp(t,[0,.27,.69,.9,1],[.55,1,.64,.28,.007])
    tube(o,path(keys,9),width,lambda a,v:mix(c[0],c[1],.19+.6*v+.155*cos(a)),bind,mat,n=10,aspect=f)


def ear(o,s):
    # Rounded triangular rim and inset conch. Tips have their own dark markings.
    u,t=grid(28,24)
    a=TAU*u
    w=ramp(t,(0,4.3),(.29,4.94),(.7,2.48),(.955,.76),(1,.06))
    x=7.5+5.96*t-.83*sin(pi*t)+w*sin(a)
    z=-1.23+1.84*t+(.23+w*.59)*cos(a)+.47*sin(a)
    y=165.45+t*17.8-.97*sin(a)*sin(pi*t)
    shade=mix('bdcde0','f8faff',.53+.41*cos(a-.76))
    shade=mix(shade,'384561',smooth((t-.58-.044*sin(5*a))/.16))
    surface(o,vec(s*x,y,z),shade,'Head','fur',wrap=True,flip=s<0)
    u,t=grid(14,16)
    t=.13+.743*t
    a=(u-.5)*2.03
    w=ramp(t,(0,4.3),(.29,4.94),(.7,2.48),(.955,.76),(1,.06))
    a*=smooth((.90-t)/.24)*smooth((t-.1)/.17)
    x=7.5+5.96*t-.83*sin(pi*t)+w*sin(a)
    y=165.45+t*17.8-.97*sin(a)*sin(pi*t)
    z=-1.23+1.84*t+(.23+w*.59)*cos(a)+.47*sin(a)+.114
    shade=mix('895867','f2a89b',(.26+.74*sin(pi*u))*smooth((t-.12)/.7))
    surface(o,vec(s*x,y,z),shade,'Head','fur',flip=s<0)
    for i in range(3):
        strand(o,[(8.1*s,165.55+i*.53,2.3),((9.4+i*.57)*s,168.+i,2.91),
                  ((11.+i*.76)*s,170.5+i*1.26,2.55)],1.53-i*.24,[BLUE,FROST])


def gaze(o,s):
    u,v=grid(38,18)
    x=1.77+7.46*u
    lo=158.83+2.15*u-2.26*sin(pi*u)**.86
    hi=158.83+2.15*u+2.15*sin(pi*u)**.86
    y=lo+(hi-lo)*v
    z=depth(x,y)+.176+.76*sin(pi*u)*sin(pi*v)
    uv=vec(.5+s*(x-5.24)/4.3,.5-(y-159.8)/4.68)
    surface(o,vec(s*x,y,z),FROST,'Head','eyes',uv,flip=s<0)
    def stroke(rows,color,mat='lashes',offset=.32):
        x,y,w=path(rows,24).T
        x=x[:,None]
        y=y[:,None]+np.array([-1,0,1])*w[:,None]
        surface(o,vec(s*x,y,depth(x,y)+offset),color,'Head',mat,flip=s>0)
    stroke([(1.72,158.79,.024),(3.42,160.77,.21),(6.17,162.36,.38),
            (8.,162.,.37),(9.25,161.12,.24),(9.72,161.4,.015)],INK)
    stroke([(1.72,158.9,.025),(3.27,157.97,.077),(5.45,157.6,.122),
            (7.26,158.68,.16),(9.25,161.03,.28)],INK)
    stroke([(1.65,161.4,.216),(3.9,162.75,.54),(6.65,164.4,.624),
            (8.81,164.32,.117)],'293050','ink')
    stroke([(2.2,162.82,.04),(4.56,164.65,.3),(6.29,165.4,.03)],FROST,'fur')


def muzzle(o):
    # A continuous tapered muzzle from the cheek to the black nose pad.
    u,t=grid(52,26)
    a=TAU*u
    rx=ramp(t,(0,6.98),(.32,5.86),(.71,4.34),(.91,3.5),(1,.12))
    ry=ramp(t,(0,5.35),(.46,4.42),(.83,3.11),(1,.27))
    x=rx*sin(a)
    y=154.5+.58*t+ry*cos(a)-.62*t*sin(a)**2+.61*cos(a)**4*(1.-t)*cos(a)
    z=7.86+t*11.05
    c=mix('c3cdd7',FROST,.12+.88*smooth((cos(a)+.84)*1.12))
    surface(o,vec(x,y,z),c,'Head','fur',wrap=True,flip=True)
    oval(o,(0.,152.2,13.52),(4.63,2.19,4.56),'e5e4dd','Head','fur',34,16)
    for s in SIDES:
        keys=[(0.,154.01,18.68),(1.5*s,153.15,18.36),(3.4*s,153.12,17.16),
              (4.49*s,153.78,15.11),(5.76*s,154.7,12.76)]
        tube(o,keys,.138,'392d43','Head','ink',steps=20,n=7,front=(0,1,0))
        strand(o,[(3.7*s,153.57,16.61),(3.72*s,152.9,16.62),(3.63*s,152.13,16.34)],
               .43,['eee9d5','fffff8'],'Head',.72,'ink')
        for i in range(3):
            oval(o,(s*(2.17+.62*i),155.27-.44*(i%2),18.-.51*i),(.176,.176,.176),'817787','Head','ink',9,5)
    loft(o,[(154.48,.22,.15,18.73),(155.13,1.84,1.09,18.3),(156.56,2.57,1.51,18.07),
            (157.41,2.1,1.33,17.69),(157.82,.21,.15,17.52)],'222236','Head','ink',32,15)
    for s in SIDES:
        oval(o,(s*1.27,156.06,19.23),(.648,.37,.275),'0c1123','Head','ink',14,8,rz(.31*s))
    oval(o,(-.63,157.03,19.23),(.84,.19,.138),'7589a1','Head','ink',14,8)
    tube(o,[(0,155,18.77),(0,153.95,18.76)],.112,'372b40','Head','ink')


def head(o):
    def markings(p,a,y):
        x=np.abs(p[...,0])
        crown=smooth((y-156.8+3.1*np.exp(-((x-6.1)/3.4)**2)-.46*cos(x*2.7))/.78)
        mask=smooth((x-1.85-.22*(y-159)+1.14*cos(y*.42))/.85)
        c=mix('e5edf5',FROST,smooth((y-148)/5.))
        dark=mix('415276','a3b9d3',smooth((y-157.)/10))
        c=mix(c,dark,crown*mask)
        socket=np.exp(-((x-5.5)/4.6)**4-((y-159.84-.34*(x-5.5))/2.83)**4)
        c=mix(c,'28365a',.78*socket*smooth(p[...,2]/5.))
        glacier=np.exp(-((x-7.5)/2.33)**2-((y-156.08+.3*(x-7.3))/1.57)**2)
        c=mix(c,FROST,glacier*.9)
        return mix(c,'435471',smooth((-p[...,2]+1.2)/9.)*.67)
    loft(o,SKULL,markings,'Head','fur',88,68)
    for s in SIDES:
        ear(o,s)
        gaze(o,s)
        fan(o,(6.1*s,160.,3.52),(10.76*s,158.85,4.26),(16.23*s,159.81,.13),
            2.51,('617aa4','ebf3fc'),(.39*s,.18,1.),seed=8)
        fan(o,(6.1*s,157.64,4.53),(10.38*s,155.13,4.8),(16.5*s,154.32,1.17),
            2.77,('9cbbd4',FROST),(.46*s,.15,1.),seed=3)
        fan(o,(5.43*s,155.73,5.2),(9.26*s,153.,4.03),(13.57*s,148.18,1.77),
            2.48,('9eafc3',FROST),(.3*s,.1,1.),seed=11)
        lock(o,[(6.4*s,156.45,6.1),(9.41*s,155.87,6.65),(13.75*s,156.68,5.64)],1.16,
             ('dbe7f0',FROST),facing=(.33*s,.35,1),seed=6)
    muzzle(o)


def mane(o):
    # The nape grows down the crown, overlapping a second, shorter row at the sides.
    for j in range(13):
        t=j/12
        a=(t-.5)*3.47
        sx,cz=sin(a),-cos(a)
        r=11.+1.11*sin(1.32*j)
        y=159.+2.25*cos(1.45*j)
        end=147.+4.53*abs(sx)+2.28*cos(5.*j)
        fan(o,(6.1*sx,168.5,6.4*cz),(r*sx,y,r*cz),
            ((r+3.)*sx+1.77*cos(j),end,(r+2.9)*cz),
            2.92+.32*sin(j),('4f6486','d4e4f5'),(sx,.1,cz),seed=j)
    for j in range(9):
        a=(j-4)*.419
        sx,cz=sin(a),-cos(a)
        lock(o,[(4*sx,171.,4*cz),(9.8*sx,166.,10.*cz),
                (13.3*sx+1.4*cos(j),154.93+3.7*sin(2.3*j),13.46*cz)],
             3.11+.58*sin(3.77*j),('819abc','c4d9eb'),facing=(sx,.1,cz),flat=.68,seed=27+j)
    for s in SIDES:
        fan(o,(6.2*s,170.,3.15),(10.38*s,164.9,1.59),(13.99*s,159.61,-2.33),
            2.47,('879fbb','ebf2fc'),(s,.12,.65),seed=29)
        lock(o,[(4.2*s,166.86,7.05),(7.9*s,166.16,6.8),(10.31*s,163.24,4.44)],
            1.37,('829eb8','d9e6f3'),facing=(s,.2,1.),seed=7)
    # Off-centre sweep, with the roots buried in the forehead.
    fan(o,(-1.,165.77,7.41),(1.41,172.14,4.76),(6.73,175.77,-1.64),
        3.26,('a3bdd8',FROST),(0,.48,1),seed=23)
    fan(o,(-4.7,166.,6.49),(-3.,171.59,4.26),(1.42,177.44,-2.56),
        2.77,('95b2d2','f2f6f3'),(0,.48,1.),seed=4)
    lock(o,[(1.34,171.,3.58),(.94,169.32,8.13),(-3.23,165.68,10.03)],
         1.95,('bed1e4',FROST),seed=1)
    lock(o,[(-3.1,170.,4.1),(-4.1,168.32,7.8),(-6.43,165.1,8.61)],
         1.4,('a3bedd',FROST),seed=9)


def morph(key,p,material):
    x,y,z=p.T
    ax=np.abs(x)
    d=np.zeros_like(p)
    eye=np.exp(-((ax-.054)/.047)**4-((y-1.6)/.034)**4)*smooth((z-.015)/.033)
    jaw=smooth((1.583-y)/.052)*smooth((z-.012)/.06)
    nose=smooth((z-.095)/.083)
    if key=='Blink' and material in ('eyes','lashes'):
        u=clip((ax-.0177)/.0746,0.,1.)
        line=1.5883+.0215*u-.0104*sin(pi*u)
        if material=='lashes':
            line+=(y-np.repeat(y.reshape(-1,3)[:,1],3))*.65
        d[:,1]=line-y
        d[:,2]=-.008*sin(pi*u) if material=='eyes' else .003
    elif key=='Eyes':
        d[:,1]=(y-1.597)*.22*eye
    elif key=='BlinkEyes' and material in ('eyes','lashes'):
        d[:,1]=-(y-1.597)*.22*eye
    elif key=='Cheeks':
        d[:,0]=.115*x*np.exp(-((y-1.557)/.056)**2)
    elif key=='Jaw':
        d[:,0]=.116*x*jaw
    elif key=='Chin':
        d[:,1]=-.007*jaw
    elif key=='Spacing':
        d[:,0]=np.sign(x)*.0042*eye
    elif key=='Sockets':
        d[:,2]=-.0045*eye
    elif key=='Bridge':
        d[:,2]=.015*nose
        d[:,1]=.003*nose
    elif key=='Brows':
        d[:,1]=(ax-.045)*.124*np.exp(-((y-1.631)/.02)**2)*smooth(z/.05)
    elif key=='Mouth':
        d[:,0]=x*.154*jaw
    elif key=='Smile':
        d[:,1]=.006*smooth(ax/.054)*jaw*smooth(z/.08)
    return d

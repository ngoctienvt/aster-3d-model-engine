"""Cut lines in centimetres. Use the shared body profiles, skin and materials."""
import numpy as np
from shape import grid, surface, vec, tube, oval, mix, sin, cos, pi, smooth, TAU
from jacket import fit
from skirt import pleat, hem_weights
from rig import CORE, limb
from ornament import star, stone, rosette
from tresses import lock

GILT='f3ca72'
CREAM='fff2d6'
INK='1a1c49'
DUSK='4055a0'


def piping(obj, line, bind, radius=.17, color=GILT):
    tube(obj,line,radius,color,bind,'filigree',7)


def capelet(obj,bias):
    # The cap overlaps the sleeve cuff and the collar. Its outer edge follows each clavicle.
    for s in [-1,1]:
        u,v=grid(40,11)
        a=TAU*u
        radius=cos(1.569*v)
        x=s*(17.-.82*v+radius*(5.74+.92*abs(bias))*sin(a))
        z=(6.49-.33*v)*radius*cos(a)
        y=135.8+(1.13*cos(a)+.51*sin(3*a)*bias)*(1.-v)+7.52*sin(1.57*v)
        cap=vec(x,y,z)
        bind=limb(s)
        surface(obj,cap,mix(INK,DUSK,.19+.56*v),bind,'satin',vec(u,v),wrap=True,flip=s<0)
        for i,r in [(0,.145),(2,.082)]:
            piping(obj,cap[i],bind,r)
        stone(obj,[s*17.1,138.42,6.5],[.95,1.7,.51],bind,(s*.21,0,1),'90edfc',4)
    u,v=grid(80,12)
    a=(u-.5)*TAU
    spread=1.+1.3*sin(a)**2
    p=fit(a,136.14+8.34*v,1.44+spread*(1.-v))
    p[...,1]+=1.13*sin(a)*bias*(1.-v)-2.4*cos(a)**8*(1.-v)
    surface(obj,p,mix('20203e',DUSK,.23+.28*v),CORE,'satin',vec(u,v),wrap=True)
    for line in (p[0],p[-1]):
        piping(obj,line,CORE,.155)
    rosette(obj,fit(0.,136.15,3.28),2.41,CORE)


def coat(obj, bias=.55, ease=.95, folds=5):
    # A closed, lined tunic below a second, diagonally cut wrap.
    u,v=grid(56,22)
    a=(u-.5)*TAU
    y=98.5+v*44.2
    p=fit(a,y,ease)
    surface(obj,p,mix(INK,DUSK,.27+.46*v+.1*cos(6*a)),CORE,'satin',wrap=True)
    u,v=grid(40,18)
    a=(u-.5)*3.5+bias*(.55-v)
    hem=96.+7.7*cos(a+bias)+9.8*bias*sin(1.35*a)
    neck=141.3-9.2*np.exp(-((a+.22*bias)/.47)**2)
    y=hem+(neck-hem)*v
    fullness=(.55+.39*cos(a*folds+1.4*v))*smooth((1.-v)*2.3)
    p=fit(a,y,ease+1.05+fullness)
    surface(obj,p,mix(DUSK,'667eda',.23+.16*cos(a*folds)+.34*v),CORE,'tide-brocade',vec(u*2.,v))
    for edge in (p[:,0],p[:,-1],p[0],p[-1]):
        piping(obj,edge,CORE,.23)
    # Rolled lapel, edged by two continuous tubes. The brooch follows the chest.
    for side in [-1,1]:
        t=np.linspace(0,1,36)
        a=side*(1.14-.99*t)+bias*(.27-.83*t)
        y=141.-18*t-2.3*t*t
        line=fit(a,y,ease+2.42+.19*cos(t*TAU))
        piping(obj,line,CORE,.68,CREAM)
        piping(obj,line+[.29*side,0,.53],CORE,.15)
    for k in range(3):
        center=fit(-.57*bias,120.6-4.6*k,ease+2.67)
        stone(obj,center,[.77,1.08,.39],CORE,(0,0,1),'86e5dd',4)
    u,v=grid(36,4)
    y=141.6+4.25*v
    collar=fit((u-.5)*TAU,y,1.+.32*v)
    surface(obj,collar,INK,CORE,'satin',wrap=True)
    piping(obj,collar[-1],CORE,.16)
    capelet(obj,bias)


def flare(obj, length=39., bias=.52, folds=10, ease=.74):
    # Inner skirt remains continuous. Floating gores have independent cut edges.
    u,v=grid(100,20)
    a=(u-.5)*TAU
    hem=103.-length+4.5*bias*sin(a)+1.16*cos(folds*a)
    y=hem+(103.-hem)*v
    p=pleat(a,y,ease+.66*(1.-v)*cos(folds*a))
    surface(obj,p,mix(INK,'6374b4',.33+.19*cos(folds*a)+.32*(1.-v)),hem_weights,'satin',wrap=True)
    piping(obj,p[0],hem_weights,.2,CREAM)
    piping(obj,p[1],hem_weights,.12)
    for i in range(folds):
        u,v=grid(10,13)
        mid=(i+.5)*TAU/folds
        a=mid+(u-.5)*TAU/folds*(.9+.38*v)+.1*bias*(1-v)
        r=2*u-1
        hem=105.-length+4.5*bias*sin(a)+5.3*r*r+1.7*bias*r+3.7*(i%2)
        y=hem+v*(103.-hem)
        p=pleat(a,y,ease+1.54+(1.-v)*(.36+.68*cos(pi*r)))
        surface(obj,p,mix('314472','8799e1',.12+.67*(1.-v)),hem_weights,
                'tide-brocade' if i%2==0 else 'satin',vec(u,v))
        piping(obj,p[0],hem_weights,.129)
        piping(obj,p[:,0],hem_weights,.083,CREAM)
        star(obj,p[2,5]+[sin(mid)*.16,0,cos(mid)*.16],1.02,hem_weights,(sin(mid),0,cos(mid)),GILT)
    # Rolled waistband covers the junction with the outer tunic through the hip turn.
    u,v=grid(80,6)
    a=(u-.5)*TAU
    y=100.+6.7*v+bias*2.1*sin(a)-1.5*cos(a)**8
    band=pleat(a,y,2.91-.49*v+.19*sin(pi*v))
    surface(obj,band,mix('1a1639','43367a',v),CORE,'satin',wrap=True)
    for row in (band[0],band[-1]):
        piping(obj,row,CORE,.166)
    focal=.37*bias
    anchor=pleat(focal,102.6,3.64)
    norm=(sin(focal),0.,cos(focal))
    star(obj,anchor,3.74,CORE,norm,CREAM)
    stone(obj,anchor+[0,0,.39],[1.47,2.03,.81],CORE,norm,'8af1f2',4)
    for s in [-1,1]:
        t=np.linspace(0,1,34)
        line=pleat(focal+s*1.41*t,102.6-5.2*sin(t*pi)+1.18*t,3.45)
        piping(obj,line,CORE,.097)


def streamer(obj, length=64., wave=1.):
    for s in [-1,1]:
        u,v=grid(6,34)
        t=1.-v
        width=(2.54+1.12*sin(pi*t)+.85*t)*sin(.12+1.34*np.minimum(t*7.,1.))
        x=s*(11.7+5.7*t+2.26*wave*sin(2.1*pi*t))+(2*u-1)*width
        z=-11.-10.*smooth(t*3.1)+2.31*wave*sin(2.1*pi*t+.34)+1.8*(u-.5)
        y=103.8-t*(length-4.1*s)+2.81*abs(2*u-1)*t**4
        p=vec(x,y,z)
        bind=[(49,'TailL' if s>0 else 'TailR'),(96,'Hips')]
        surface(obj,p,mix(DUSK,'b4dcfa',t),bind,'tide-brocade',vec(u,v*2.),flip=True)
        for edge in (p[:,0],p[:,-1],p[0]):
            piping(obj,edge,bind,.11)


def pin(obj, petals=5, side=-1, width=3.31, thickness=.44, high=0.):
    # Thick radial outline with a raised rim and a suspended cut stone.
    center=np.array([side*8.51,166.73+high,7.45])
    u,v=grid(petals*12,4)
    a=TAU*u+.18
    def ring(depth):
        r=width*(.79+.21*cos(petals*a))*(.34+.66*v)
        return center+vec(r*sin(a),r*cos(a),depth-.36*side*r*sin(a))
    front,back=ring(thickness),ring(-thickness)
    for part,flip in ((front,True),(back,False)):
        surface(obj,part,GILT,'Head','filigree',wrap=True,flip=flip)
    for j in (0,-1):
        surface(obj,np.stack((front[j],back[j])),INK,'Head','filigree',wrap=True,flip=j==0)
        piping(obj,front[j],'Head',.128,CREAM)
    stone(obj,center+[0,0,.54],[1.41,1.81,.93],'Head',(side*.3,0,1),'82e1ec',6)
    for i in (-1,1):
        end=center+[side*(1.13+.68*i),-5.45-i*1.16,-.41]
        piping(obj,[center,end],'Head',.093)
        stone(obj,end,[.52,1.16,.51],'Head',color='b7ecfa',sides=4)


def braid(obj, length=49., spread=.68, turns=4.1):
    # A three-strand plait. Alternating depth controls which lock crosses in front.
    for s in [-1,1]:
        for j in range(3):
            keys=[]
            for t in np.linspace(0,1,37):
                a=turns*TAU*t+j*TAU/3.
                r=(1.-.67*t)*1.43
                y=163.-length*t
                x=s*(8.63+spread*3.37*sin(pi*t)+r*cos(a))
                # Route behind the temple first. Drape over the shoulder before the sternum.
                z=np.interp(y,[104,113,120,128,134,142,148,154,159,163],
                            [12.2,12.7,13.4,15.1,13.8,10.23,7.79,5.5,3.94,2.43])
                z+=r*.84*sin(2*a)
                keys.append((x,163.-length*t,z,.88*r,.82*r))
            lock(obj,keys,(1,0,-.17*s),bind=[(132,'Chest'),(145,'Neck'),(155,'Head')],m=82,n=8,shade=j*.07)
        y=163.-length
        bind=[(112,'Spine'),(135,'Chest')]
        z0=np.interp(y,[104,113,120,128,134],[12.2,12.7,13.4,15.1,13.8])
        oval(obj,[8.63*s,y,z0],[1.34,1.09,1.27],GILT,bind,'filigree',12,7)
        lock(obj,[(8.63*s,y+.2,z0,.41,.41),(8.3*s,y-2.,z0+.18,1.43,.94),
                  (9.1*s,y-5.,z0+.63,.83,.72),(10.3*s,y-7.,z0+.79,.02,.02)],bind=bind,m=14,n=8)


def tailored_hair(obj, sweep=.35, clearance=.0, plait=49., spread=.68, forehead=0., knot=.61,
                  tendrils=0., wrap=0., flow=0.):
    from anime_hair import make, gathered
    if obj.name=='anime-swept':
        gathered(obj,knot,tendrils,min(1.,forehead+.04*clearance),sweep,wrap,flow)
        sweep=forehead=clearance=0.
    else:
        make(obj)
    if obj.name=='anime-plait':
        braid(obj,plait,spread)
        obj.surfaces['anime-hair'].extend(obj.surfaces.pop('hair'))
    for vertices,n,c,uv,j,w,f in obj.surfaces['anime-hair']:
        x,y,z=vertices.T
        front=smooth((z-.042)/.043)*smooth((y-1.57)/.044)*smooth((1.736-y)/.07)
        x+=.014*sweep*front*smooth((.078-abs(x))/.036)
        y+=.01*clearance*front
        if forehead:
            # Comb the lower fringe away from the eyes, along the rounded scalp.
            lift=forehead*smooth((.077-abs(x))/.04)*front*smooth((1.71-y)/.06)
            y+=.016*lift
            z-=.002*lift
        # Recompute from actual triangles after changing the sweep.
        a,b,d=vertices[f].transpose(1,0,2)
        accum=np.zeros_like(vertices)
        for col in f.T:
            np.add.at(accum,col,np.cross(b-a,d-a))
        magnitude=np.linalg.norm(accum,axis=1)
        keep=magnitude>1e-12
        n[keep]=accum[keep]/magnitude[keep,None]

"""Cut crystal hairpieces and a blue moth formed from folded, tapered wing meshes."""
import numpy as np
from shape import path, vec, grid, surface, tube, oval, mix, unit, sin, cos, pi, smooth


def petal(obj,keys,bright=False,fold=.34):
    # A three-dimensional central ridge gives two separate planes in the light.
    spine=path(keys,14 if bright else 6)
    tangent=unit(np.gradient(spine[:,:3],axis=0))
    side=unit(np.cross(tangent,[0,0,1]))
    n=unit(np.cross(side,tangent))
    u,t=grid(8 if bright else 4,len(spine)-1)
    w=np.maximum(.01,spine[:,3:4])
    h=(u-.5)*2.
    curl=.5-abs(h)+.21*sin(t*4.1)
    p=spine[:,None,:3]+side[:,None]*(h*w)[...,None]+n[:,None]*(curl*w*fold)[...,None]
    if bright:
        color=mix('9edaff','0088fd',np.clip(t*.9+abs(h)*.51,0,1))
        color=mix(color,'031359',smooth((t-.47)/.52)*.86+.09*abs(h))
        surface(obj,p,color,'Head','aether',vec(h,t),flip=True)
        tube(obj,p[:,4],(.028+.057*(1.-t[:,0])),'6bcaff','Head','aether',4)
        tube(obj,p[:,0],.035,'359aea','Head','aether',4)
        return p
    shade=np.clip(.47+.44*t+.18*h-.18*abs(h)+.16*(u<.49),0,1)
    surface(obj,p,mix('8e9ebc','e2ebff',shade),'Head','filigree',vec(u,t),flip=True)
    tube(obj,p[:,2]+[0,0,.026],.031,'d3e6ff','Head','filigree',4)


def paper(obj,origin,scale,rot):
    frame=np.array([[cos(rot),sin(rot),0],[-sin(rot),cos(rot),0],[0,0,1.]])
    def at(x,y,z):
        return np.asarray(origin)+scale*np.array([x,y,z])@frame
    for points in [
        [(0,0,0,.086),(-.86,.45,.43,.82),(-2.19,1.36,.65,.86),(-3.42,2.51,.96,.01)],
        [(0,0,0,.086),(.26,1.11,.39,.53),(.68,2.81,.97,.65),(1.03,4.64,1.3,.01)],
        [(0,0,0,.086),(-.92,-.34,.16,.7),(-1.94,-1.21,.74,.62),(-2.97,-1.81,.96,.01)],
        [(0,0,0,.045),(.58,-.44,.14,.38),(.83,-1.13,.81,.28),(.88,-1.62,1.12,.01)]]:
        petal(obj,[(*at(x,y,z),w*scale) for x,y,z,w in points],fold=.55)
    tube(obj,[at(.21,-.53,.09),at(0,.04,.34),at(-.34,.56,.51)],
         [.058*scale,.16*scale,.054*scale],'b0c5ed','Head','filigree',6)


def butterflies(obj):
    # The folded white moths are pins. The largest wing sits on its own curved stem.
    paper(obj,[-6.09,172.68,10.18],1.15,-.35)
    paper(obj,[-8.14,166.27,12.56],1.15,.019)
    stem=[(-7.31,165.61,9.73),(-9.54,166.14,10.72),(-10.04,167.65,11.5)]
    tube(obj,stem,.182,'859cce','Head','filigree',6,steps=10)
    core=np.array([-9.63,167.64,11.34])
    for wing in [
        [(0,0,0,.11),(-.26,2.12,.07,1.15),(-1.48,4.69,.21,1.83),(-3.65,7.11,-.16,1.37),(-6.72,8.81,-1.08,.017)],
        [(-.12,.2,.02,.05),(-1.8,2.4,.6,1.14),(-3.59,3.51,.95,.94),(-5.44,5.39,1.23,.012)],
        [(-.15,0,.42,.14),(-1.41,-1.43,.69,.58),(-3.81,-3.18,1.44,1.12),(-5.89,-3.96,1.23,.58),(-8.18,-4.3,.76,.012)],
        [(-.15,-.03,.04,.18),(-.8,-1.86,.76,.61),(-2.94,-3.67,1.86,.62),(-5.31,-4.54,2.37,.012)]]:
        petal(obj,[(*(core+[x,y,z]),w) for x,y,z,w in wing],True)
    for i in range(3):
        p=path([core+[-.21,.39,.01],core+[-2.1,.52+i*.44,.1],
                core+[-4.63,1.91+i*.22,.64],core+[-6.36,1.79+i*.38,1.19],
                core+[-8.79,3.46+i*.35,1.6]],14)
        tube(obj,p,.011+np.linspace(.067,.002,len(p)),'1856b4','Head','aether',4)
    for x,y,z,w,h in [(-.25,1.17,.65,.22,.69),(-.54,2.47,.58,.19,.53),
                      (-1.39,4.4,.87,.21,.66),(-1.81,5.61,.84,.19,.58),(-2.04,-2.31,1.69,.19,.43)]:
        oval(obj,core+[x,y,z],[w,h,.165],'fff8aa','Head','aether',7,5)
    # Billowy light is a depth-tested shell. The pin and wing silhouettes remain solid.
    for x,y,z,w,h in [(-.53,1.96,.52,3.,4.56),(-3.44,-2.58,1.75,2.65,1.59),(-.28,.02,.22,2.68,2.68)]:
        oval(obj,core+[x,y,z],[w,h,1.58],'2f9aff','Head','aura',12,8)
    rng=np.random.default_rng(21021)
    for i in range(28):
        u=rng.random()
        q=core+[-.1-u*3.67+rng.normal(0,.84),u*7.57+rng.normal(0,.66),rng.uniform(.82,1.97)]
        r=rng.uniform(.017,.062)
        oval(obj,q,[r,1.48*r,r],'d8faff' if i%4 else 'ffdb88','Head','aether',4,3)

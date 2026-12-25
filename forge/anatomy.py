"""Aster adult body block, permanent athletic lining and independent limb profiles."""
import numpy as np
from shape import SIDES, oval
from shape import loft, tube, path, mix, sin, cos, exp, maximum, clip, smooth, vec, profile, rz
from palette import SKIN, SHADE, NAVY, BLACK, BRASS, GOLD, PEARL
from rig import CORE,limb

# y, width radius, depth radius, forward offset
TORSO = [
    (83,7.84,6.4,-.1),(85,13.42,8.4,-.41),(89,16.33,10.1,-.65),(94,16.61,10.29,-.43),
    (99,15.24,9.42,.0),(105,12.17,8.64,.08),(109,10.72,7.79,0),
    (114,11.12,7.83,.18),(120,12.67,8.11,.44),(123,13.46,8.36,.67),
    (127,14.08,9.67,1.05),(130,14.36,9.78,.88),(135,14.91,8.37,.27),
    (138,16.83,7.4,0),(140,16.1,6.6,0),(141.45,13.19,6.12,0),
    (142.5,9.22,5.6,.0),(144,5.23,4.92,.0),(146,4.35,4.18,.03),
    (149,4.07,4.15,.03),(152,4.19,4.27,.22),(155.1,5.21,5,.21)]
ARMS = [
    (85,2.35,2.31,2.6,26.22),(88,2.41,2,2.13,25.94),(92,2.66,2.22,1.44,25.39),
    (100,3.54,3.16,.06,24.14),(104,3.68,3.61,-.77,23.47),(109,3.09,3.3,-1.51,22.43),
    (111,3.12,3.15,-1.64,22),(116,3.51,3.62,-1.27,21.1),(122,3.91,4.14,-.83,19.92),
    (128,4.38,4.49,-.4,18.92),(133,4.85,4.97,-.12,18.03),(136,5.08,5.39,.02,17.42),
    (138.4,4.47,5.07,.11,17),(140.65,3.41,3.73,.14,16.62),(141.89,1.32,1.41,.1,16.57),
    (142.1,.075,.075,.1,16.57)]
LEGS = [
    (6,3.29,3.27,-.2,13.16),(9,2.85,3.09,-.37,13.1),(12,2.78,3.19,-.47,12.92),
    (16,3.02,3.59,-.66,12.72),(23,3.97,4.66,-.82,12.37),(32,5.13,5.8,-.9,11.97),
    (37,5.4,5.95,-.31,11.72),(44.4,4.52,5.02,.62,11.24),(49,4.67,5,1.41,11.01),
    (52,4.86,5.12,1.37,10.89),(57,5.5,5.82,1.33,10.55),(66,6.93,7.25,1.15,9.96),
    (77,8.01,8.41,.52,9.13),(84,8.36,9.28,-.09,8.76),(89,8.07,9.54,-.21,8.49),
    (94.5,7.12,8.98,-.14,8.24),(97,5.42,6.81,-.35,8.32)]


def ring_at(keys,y,offset=0,s=1):
    rx,rz,z,*x = profile(keys,y)
    return y,rx+offset,rz+offset,z,s*x[0] if x else 0


def section(keys,lo,hi,offset=0,s=1,count=None):
    ys = [lo]+[k[0] for k in keys if lo<k[0]<hi]+[hi]
    if count:
        ys = np.linspace(lo,hi,count)
    return np.array([ring_at(keys,y,offset,s) for y in ys],float)


def chest(p,a,y):
    x = abs(p[...,0])
    lobe = exp(-((x-6)/5.75)**2-((y-128.5)/5.24)**2)
    p[...,2] += 2.92*lobe*maximum(cos(a),0.)
    return p


def body(obj):
    def liner(p,a,y):
        return mix(BLACK,NAVY,.48+.36*cos(a*4)+.08*cos(a*12))
    loft(obj,section(TORSO,83,139.2),liner,CORE,'cloth',40,23,chest)
    def neck(p,a,y):
        return mix(SHADE,SKIN,.14+.86*smooth((149.25-y)/5))
    loft(obj,section(TORSO,138.86,155.1),neck,CORE,'skin',32,14)
    for s in SIDES:
        bind = limb(s,True)
        loft(obj,section(LEGS,6,79,0,s),lambda p,a,y:mix(SKIN,SHADE,smooth((y-63)/17)*.74),
             bind,'skin',24,24)
        loft(obj,section(LEGS,76,96,.09,s),liner,bind,'cloth',26,10)
        loft(obj,section(LEGS,76,77.3,.16,s),NAVY,bind,'cloth',26)
        foot = 'Foot'+('L' if s==1 else 'R')
        shoe = [(1.02,2.69,8.1,4.72,s*13.2),(1.61,3.78,9.36,4.81,s*13.2),
                (3.4,3.84,9.68,4.78,s*13.2),(4.95,3.43,7.6,3.28,s*13.2),
                (6.22,3.57,5.72,1.29,s*13.2),(8.76,3.26,3.71,-.32,s*13.11),
                (10.25,3.17,3.63,-.43,s*13.07)]
        loft(obj,shoe,BLACK,foot,'cloth',20,10)
        oval(obj,[13.2*s,1.15,4.72],[3.7,1.2,9.13],BLACK,foot,'cloth',18,8)
        loft(obj,section(ARMS,85,142.1,0,s),lambda p,a,y:mix(SKIN,SHADE,.05+.21*exp(-((y-111)/3.2)**2)),
             limb(s),'skin',22,23)
        hand(obj,s)


def hand(obj,s):
    bind = 'Wrist'+('L' if s==1 else 'R')
    palm = [(78.4,1.17,2.66,3.66,26.82*s),(79.52,1.51,3.55,3.54,26.74*s),
            (82.41,1.81,3.41,3.41,26.58*s),(85.21,2.04,2.61,2.84,26.17*s),
            (86.88,2.11,2.22,2.53,26.16*s)]
    loft(obj,palm,SKIN,bind,'skin',14,8)
    for i,(z,length) in enumerate([(6,6.67),(4.28,7.35),(2.43,6.78),(.82,5.38)]):
        y=79.23-.21*i
        points=[(s*26.97,y+1.2,z,.85),(s*27.12,y-1,z,.91),
                (s*(26.81-i*.21),y-length*.56,z+.22,.8),
                (s*(26.02-i*.32),y-length+.72,z+.41,.66),(s*(25.41-i*.34),y-length,z+.55,.35),
                (s*(25.21-i*.34),y-length-.13,z+.58,.05)]
        g = path(points,8)
        obj.fingers.append((s,i,len(obj.surfaces['skin'])))
        tube(obj,g[:,:3],g[:,3]*(1-i*.051),SKIN,bind,'skin',8)
    g = path([(25.81*s,84.2,4.33,1.21),(25.43*s,82,6.37,1.19),(24.67*s,79.19,7.2,.94),
              (24.57*s,77.71,7.57,.8),(24.63*s,77.03,7.71,.08)],11)
    obj.fingers.append((s,4,len(obj.surfaces['skin'])))
    tube(obj,g[:,:3],g[:,3],SKIN,bind,'skin',9)

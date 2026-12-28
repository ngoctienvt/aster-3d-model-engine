"""Aster adult body block, permanent athletic lining and independent limb profiles."""
import numpy as np
from shape import SIDES, oval
from shape import loft, tube, path, mix, sin, cos, exp, maximum, clip, smooth, vec, profile, rz
from palette import SKIN, SHADE, NAVY, BLACK, BRASS, GOLD, PEARL
from rig import CORE, limb, arm_twist_weights, foot_toe_weights, finger_weights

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


def _stations(lo, hi, dense):
    ys = np.unique(np.concatenate([np.linspace(lo, hi, 18), dense]))
    return ys[(ys >= lo - 1e-6) & (ys <= hi + 1e-6)]


def _leg_shape(s):
    def sculpt(p, a, y):
        front = maximum(cos(a), 0.)
        back = maximum(-cos(a), 0.)
        inner = maximum(-sin(a)*s, 0.)
        side = abs(sin(a))
        knee = exp(-((y-49.4)/3.1)**2)
        thigh = exp(-((y-61.)/11.5)**2)
        low_thigh = exp(-((y-54.5)/5.2)**2)
        calf = exp(-((y-32.)/7.5)**2)
        # Subtle patella dome, popliteal hollow behind knee and tapered inner/lower thigh.
        radial = .22*knee*front - .34*knee*back - .22*knee*side - .28*thigh*inner - .18*low_thigh - .10*calf*front
        p[...,0] += radial*sin(a)
        p[...,2] += radial*cos(a)
        return p
    return sculpt


def _arm_shape(s):
    def sculpt(p, a, y):
        front = maximum(cos(a), 0.)
        elbow = exp(-((y-111.)/3.4)**2)
        forearm = exp(-((y-96.5)/9.5)**2)
        bicep = exp(-((y-123.5)/8.5)**2)
        # Gentle inward taper on upper/lower arm and soft inner-elbow fold.
        radial = -.20*forearm - .16*bicep - .18*elbow*front
        p[...,0] += radial*sin(a)
        p[...,2] += radial*cos(a)
        return p
    return sculpt


def _neck_shape(p, a, y):
    # Subtle 3D clavicle ridge and suprasternal hollow on the upper chest/collarbone.
    x = abs(p[...,0])
    front = maximum(cos(a), 0.)
    ridge = .16*exp(-((x-5.4)/3.1)**2-((y-140.9)/1.05)**2)*front
    hollow = -.16*exp(-(x/2.1)**2-((y-142.1)/1.45)**2)*front
    p[...,2] += ridge + hollow
    return p


def body(obj):
    def liner(p,a,y):
        return mix(BLACK,NAVY,.48+.36*cos(a*4)+.08*cos(a*12))
    loft(obj,section(TORSO,83,139.2),liner,CORE,'cloth',40,23,chest)
    def neck(p,a,y):
        # Soft chin shadow, sternocleidomastoid hollow and subtle clavicle contour.
        x = abs(p[...,0])
        front = smooth(cos(a)*1.6)
        chin = 1.-(.14+.86*smooth((149.4-y)/5.2))
        clav = .24*exp(-((x-5.2)/3.2)**2-((y-140.4)/1.6)**2)*front
        hollow = .26*exp(-(x/2.2)**2-((y-142.3)/1.8)**2)*front
        return mix(SKIN,SHADE,clip(chin+clav+hollow,0.,1.))
    loft(obj,section(TORSO,138.86,155.1),neck,CORE,'skin',32,18,_neck_shape)
    leg_ys = _stations(6.,79.,[42.,44.5,46.5,48.,49.2,50.5,52.,54.,56.5])
    arm_ys = _stations(85.,142.1,[91.,96.,101.,105.,107.5,109.5,111.,112.5,114.5,117.,124.,131.,134.5,137.,139.,140.8,141.9])
    for s in SIDES:
        bind = limb(s,True)
        leg_keys = np.array([ring_at(LEGS,y,0,s) for y in leg_ys],float)
        def leg_color(p,a,y,side=s):
            inner = maximum(-sin(a)*side,0.)
            back = maximum(-cos(a),0.)
            skirt_ao = smooth((y-53.)/18.)*(.62+.26*inner+.14*back)
            knee_tint = (.22*exp(-((y-48.6)/2.6)**2)+.22*exp(-((y-49.)/2.8)**2)*back)
            inner_shade = .20*inner*smooth((y-34.)/18.)
            return mix(SKIN,SHADE,clip(skirt_ao+knee_tint+inner_shade,0.,.86))
        loft(obj,leg_keys,leg_color,bind,'skin',24,None,_leg_shape(s))
        loft(obj,section(LEGS,76,96,.09,s),liner,bind,'cloth',26,10)
        loft(obj,section(LEGS,76,77.3,.16,s),NAVY,bind,'cloth',26)
        foot_bind = foot_toe_weights(s)
        shoe = [(1.02,2.69,8.1,4.72,s*13.2),(1.61,3.78,9.36,4.81,s*13.2),
                (3.4,3.84,9.68,4.78,s*13.2),(4.95,3.43,7.6,3.28,s*13.2),
                (6.22,3.57,5.72,1.29,s*13.2),(8.76,3.26,3.71,-.32,s*13.11),
                (10.25,3.17,3.63,-.43,s*13.07)]
        loft(obj,shoe,BLACK,foot_bind,'cloth',20,10)
        oval(obj,[13.2*s,1.15,4.72],[3.7,1.2,9.13],BLACK,foot_bind,'cloth',18,8)
        arm_keys = np.array([ring_at(ARMS,y,0,s) for y in arm_ys],float)
        def arm_color(p,a,y,side=s):
            inner = maximum(-sin(a)*side,0.)
            elbow = .28*exp(-((y-111.)/3.4)**2)
            pit = .40*inner*exp(-((y-133.5)/5.2)**2)
            delt = .14*exp(-((y-131.5)/3.8)**2)*abs(sin(a))
            wrap_ao = .18*inner+.11*maximum(-cos(a),0.)
            return mix(SKIN,SHADE,clip(.04+elbow+pit+delt+wrap_ao,0.,.68))
        loft(obj,arm_keys,arm_color,arm_twist_weights(s),'skin',22,None,_arm_shape(s))
        hand(obj,s)


def hand(obj,s):
    bind = 'Wrist'+('L' if s==1 else 'R')
    palm = [(78.4,1.02,2.46,3.66,26.82*s),(79.52,1.30,3.34,3.54,26.74*s),
            (82.41,1.56,3.26,3.44,26.58*s),(85.21,1.80,2.50,2.86,26.17*s),
            (86.88,1.94,2.10,2.53,26.16*s)]
    def palm_shape(p,a,y,side=s):
        # Gentle thenar thumb mound on inner-front palm and sleek dorsal arch.
        thenar = .28*exp(-((y-82.8)/2.4)**2)*maximum(-sin(a)*side,0.)*maximum(cos(a),0.)
        p[...,0] -= thenar*side
        p[...,2] += .16*thenar
        return p
    loft(obj,palm,lambda p,a,y:mix(SKIN,SHADE,.06+.16*maximum(-sin(a)*s,0.)),bind,'skin',16,8,palm_shape)
    for i,(z,length) in enumerate([(5.88,6.72),(4.24,7.42),(2.48,6.84),(.92,5.42)]):
        y=79.23-.21*i
        # Articulated 3-phalanx finger rest pose aligned to Index/Middle/Ring/Little 1..3 bones.
        points=[(s*26.92,y+1.15,z,.68),(s*26.94,y-.4,z,.70),
                (s*(26.55-i*.16),y-length*.46,z+.18,.62),
                (s*(25.95-i*.26),y-length*.76,z+.38,.49),
                (s*(25.25-i*.32),y-length,z+.56,.28),
                (s*(25.05-i*.32),y-length-.12,z+.60,.045)]
        g = path(points,12)
        obj.fingers.append((s,i,len(obj.surfaces['skin'])))
        tint = lambda a,t:mix(SKIN,SHADE,.05+.22*t**2)
        tube(obj,g[:,:3],g[:,3]*(1-i*.051),tint,finger_weights(s,i),'skin',8)
    g = path([(25.81*s,84.2,4.33,.96),(25.28*s,81.7,6.25,.92),(24.62*s,79.2,7.12,.76),
              (24.48*s,77.78,7.48,.62),(24.54*s,77.12,7.62,.07)],14)
    obj.fingers.append((s,4,len(obj.surfaces['skin'])))
    tube(obj,g[:,:3],g[:,3],lambda a,t:mix(SKIN,SHADE,.05+.20*t**2),finger_weights(s,4),'skin',9)

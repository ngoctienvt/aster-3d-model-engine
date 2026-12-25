"""Independent face sculpts and hairstyles. Keep eyelids and painted strokes on the skin."""
import numpy as np
from shape import SIDES, vec, smooth, mix, sin, cos, pi, oval, path, tube, exp, clip
from palette import GOLD, LIGHT, SKIN, LASH, SHADE
from portrait import head, line, face_z
from tresses import hair, lock
from rig import HAIR

# jaw, chin lift, eye width, aperture, outer lift, brow angle, mouth, bridge, expression
SCULPTS = {
    'dahlia': (-.049,-.56,1.11,.81,.41,.48,1.06,.22,-.21),
    'mei': (.101,.54,.97,1.095,-.16,-.31,.94,-.21,.12),
    'rhea': (.057,-.82,.89,.86,-.06,-.26,1.17,.39,-.04),
    'kestrel': (.173,-1.15,.92,.668,.1,.27,1.21,.56,-.32),
    'soren': (.121,-.77,1.04,.76,.18,.15,1.12,.31,-.08),
    'piper': (.123,1.11,.989,1.18,-.22,-.35,.85,-.39,.23),
    'orion': (.133,-.94,.89,.61,.03,-.27,1.09,.67,-.31),
    'iris': (.032,-.41,.986,.803,-.39,-.26,1.08,.24,-.17)
}
MASCULINE = ('kestrel','soren','orion')


def sculpt(xyz, params, mat):
    jaw,chin,width,aperture,lift,brow,lips,nose,mood = params
    x,y,z = xyz.T
    ax = abs(x)
    front = smooth((z-.03)/.043)
    jaw_mix = smooth((1.609-y)/.049)*smooth((y-1.483)/.046)
    nose_mix = exp(-((x/.0098)**2+((y-1.567)/.025)**2))
    lobe = smooth((1.579-y)/.017)*smooth((.031-ax)/.012)*smooth((y-1.518)/.011)*front
    zone = smooth((y-1.57)/.012)*smooth((1.631-y)/.017)*smooth(ax/.014)*front
    brow_zone = smooth((y-1.609)/.01)*smooth((1.654-y)/.026)*front
    eye_seg = np.sign(x)*(ax-.0354)
    nx = x*(1+jaw*jaw_mix+(lips-1)*lobe)+eye_seg*zone*(width-1)
    ny = y+front*chin*.01*smooth((1.581-y)/.083)+nose_mix*nose*.003
    ny += ((y-1.5953)*(aperture-1)+lift*(ax-.0354)*.44)*zone
    ny += brow*(ax-.042)*.6*brow_zone + mood*ax*.62*lobe
    nz = z+nose*.01*nose_mix-.0022*(jaw/.16)*jaw_mix*front
    if mat in ('eyes','lashes','ink'):
        dz = face_z(nx*100,ny*100)-face_z(x*100,y*100)
        nz += dz*.0086*(1-jaw_mix)*front
    return vec(nx,ny,nz)


def make(obj):
    head(obj)
    male = obj.name in MASCULINE
    if male:
        for s in SIDES:
            line(obj,[(s*1.41,162,.09),(s*2.83,162.14,.273),(s*4.8,162.68,.242),
                      (s*6.02,162.48,.014)],'493146',.163)
        obj.surfaces['lashes'] = [t for i,t in enumerate(obj.surfaces['lashes']) if (i%6) not in (1,2,4)]
    if obj.name in ('orion','iris'):
        for s in SIDES:
            for j in range(2):
                line(obj,[(s*4.91,158.21+.66*j,.01),(s*5.78,157.96+.72*j,.048),
                          (s*6.25,157.82+.77*j,.002)],'b0776b',.07)
            line(obj,[(s*2.11,157.98,.006),(s*3.16,157.64,.053),(s*4.27,157.72,.004)],'cd867c',.046)
            line(obj,[(s*1.34,155.97,.003),(s*2.07,154.77,.059),(s*2.48,153.48,.007)],'d08d80',.04)
            line(obj,[(s*1.65,162.02,.006),(s*3.4,162.54,.261),(s*4.76,162.71,.23),
                      (s*6.07,162.53,.01)],'958595',.219)
    if obj.name=='rhea':
        for s in SIDES:
            for x,y,r in [(3.2,157.26,.072),(4.2,156.84,.084),(4.89,157.12,.11),(2.42,156.75,.067),
                          (1.28,156.97,.073),(3.97,157.45,.069),(5.42,156.31,.086)]:
                oval(obj,[x*s,y,face_z(x*s,y)+.03],[r,.87*r,r],'b8614f','Head','ink',6,4)
    if obj.name=='dahlia':
        oval(obj,[-4.37,157.21,face_z(-4.37,157.21)+.032],[.129,.13,.053],LASH,'Head','ink',7,5)
    for mat,items in obj.surfaces.items():
        for i,(p,n,c,uv,j,w,f) in enumerate(items):
            orig = p.copy()
            p = sculpt(p,SCULPTS[obj.name],mat)
            if mat=='face':
                # Inverse transpose of the shape Jacobian for continuous cheek shading.
                e = np.eye(3)*.00007
                jac = np.stack([(sculpt(orig+d,SCULPTS[obj.name],mat)-p)/.00007 for d in e],axis=1)
                n = np.linalg.solve(jac,n[...,None])[...,0]
                n /= np.linalg.norm(n,axis=1,keepdims=True)
                if male:
                    c = .77*c+.23*np.array([.88,.57,.39])
            if mat=='eyes':
                uv = .5+(uv-.5)*(1.13 if male else 1.036)
            items[i]=(p,n,c,uv,j,w,f)


def cropped(obj):
    # Short blade cut with a low side part. Hair is independent of face identity.
    hair(obj,short=True)
    for i,(p,n,c,uv,j,w,f) in enumerate(obj.surfaces['hair']):
        t = smooth((1.607-p[:,1])/.117)
        p[:,1] += (1.604-p[:,1])*t*.66
        p[:,0] *= 1.-t*.051
    for s in SIDES:
        for i in range(5):
            k=i/4.
            lock(obj,[(3.26*s,171.16,1.42-4*k,1.41,.81),
                      (7.72*s,168.4-.41*i,4.1-9.88*k,2.15,1.21),
                      (9.51*s,163.16-.48*i,3.1-7.71*k,1.75,1.03),
                      ((9.32+.76*cos(i))*s,160.5-1.66*i,3.27-11*k,.01,.01)],
                 (.15+s*k,0,-1),m=15,n=10,shade=.135*k)
    for i in range(5):
        k=i/4
        lock(obj,[(-4,172,3.21,.4,.3),(-3.4+k*4.47,173.11,6.3-1.36*k,1.48,1.03),
                  (-1.29+k*5.48,170.23,9.3-1.33*k,1.64,1.16),
                  (-.09+6.83*k,166.22+1.36*k,11.28-3.26*k,1.21,.79),
                  (2.86+6.67*k,162.08+k*3.2,9.92-4.47*k,.01,.01)],m=17)


def ponytail(obj):
    cropped(obj)
    for i in range(8):
        a = i*pi/4
        x = sin(a)
        z = cos(a)
        lock(obj,[(0,169.4,-7.64,.21,.24),(1.26*x,171.97,-12.13+1.36*z,1.64,1.31),
                  (2.33*x+2,170.43+2*z,-17.11,2.51,1.59),
                  (4.17*x+4.06,158.08,-20.31+3.49*z,2.94,1.71),
                  (4.36*x+8.81,143.02,-21.06+3.22*z,3.03,1.58),
                  (3.86*x+13.71,131.89,-22.41+2.56*z,2.96,1.42),
                  (4.1*x+14.47,119+6.89*z,-21.5+1.54*z,1.46,1.23),
                  (4.64*x+10.3,106+8.21*z,-16.71+.93*z,.01,.01)],
             (1,0,.38*x),HAIR,m=29,n=10,shade=.087*z)
    for z in [-11.16,-12.72]:
        oval(obj,[.5,171.77,z],[3.64,3.31,1.41],GOLD,'Head','gold',16,9)
    for s in SIDES:
        lock(obj,[(7.11*s,165.4,6.21,.26,.37),(7.82*s,160.26,6.73,.92,.76),
                  (7.33*s,155.1,6.54,.76,.52),(7.59*s,148.6,7.35,.53,.36),
                  (6.71*s,146.11,8.5,.01,.01)],(.9*s,0,-1))

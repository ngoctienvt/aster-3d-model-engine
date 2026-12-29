"""World-space targets in metres. Sample at 30 Hz plus exact subframe events."""
import numpy as np
from scipy.spatial.transform import Rotation as Rot

FPS = 30
REST = {'root':(None,(0,0,0)), 'hips':('root',(0,.94,0)), 'spine':('hips',(0,1.08,0)),
        'chest':('spine',(0,1.35,0)), 'head':('chest',(0,1.87,.31))}
for s, k in [(-1,'.R'),(1,'.L')]:
    REST.update({'arm'+k:('chest',((-.746 if s<0 else .563),1.69,0)), 'fore'+k:('arm'+k,((-1.077 if s<0 else .733),1.217,-.04)),
                 'hand'+k:('fore'+k,(-1.09,.58,.084) if s<0 else (.797,.746,.16)),
                 'thigh'+k:('hips',(s*.32,.94,0)), 'shin'+k:('thigh'+k,(s*.45,.562,.128)),
                 'foot'+k:('root',(s*.49,.164,0))})
DURATION = dict(idle=2.4,walk=1.,jab=.8,jab2=1.85,slam=2.05,leap=2.05,rush_ready=1.1,
                rush=.5,rush_end=.8,hurt=.35,parried=2.,stagger=2.8,death=1.6)
LOOP = {'idle','walk','rush'}
HIT = dict(jab=.60,jab2=.90,slam=.95,leap=1.05)
LOAD = dict(jab=.47,jab2=.77,slam=.82,leap=.92)
BASE = [0,0,0,0,0, -1.09,.58,.084, .797,.746,.16]
JAB = [-.062,13,-29,0,0,-1.18,.66,-.29,.27,1.31,1.413]
CRUSH = [-.32,36,17,0,0,-.49,.45025,1.43,1.12,.86,.05]
READY = [-.265,31,-15,0,0,-1.016,.45025,.725,.78,1.123,.864]
# Hip drop, forward pitch, yaw, roll, lateral shift and both hand centres.
KEYS = {
 'jab':[(0,BASE),(.34,[-.11,6,32,-6,.06,-1.14,.62,.53,1.07,1.48,-.52]),(.6,JAB)],
 'jab2':[(0,JAB),(.1,JAB),(.46,[-.083,-9,-48,12,.05,-1.09,1.47,-.91,.29,1.32,1.02]),
         (.9,[-.136,19,37,-8,.04,-.23,1.15,1.78,1.067,.968,-.31]),(1.26,None),(1.85,BASE)],
 'slam':[(0,BASE),(.59,[-.005,-13,-16,-8,0,-.68,2.91,-.15,.97,1.17,.78]),
         (.95,CRUSH),(1.34,None),(2.05,BASE)],
 'leap':[(0,BASE),(.54,[-.367,38,4,2,0,-1.17,.505,.27,1.11,.34,.53]),
         (.60,None),(.87,[2.50,-16,-18,1,0,-1.01,2.73,.14,1.51,1.46,-.18]),
         (1.05,CRUSH),(1.46,None),(2.05,BASE)],
 'rush_ready':[(0,BASE),(.74,READY),(1.1,None)],
 'rush_end':[(0,READY),(.18,[-.347,41,-6,0,0,-1.07,.45025,1.04,1.06,.585,.82]),
             (.45,[-.1,9,5,0,0,-1.08,.552,.23,1.05,.78,.367]),(.61,[-.155,18,0,0,0,-1.05,.48,.411,1,.646,.36]),(.8,BASE)],
 'hurt':[(0,BASE),(.1,[-.093,-14,-12,6,0,-1.13,.752,.57,1.08,.872,.44]),(.35,BASE)],
 'parried':[(0,BASE),(.21,[-.039,-31,-34,-15,0,-1.39,2.11,-.681,1.05,1.2,.76]),
            (.57,[-.13,-27,-12,-14,.192,-1.64,1.59,-.748,1.44,1.21,.3]),
            (1.02,[-.22,-15,12,16,-.14,-1.26,.672,-.26,1.13,.97,-.34]),(1.4,None),(2,BASE)],
 'stagger':[(0,BASE),(.36,[-.254,22,-18,9,0,-1.29,.454,.39,1.03,.605,.53]),
            (.77,[-.412,48,12,7,-.08,-.932,.45025,1.032,.59,.177,1.02]),(1.79,None),
            (2.27,[-.25,28,0,0,0,-1.14,.45025,.634,.936,.664,.56]),(2.8,BASE)],
 'death':[(0,BASE),(.43,[-.41,23,8,8,-.08,-1.19,.45025,.633,1.1,.38,.53]),
          (.94,[-.536,88,1,0,0,-1.15,.45025,1.261,.94,.177,1.534]),(1.6,None)]
}


def smooth(t):
    x = np.clip(t,0,1)
    return x*x*(3-2*x)


def controls(name,t):
    if name in LOOP:
        a = 2*np.pi*t/DURATION[name]
        if name=='idle':
            k = np.sin(a)
            return [.023*k,3+2*k,0,4,0,-1.092,.556+.019*k,.274,.98,.754+.026*k,.19]
        fast = name=='rush'
        k = np.cos(a)
        y = .036*np.cos(2*a)
        return [y-(.156 if fast else .054),31 if fast else 5,-21+8*k if fast else 10*k,
                4+4*k,.057*np.sin(a),-1.169,.59+y,.204+.32*k,.98,.876+y,.595-.35*k]
    rows = KEYS[name]
    old = rows[0][1]
    for (start,_),(stop,new) in zip(rows,rows[1:]):
        new = new or old
        if t<=stop:
            spans = np.full(11,start)
            if stop==HIT.get(name):
                spans[:] = LOAD[name]
                spans[:5] -= [.058,.025,.024,.018,.04]
                if name=='leap':
                    spans[0]=start
            return np.array(old)+(np.subtract(new,old))*smooth((t-spans)/(stop-spans))
        old = new
    return old


def align(a,b):
    x,y = a/np.linalg.norm(a), b/np.linalg.norm(b)
    return Rot.from_quat([*np.cross(x,y),1+np.dot(x,y)]).as_matrix()


def pose(name,t):
    v = controls(name,t)
    y,pitch,yaw,roll,x = v[:5]
    airborne = max(0,y) if name=='leap' else 0
    pos,world,local = {},{},{}
    def put(b,R=np.eye(3),target=None):
        parent,rest = REST[b]
        Q = world.get(parent,np.eye(3))
        origin = pos.get(parent,np.zeros(3))
        if target is None:
            target = origin+Q@np.subtract(rest,REST[parent][1] if parent else (0,0,0))
        pos[b],world[b] = np.array(target),R
        local[b] = (Q.T@(target-origin),Rot.from_matrix(Q.T@R).as_quat())

    def bend(a,b,c,goal,pole):
        origin=pos[REST[a][0]]+world[REST[a][0]]@np.subtract(REST[a][1],REST[REST[a][0]][1])
        u,w = [np.subtract(REST[j][1],REST[i][1]) for i,j in [(a,b),(b,c)]]
        d = goal-origin
        length = np.linalg.norm(d)
        d /= length
        i,j = np.linalg.norm(u),np.linalg.norm(w)
        if a.startswith('arm') and length>i+j+.072:
            length=i+j+.072
            goal=origin+d*length
        along = (i*i-j*j+length*length)/(2*length)
        perp = pole-d*np.dot(pole,d)
        mid = origin+d*along+perp/np.linalg.norm(perp)*np.sqrt(max(.0001,i*i-along*along))
        if a.startswith('thigh'):
            # Clearance of the pitched shin shield when kneeling.
            mid[1]=max(mid[1],.388)
        put(a,align(u,mid-origin))
        put(b,align(w,goal-mid),mid)
        orientation=np.eye(3)
        if c=='hand.L' and name in ('jab','jab2'):
            k=smooth((t-.47)/.13) if name=='jab' else 1-smooth((t-.10)/.36)
            orientation=Rot.from_euler('x',-66*k,degrees=True).as_matrix()
        if c=='hand.R' and name=='jab2':
            k=smooth((t-.23)/.45)*(1-smooth((t-1.26)/.59))
            orientation=Rot.from_euler('x',-69*k,degrees=True).as_matrix()
        put(c,orientation,goal)

    put('root')
    R = lambda f: Rot.from_euler('xyz',np.array([pitch,yaw,roll])*f,degrees=True).as_matrix()
    put('hips',R(.23),[x,.94+y,0])
    put('spine',R(.62))
    put('chest',R(1))
    put('head',R(.55 if name!='death' else 1))
    for side,k in [(-1,'.R'),(1,'.L')]:
        foot = np.array(REST['foot'+k][1])
        foot[1]+=airborne
        if name in ('walk','rush'):
            q=(t/DURATION[name]+(.5 if side>0 else 0))%1
            stride=.35 if name=='rush' else .242
            foot[2]+=stride*(1-4*q if q<.5 else -1+2*smooth(2*q-1))
            foot[1]+=(.21 if name=='rush' else .125)*max(0,-np.sin(q*2*np.pi))**2
        if name=='rush_ready' and side<0:
            foot[2]-=.34*smooth((t-.61)/.28)*(1-smooth((t-.91)/.19))
            foot[1]+=.074*np.sin(np.pi*np.clip((t-.39)/.22,0,1))**2
        if name=='stagger' and side<0:
            q=smooth((t-.31)/.44)*(1-smooth((t-1.8)/.57))
            foot[2]-=.405*q
        bend('thigh'+k,'shin'+k,'foot'+k,foot,np.array([side*.16,0,1]))
        target=np.array(v[5:8] if side<0 else v[8:11])
        target[1]+=airborne
        bend('arm'+k,'fore'+k,'hand'+k,target,np.array([side*.67,-.32,-1.]))
    return local


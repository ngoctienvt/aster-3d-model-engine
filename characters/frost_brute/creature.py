"""Giáp Sương. Author directly in glTF metres, Y up and +Z forward."""
from pathlib import Path
import sys
import numpy as np
from scipy.spatial import ConvexHull


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT/'props/creature')]
from meshkit import shape, _rot_matrix
from motion_frost_brute import REST

NAME, BUILD_MODE, TRIANGLES = 'frost_brute', 'mesh', 26000
OUT = ROOT/'props/out'/NAME/'next'
PALETTE = '23252e 353744 414556 55596c 71768a 929ab1 a9b6c6 c4cfe0 e6ebf0 f7faff c9a8ff f1ddff'.split()
EYE = (.064,1.932,.565)


class Sculpture:
    def __init__(self):
        self.parts = {i: [] for i in range(11)}

    def hull(self, points, color, bone, part=0):
        v = np.array(points)
        h = ConvexHull(v)
        f = h.simplices.copy()
        a,b,c = v[f].transpose(1,0,2)
        flip = (np.cross(b-a,c-a)*h.equations[:,:3]).sum(1)<0
        f[flip] = f[flip,::-1]
        self.parts[part].append((bone,color,v[f]))

    def stone(self,bone,c,r,col=2,part=0,rot=(0,0,0),taper=0,n=16):
        rings = []
        if max(r)<.12:
            n=8
        elif n<10:
            n=13
        for y,k in [(-1,.46),(-.91,.71),(-.65,.903),(-.27,.989),(.19,1),(.6,.918),(.894,.719),(1,.42)]:
            a = (np.arange(n)+.5)*2*np.pi/n
            w = k*(1+y*taper)
            rings.extend(np.stack([w*np.sin(a),a*0+y,w*np.cos(a)],1))
        self.hull(np.array(rings)*r@_rot_matrix(rot).T+c,col,bone,part)

    def cuff(self,part,centre,radii):
        from tracery import gauntlet
        self.parts[part].extend(gauntlet(centre,radii))

    def bar(self,bone,a,b,r,col,part=0,end=1):
        axis = np.subtract(b,a)
        z = axis/np.linalg.norm(axis)
        u = np.cross(z,[0,0,1] if abs(z[2])<.9 else [1,0,0])
        u /= np.linalg.norm(u)
        v = np.cross(z,u)
        ring = np.array([np.cos(t)*u+np.sin(t)*v for t in np.arange(7)*np.pi*2/7])*r
        rim=np.vstack([a+ring,b+ring*end])
        if col==10:
            # Inset the seam into the stone instead of leaving a luminous wire in midair.
            base=rim.copy()
            base[:,2]*=.53
            rim=np.vstack([rim,base])
        self.hull(rim,col,bone,part)

    def line(self,bone,pts,r=.012,col=10,part=0):
        for a,b in zip(pts,pts[1:]):
            self.bar(bone,a,b,r,col,part,.8)

    def plate(self,bone,x,y,z,w,h,d,part,col=8,side=1):
        # Lancet with a bevel and raised central rib.
        profile = [(0,1),(.7,.59),(1,.13),(.92,-.57),(0,-1),(-.92,-.57),(-1,.13),(-.7,.59)]
        self.hull([(x+a*w*k,y+b*h*k,z+side*d*t) for k,t in [(.77,-1),(1,0),(.84,.68),(.35,1)] for a,b in profile],col,bone,part)
        for s in (-1,1):
            self.line(bone,[(x,y+h*.77,z+side*d*.74),(x+s*w*.55,y+h*.31,z+side*d*.90),
                            (x+s*w*.62,y-h*.39,z+side*d*.86),(x,y-h*.77,z+side*d*.74)],w*.065,5 if part else 1,part)


def sculpt():
    g = Sculpture()
    st,bar,line,p = g.stone,g.bar,g.line,g.plate
    st('hips',(0,.91,0),(.411,.293,.31),1)
    st('spine',(0,1.18,0),(.443,.39,.32),2,taper=.15)
    st('chest',(0,1.53,.005),(.64,.48,.38),2,taper=.21,n=22)
    st('chest',(0,1.81,.035),(.575,.21,.35),1)
    p('chest',0,1.45,.363,.22,.42,.068,0,3)
    st('hips',(0,.904,.178),(.223,.211,.139),2,taper=.26)
    line('hips',[(.004,.821,.312),(-.02,.934,.329),(.008,1.013,.33)],.012)
    for s in (-1,1):
        line('spine',[(0,1.005,.333),(s*.125,1.117,.344),(s*.136,1.226,.367),(s*.238,1.313,.396)],.016)
        line('spine',[(0,1.005,-.372),(s*.167,1.164,-.387),(s*.181,1.294,-.365)],.013)
    st('spine',(0,1.157,-.11),(.424,.35,.27),2)
    for s in [-1,1]:
        suff = '.R' if s<0 else '.L'
        thigh,shin,foot,arm,fore,hand = [b+suff for b in ('thigh','shin','foot','arm','fore','hand')]
        st(thigh,(s*.356,.782,.01),(.247,.34,.247),2,rot=(0,0,16*s),taper=.08)
        st(shin,(s*.463,.414,.012),(.201,.297,.192),2,taper=.18)
        st(shin,(s*.45,.584,.11),(.178,.147,.151),3)
        st(foot,(s*.49,.122,.064),(.29,.122,.311),2,taper=-.16)
        for j in [-1,0,1]:
            st(foot,(s*.49+j*.135,.087,.285),(.099,.087,.143),3,n=7)
        line(shin,[(s*.48,.255,.16),(s*.44,.38,.207),(s*.49,.47,.204),(s*.43,.573,.255)])
        p(shin,s*.46,.429,.208,.194,.287,.105,1+(s>0))
        st('chest',(s*.36,1.784,-.008),(.391,.195,.366),2,rot=(0,0,-s*12))
        st('chest',(s*.279,1.521,.146),(.302,.275,.232),3,rot=(0,0,-s*24))
        st(thigh,(s*.486,.778,.082),(.155,.237,.195),3,rot=(0,0,16*s))
        st(arm,(s*.645,1.673,0),(.321,.332,.332),2)
        st(arm,(s*.783,1.443,-.026),(.221,.302,.241),2,rot=(0,0,s*26))
        st(fore,(s*.91,1.174,-.015),(.21,.248,.212),1)
        st(fore,(s*.98,.987,.051),(.216,.293,.227),3,rot=(-18,0,s*12),taper=.13)
        a=3+(s>0)
        st(arm,(s*.717,1.805,0),(.415 if s<0 else .346,.319 if s<0 else .227,.392),8,a,rot=(0,0,-s*22),taper=-.25)
        def relief(u,v):
            depth=np.sqrt(max(.05,1-.92*(u*u+v*v)))
            local=[s*u*(.415 if s<0 else .346),v*(.319 if s<0 else .227),.391*depth*(1-v*.25)]
            return _rot_matrix((0,0,-s*22))@local+[s*.717,1.805,0]

        # The two arch mouldings travel around the pauldron.
        for i in range(2):
            arc=[]
            for angle in np.linspace(.11,2.78,11):
                radius=.76-.20*i
                u,v=radius*np.cos(angle),radius*np.sin(angle)-.19
                arc.append(relief(u,v))
            line(arm,arc,.016,6,a)
        # An inset arch carries the eye from the breastplate to the shoulder.
        arch=[]
        for u,v in [(-.31,-.59),(-.31,-.31),(-.19,-.12),(0,.065),(.19,-.12),(.31,-.31),(.31,-.59)]:
            arch.append(relief(u,v))
        line(arm,arch,.019,5,a)
        for k in range(3):
            line('chest',[(s*.054,1.28-k*.067,.36),(s*.261,1.39-k*.067,.312),(s*.418,1.476-k*.067,.217)],.022,3)
        for z in (-1,1):
            line('chest',[(s*.035,1.116,z*.221),(s*.156,1.244,z*.261),(s*.156,1.356,z*.342),
                          (s*.32,1.456,z*.343),(s*.44,1.684,z*.274)],.016)
        p('chest',s*.237,1.488,.331,.263,.41,.135,5+(s>0))
        line('chest',[(0,1.723,.467),(s*.108,1.556,.48),(s*.106,1.233,.46),(0,1.092,.407)],.028,7,5+(s>0))
        line('chest',[(s*.042,1.58,.458),(s*.044,1.209,.451)],.012,6,5+(s>0))
        st('head',(s*.072,1.989,.518),(.111,.044,.056),4,rot=(0,0,s*21))
        st('head',(s*EYE[0],*EYE[1:]),(.048,.021,.022),11,rot=(0,0,s*21))
        st('head',(s*.104,1.87,.476),(.045,.099,.069),3,rot=(0,0,-s*19))

    st('head',(0,1.939,.387),(.182,.191,.162),1)
    st('head',(0,1.846,.496),(.086,.113,.07),2)
    p('head',0,2.028,.51,.066,.11,.053,0,5)
    p('chest',0,1.611,-.309,.548,.526,.181,7,8,-1)
    for x in [-.319,.319]:
        p('chest',x,1.597,-.443,.14,.262,.054,7,8,-1)
    for a,b,r,i in [((-.57,1.932,-.11),(-1.31,2.695,-1.104),.26,3),
                    ((-.79,1.835,-.03),(-1.347,2.292,-1.016),.182,3),
                    ((-.06,1.82,-.096),(-.73,2.625,-.397),.251,7)]:
        bar('arm.R' if i==3 else 'chest',a,b,r,8,i,.027)
    st('hand.L',(.974,.746,.16),(.157,.161,.173),2)
    for j in range(4):
        st('hand.L',(.883+j*.062,.687,.25),(.044,.079,.086),3)
    st('hand.L',(.854,.777,.253),(.066,.095,.076),3,rot=(0,0,-26))
    b='hand.R'
    st(b,(-1.09,.609,.238),(.354,.364,.348),2)
    st(b,(-1.09,.527,.137),(.384,.303,.32),7,10,taper=.15,n=20)
    for j in range(4):
        x=-1.34+j*.166
        st(b,(x,.437,.41),(.106,.181,.16),3)
        st(b,(x,.40135,.442),(.11,.201,.181),8,10,rot=(-15,0,0),n=8)
        line(b,[(x-.038,.54,.546),(x+.015,.398,.57),(x-.014,.326,.533)])
    st(b,(-.823,.528,.455),(.123,.177,.129),3,rot=(-20,0,-21))
    st(b,(-.807,.511,.47),(.144,.181,.161),7,10,rot=(-20,0,-21))
    g.cuff(9,(-1.092,.714,.19),(.464,.229,.465))
    st(b,(-1.092,.82,.148),(.381,.124,.322),5,8,n=12)
    g.cuff(8,(-1.111,1.045,.154),(.479,.254,.471))
    # Wrist seams and ribs of the dorsal shrine.
    p('chest',0,1.63,-.498,.18,.362,.051,7,8,-1)
    for s in [-1,1]:

        line('chest',[(0,1.093,-.213),(s*.132,1.199,-.234),(s*.172,1.331,-.266)],.015)
        line('chest',[(s*.065,1.257,.365),(s*.061,1.419,.368),(0,1.525,.363)],.009)
    for s in (-1,1):
        line('chest',[(0,1.657,.477),(s*.062,1.535,.484),(s*.061,1.301,.474)],.012,6,5+(s>0))
        line('chest',[(0,1.568,.484),(s*.033,1.489,.485),(s*.032,1.278,.47)],.009,7,5+(s>0))
    st('fore.L',(.937,1.015,.018),(.227,.285,.206),2)
    st('fore.R',(-.952,1.24,-.045),(.264,.304,.322),2)
    st('arm.R',(-.723,1.722,-.162),(.351,.299,.361),7,3,rot=(0,0,18),taper=-.22)
    st('chest',(0,1.61,-.334),(.43,.368,.137),8,7)
    for s in (-1,1):
        st('head',(s*.119,1.987,.411),(.066,.166,.114),3,rot=(0,0,s*26))
        p('head',s*.079,1.87,.523,.04,.081,.027,0,3)
    st('head',(0,1.94,.458),(.141,.145,.078),1)
    # The supporting arm tucks in. The glacier side fans out below the pauldron.
    for group in g.parts.values():
        for bone,_,faces in group:
            x,y,z=faces.transpose(2,0,1)
            if bone in ('arm.L','fore.L','hand.L'):
                x-=np.clip((1.91-y)*.245,.086,.177)
                if bone=='arm.L':
                    y-=.104
            if bone in ('arm.R','fore.R'):
                x-=np.clip((2.13-y)*.27,0,.184)
            if bone=='hand.R':
                z[:]=.084+(z-.238)*1.24
                y[:]=.58+(y-.61)*1.061
            if bone=='chest':
                z*=1.356
            if bone.startswith('foot'):
                z[:]=(z-.113)*1.54
    return g.parts


def build(out_dir=OUT):
    from glacier import export
    export(sculpt(),Path(out_dir)/'game',PALETTE,REST)


if __name__ == '__main__':
    build()

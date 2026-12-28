"""Adult sculpt in centimetres, independent of the illustrated portrait generators."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from shape import grid, surface, smooth, vec, sin, cos, pi, oval, rz, mix, tube, path
from portrait import SKULL, gauss as g

profile = SKULL.copy()
profile[:,1] *= np.interp(profile[:,0], [149,152,155,158,161,165,172],
                          [1.24, .974, .902, .89, .91, .953, 1])
profile[:,2] += np.interp(profile[:,0], [149,151,153,155,158,161,165,172],
                          [-.42, -.12, .06, -.32, -.39, .08, .04, 0])
section = PchipInterpolator(profile[:,0],profile[:,1:])


def mouth_relief(x,y):
    """Two peaks on the upper lip, paired lower pads and a tapered contact line."""
    a=abs(x)
    t=np.clip(a/2.08,0,1)
    width=1.-t*t
    seam=153.62-.046*np.exp(-(x/.26)**2)+.042*np.exp(-((a-.79)/.58)**2)-.051*t**3
    d=y-seam
    bow=np.exp(-((a-.48)/.32)**2)
    upper=width*(.204+.054*bow)
    lower=width*(.303+.043*np.exp(-((a-.55)/.39)**2))
    volume=(.245+.034*bow)*np.exp(-((d-upper)/(.105+.184*width))**2)
    volume+=.314*np.exp(-((d+lower)/(.125+.225*width))**2)
    volume-=.120*np.exp(-(d/(.057+.046*width))**2)
    return (.294*g(x,y,0,153.64,2.26,1.22)+volume*width**.87
            +.058*g(a,y,.29,154.97,.18,.52)-.034*g(x,y,0,155,.23,.56)
            -.107*g(a,y,2.01,153.57,.28,.221)-.162*g(x,y,0,152.59,1.21,.32)
            +.25*g(x,y,0,151.57,1.72,.86))


def relief(x,y):
    a=abs(x)
    # Brow, orbital hollow, cheekbone, lower lid and hollow under the cheek.
    orbit=(.27*g(a,y,3.38,161.13,2.25,.84)-.54*g(a,y,3.17,159.66,2.08,1.29)
           +.28*g(a,y,4.05,157.37,2.48,1.33)-.14*g(a,y,4.91,154.9,1.87,1.84)
           +.16*g(a,y,3.29,158.82,1.53,.31)-.11*g(a,y,1.87,158.96,.54,.61))
    # Dorsum, rounded tip, separate alae, recessed nares and columella.
    nose=(.924*g(x,y,0,157.58,.94,2.45)+1.05*g(x,y,0,156.08,.952,.858)
          +.55*g(a,y,.94,155.9,.455,.44)-.175*g(a,y,1.46,155.93,.23,.49)
          -.262*g(a,y,.734,155.69,.336,.146)+.17*g(x,y,0,155.61,.24,.36)
          -.16*g(x,y,0,155.32,1.13,.185))
    return orbit+nose+mouth_relief(x,y)


def depth(x,y):
    w,f,b=np.moveaxis(section(y),-1,0)
    co=np.sqrt(np.clip(1-(x/w)**2,0,1))
    return .5*(b+f)+(.5*(f-b)+relief(x,y))*co


def head(o):
    from orbital import eye
    u,v=grid(186,184)
    # Concentrate loops around the nose, vermilion border and eyelids.
    y=np.interp(v,[0,.087,.165,.335,.425,.59,.787,.924,1],
                [149.8,152,153.24,153.99,155,157,161,166,173.3])
    a=(u-.5)*2*pi
    a-=.74*sin(a)
    w,f,b=np.moveaxis(section(y),-1,0)
    x=w*sin(a)
    z=(b+f)*.5+(f-b)*.5*cos(a)+relief(x,y)*np.maximum(0,cos(a))
    # Keep the reference coordinates stable while facial proportions change.
    color=mix('f7d7be','ac6b50',.45*smooth((6-z)/6))
    # Preserve the mouth's texture coordinates as the philtrum lengthens.
    drop=.183*np.exp(-((y-153.55)/1.32)**4-(x/2.68)**4)*smooth(z/5.)
    surface(o,vec(x,y-drop,z),color,'Head','dermis',vec(x/18+.5,(y-150)/23),wrap=True)
    for s in (-1,1):
        oval(o,[s*7.44,157.9,-.12],[1.12,1.86,.79],'ecb599','Head','auricle',22,16,rz(-.29*s))
        oval(o,[s*7.79,158.16,.51],[.65,1.13,.36],'b77160','Head','auricle',16,10,rz(-.3*s))
        oval(o,[s*7.65,157.75,.766],[.44,.52,.15],'ebac94','Head','auricle',12,8)
        for i in range(2):
            curve=path([(s*7.71,156.31,.46),(s*(8.31-.19*i),157.01,.57+.21*i),
                        (s*(8.59-.28*i),158.59,.52+.24*i),(s*(8.19-.26*i),159.34,.62+.17*i),
                        (s*7.48,159.21,.57)],24)
            tube(o,curve,.125 if i==0 else .092,'e7aa91','Head','auricle',7)
        eye(o,s)

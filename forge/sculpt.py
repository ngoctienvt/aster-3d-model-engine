"""Continuous identity fields in metres, shared by the face, eyes and drawn strokes."""
import numpy as np
from shape import smooth, unit

FIELDS=('Bridge','Sockets','Spacing','Mouth','Chin','Brows','Smile')


def displace(key,p):
    x,y,z=p.T
    ax=np.abs(x)
    front=smooth((z-.009)/.036)
    delta=np.zeros_like(p)
    # Move the volume, not an isolated line: the lid and sclera follow the same field.
    if key=='Taper':
        # Reduce the breadth at the jaw angle and ease into a pointed chin.
        # Preserve the mouth width. The ears and skull stay on the standard rig.
        band=smooth((1.566-y)/.046)
        lower=smooth((1.55-y)/.049)
        delta[:,0]=-x*(.15*band+.234*lower)*(.9+.1*smooth(ax/.021))
        delta[:,1]=.00825*smooth((1.593-y)/.091)
        return delta
    if key=='Bridge':
        ridge=np.exp(-(x/.0112)**2-((y-1.578)/.028)**2)
        tip=np.exp(-(x/.0097)**2-((y-1.564)/.0106)**2)
        delta[:,2]=.0061*ridge+.0039*tip
        delta[:,1]=-.0014*tip
    elif key=='Sockets':
        orbit=np.exp(-((ax-.036)/.032)**4-((y-1.596)/.025)**4)
        delta[:,2]=-.0066*orbit*smooth(ax/.016)
    elif key=='Spacing':
        mask=smooth(ax/.016)*smooth((.083-ax)/.025)*np.exp(-((y-1.604)/.042)**4)
        delta[:,0]=.0052*np.sign(x)*mask
    elif key=='Mouth':
        mask=np.exp(-((y-1.539)/.014)**4-(ax/.032)**4)
        delta[:,0]=.305*x*mask
        delta[:,1]=.18*(y-1.539)*mask
        delta[:,2]=.0017*mask
    elif key=='Chin':
        mask=smooth((1.54-y)/.041)*smooth((y-1.416)/.046)
        delta[:,1]=-.0086*mask
        delta[:,2]=.0045*mask
        delta[:,0]=-.079*x*mask
    elif key=='Brows':
        mask=smooth((y-1.609)/.014)*smooth((1.652-y)/.021)*smooth((.075-ax)/.022)
        delta[:,1]=.31*(ax-.033)*mask
    elif key=='Smile':
        mask=np.exp(-((y-1.54)/.014)**2)*smooth((.047-ax)/.026)
        delta[:,1]=.0049*smooth(ax/.018)*mask
        delta[:,0]=.115*x*mask
        delta[:,2]=.0015*mask
    else:
        raise KeyError(key)
    return delta*front[:,None]


def normal_delta(key,p,n,base):
    # Transform normals by the inverse transpose at every vertex, including the nose tip.
    eps=.00002
    eye=np.eye(3)
    jac=eye+np.stack([(displace(key,p+e*eps)-base)/eps for e in eye],axis=1)
    return unit(np.linalg.solve(jac,n[...,None])[...,0])-n

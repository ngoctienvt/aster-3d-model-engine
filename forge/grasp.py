"""Shared grip coordinates for prop sockets, finger arcs and the glove cuff."""
import numpy as np
from shape import unit, smooth, path

# Positions in centimetres. Axes run along the grip from pommel toward blade.
SOCKETS = {
    'GripR': ((-24.16,79.29,4.27),(-.78,-.403,.56)),
    'GripL': ((24.19,79.38,4.53),(.15,.97,.22)),
    'GripPole': ((-24.16,79.29,4.27),(-.121,.931,.34)),
    'GripFan': ((24.52,79.3,4.52),(.79,.52,.31)),
}
SOCKET_BY_PROP = {**dict.fromkeys(('saber','greatsword','dagger','hammer','jian'),'GripR'),
                  **dict.fromkeys(('staff','halberd','bow'),'GripPole'),
                  **dict.fromkeys(('shield','book'),'GripL'),'fan':'GripFan'}


def axes(key):
    center,axis = SOCKETS[key]
    along = unit(np.asarray(axis))
    s = np.sign(center[0])
    side = np.array([s,.12,-.19])
    outward = unit(side-along*(side@along))
    up = np.cross(along,outward)*s
    return s,np.asarray(center),np.stack([outward,up,along])


def bent_finger(q, digit, center, basis):
    width = 10 if digit==4 else 9
    rings = q.reshape(-1,width,3)
    original = rings[:,:-1].mean(1)
    radius = np.linalg.norm(rings-original[:,None],axis=2)
    if digit==4:
        # The thumb crosses above the index finger and joins the palm near the wrist.
        local = [(1.71,4.25,1.81),(.58,3.44,2.12),(-1.41,2.39,2.69),
                 (-2.52,.79,2.89),(-2.48,-.82,2.51)]
    else:
        z = [2.63,.82,-.94,-2.52][digit]
        r = 2.35-.062*digit
        angle = np.linspace(.47,-3.90+(.62 if digit==3 else 0.),12)
        local = np.stack([r*np.cos(angle),r*np.sin(angle),z+.052*np.sin(2*angle)],axis=1)
    axis = path(local,len(original)-1)@basis+center
    if digit==4:
        axis[0] = original[0]
        axis[1] = .5*(original[1]+axis[1])
    tangent = unit(np.gradient(axis,axis=0))
    across = unit(np.cross(tangent,basis[2]))
    along = unit(np.cross(across,tangent))
    theta = np.linspace(0,2*np.pi,width)[None,:]
    n = np.sin(theta)[...,None]*across[:,None]+np.cos(theta)[...,None]*along[:,None]
    return (axis[:,None]+n*radius[...,None]).reshape(-1,3)


def deviation(key,p,fingers):
    s,center,basis=axes(key)
    q=p*100.
    # Rotate the lower palm into the handle frame, anchored at the wrist seam.
    mask=(q[:,0]*s>18.) & (q[:,1]<86.81)
    out=q.copy()
    partial=q[mask]
    base=np.stack([(partial[:,0]*s-26.62)*.76+3.06,
                   (partial[:,1]-79.17)*.89,partial[:,2]-3.56],axis=1)
    weight=smooth((86.81-partial[:,1])/6.78)
    out[mask] += (base@basis+center-partial)*weight[:,None]
    for side,digit,block in fingers:
        if side==s:
            out[block]=bent_finger(q[block],digit,center,basis)
    return (out-q)*.01

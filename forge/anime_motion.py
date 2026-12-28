"""Relative shape keys for the anime template. Keep the ink attached to moving margins."""
import numpy as np
from portrait import face_z
from anime import EYE_STEPS, LASH_STEPS, UPPER, LOWER

EXTRA = ['BlinkLeft','BlinkRight','Open','Joy','Wide','ScaleLeft','ScaleRight','Tilt','Taper','Almond']


def lid_anchors(p):
    # Each column of the opening must receive the same identity offset all the
    # way from the upper lid to the lower lid, including when the eye is closed.
    x = p[:,0]*100
    mid = 159.49+.29*(abs(x)-3.53)/2.14
    return np.column_stack((x,mid,face_z(x,mid)))*.01


def delta(key,p,material):
    x,y,z = (100*p).T
    t = (abs(x)-3.53)/2.14
    d = np.zeros_like(p)
    if material in ('anime-eye','anime-lid'):
        mid = 159.49+.29*t
        if key in ('Blink','BlinkLeft','BlinkRight','Joy'):
            target = mid-.53*np.maximum(0,1-t*t)
            if key=='Joy':
                target = mid+.65*np.maximum(0,1-t*t)
            if material=='anime-lid':
                # Both grid margins and spline strokes use three width samples.
                width = EYE_STEPS+1
                margins = 6*width
                stride = margins+3*(len(UPPER)+len(LOWER))*(LASH_STEPS+1)
                if len(y)!=2*stride:
                    raise ValueError("Lid margins or lash count changed")
                for start in (0,stride):
                    for i in (start,start+3*width):
                        strip = slice(i,i+3*width)
                        target[strip] += y[strip]-np.tile(y[i+width:i+2*width],3)
                    strokes = slice(start+margins,start+stride)
                    hairs = y[strokes].reshape(-1,LASH_STEPS+1,3)
                    # Shorten and rotate the tips down with the closing upper lid.
                    widths = hairs-hairs[:,:,1:2]
                    bend = -.45*(hairs[:,:,1:2]-hairs[:,0:1,1:2])
                    target[strokes] += (widths*.82+bend).ravel()
            d[:,1] = target-y
            d[:,2] = face_z(x,target)+(.16 if material=='anime-lid' else .04)-z
            if key!='Joy' and key!='Blink':
                d[x<0 if key=='BlinkLeft' else x>0] = 0
        elif key in ('Eyes','Wide'):
            # Uniform vertical scale is also cancelled during a wink by the runtime.
            d[:,1] = (y-mid)*(.34 if key=='Eyes' else .31)
            d[:,2] = face_z(x,y+d[:,1])-face_z(x,y)
        elif key=='Almond':
            # Move every point of a vertical eye column together. As with Tilt,
            # ScaleLeft/Right cancel the aperture contribution on a closed eye.
            d[:,0]=-.17*(x-np.sign(x)*3.53)
            d[:,1]=-.18*(y-mid)-.19+.065*t+.062*(1.-t*t)
            if material=='anime-lid':
                width=EYE_STEPS+1
                stride=6*width+3*(len(UPPER)+len(LOWER))*(LASH_STEPS+1)
                for start in (0,stride):
                    for i,factor in ((start,.90),(start+3*width,.39)):
                        sel=slice(i,i+3*width)
                        d[sel,1]+=factor*(y[sel]-np.tile(y[i+width:i+2*width],3))
                    hairs=slice(start+6*width,start+stride)
                    points=y[hairs].reshape(-1,LASH_STEPS+1,3)
                    d[hairs,1]+=.59*(points-points[:,:,1:2]).ravel()
            # Anchor the common depth change on the lid axis. The moving part
            # must be linear in Eyes so that a closing lid also cancels it in Z.
            target=mid-.19+.065*t+.062*(1.-t*t)
            d[:,2]=face_z(x+d[:,0],target)-face_z(x,mid)
            d[:,2]-=.18/.34*(face_z(x,y+.34*(y-mid))-face_z(x,y))
        elif key=='Tilt':
            d[:,1] = .43*t-.23*(y-mid)
            d[:,2] = face_z(x,mid+.43*t)-face_z(x,mid)
            d[:,2]-=.23/.34*(face_z(x,y+.34*(y-mid))-face_z(x,y))
        elif key in ('ScaleLeft','ScaleRight'):
            d = -100*delta('Eyes',p,material)
            d[x<0 if key=='ScaleLeft' else x>0] = 0
    elif key=='Almond' and material in ('anime-brow','ink'):
        if material=='anime-brow':
            d[:,1]=-.82
        else:
            # Only lower the crease above the moving lid.
            d[:,1]=-.46*np.clip((y-159.9)/.52,0.,1.)
        d[:,2]=face_z(x,y+d[:,1])-face_z(x,y)
    elif key=='Open' and material in ('anime-mouth','anime-upper','anime-lower'):
        r = x/1.53
        curve = np.maximum(.001,1-r*r)**.76
        if material=='anime-mouth':
            v = .5+.5*(y-153.83-.055*r*r)/(.013+.045*curve)
        else:
            v = 1. if material=='anime-upper' else 0.
        d[:,1] = (-.95+1.14*v)*curve
        d[:,2] = face_z(x,y+d[:,1])-face_z(x,y)
    elif key=='Wide' and material=='anime-brow':
        d[:,1] = .52
    return d*.01

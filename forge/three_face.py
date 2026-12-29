"""Bind-space portrait refinements. Do not change the index, UV or joint layout."""
import logging
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from shape import smooth
from anime_features import FEATURES, FIELDS


def prevent_folds(layer,rest,base,pos,indices):
    """Bound combinations of valid sliders that can still invert a small triangle."""
    tri=indices.reshape(-1,3)
    def areas(vertices):
        a,b,c=vertices[tri].transpose(1,0,2)
        return np.cross(b-a,c-a)
    normal=areas(rest)
    threshold=(normal*normal).sum(1)*.001
    def safe():
        return np.all((normal*areas(pos)).sum(1)>threshold)
    if safe():
        return
    delta=pos-base
    for amount in (.75,.5,.25,.125,0.):
        pos[:]=base+delta*amount
        if safe():
            logging.warning('Limited %s portrait displacement to preserve triangle orientation',layer)
            return
    raise ValueError('The requested face inverts the base surface '+layer)


def surface_normals(attrs,indices):
    pos=attrs['POSITION']
    tri=indices.reshape(-1,3)
    a,b,c=pos[tri].transpose(1,0,2)
    area=np.cross(b-a,c-a)
    normals=np.zeros_like(pos)
    for col in tri.T:
        np.add.at(normals,col,area)
    length=np.linalg.norm(normals,axis=1,keepdims=True)
    attrs['NORMAL']=np.where(length>1.e-11,normals/length.clip(1.e-11),attrs['NORMAL'])


def face_surface(attrs):
    """Interpolate the front of the already fitted skull, excluding both ears."""
    xyz=attrs['POSITION']
    front=xyz[(xyz[:,2]>.028)&(xyz[:,1]<1.67)]
    return LinearNDInterpolator(front[:,:2],front[:,2])


def attach(pos,surface,offset):
    depth=surface(pos[:,:2])
    keep=np.isfinite(depth)
    pos[keep,2]=depth[keep]+np.broadcast_to(offset,len(pos))[keep]


def sculpt(attrs,original,layer,profile,indices,surface):
    if not any(key in profile for key in FIELDS):
        return
    pos=attrs['POSITION']
    base=pos.copy()
    x,y,z=original.T
    ax=abs(x)
    def value(key):
        return profile.get(key,0.)
    if layer=='anime-skin':
        front=smooth((z-.015)/.052)
        # A continuous arc between zygoma, lower jaw and chin. Keep the ears
        # attached and preserve the width at the corners of the mouth.
        t=np.clip((1.595-y)/.0973,0.,1.)
        side=smooth((ax-.014)/.027)
        arc=.12*value('JawArc')*np.exp(-((t-.58)/.245)**2)
        point=.46*value('ChinPoint')*t**3.65
        pos[:,0]*=1.+side*arc-point*(.55+.45*smooth(ax/.029))
        length=value('FaceLength')
        pos[:,1]-=(.013 if length>0 else .006)*length*smooth((t-.54)/.46)*(.5+.5*front)
        bridge=np.exp(-(x/.013)**2-((y-1.564)/.021)**2)
        pos[:,1]-=.008*value('NoseDrop')*front*bridge
        pos[:,2]+=.0016*max(0.,value('NoseDrop'))*front*bridge
        prevent_folds(layer,original,base,pos,indices)
        surface_normals(attrs,indices)
        return face_surface(attrs)
    if layer=='anime-brow' and any(k in profile for k in FEATURES['eyes']):
        strip=pos.reshape(-1,3,3)
        half=strip[:,:,1]-strip[:,1:2,1]
        pos[:,1]+=.009*value('BrowHeight')+.66*value('BrowWeight')*half.ravel()
        if 'BrowSpan' in profile:
            size=.035+.032*value('BrowSpan')
            mid=.036+.015*value('BrowCenter')
            u=(ax-.0138)/.0459
            pos[:,0]=np.sign(x)*(mid+size*(u-.5))
            if size<.015:
                for side in strip.reshape(2,-1,3,3):
                    band=side[:,:,1]
                    band[:]=band.mean()+.08*(band-band.mean())+.92*(band-band[:,1:2])
        else:
            pos[:,0]+=.17*(x-np.sign(x)*.036)
        attach(pos,surface,.00105)
    if layer=='anime-lid' and 'LashWeight' in profile:
        # Narrow eyes need the lash stroke to thin with the resting aperture.
        for block in pos.reshape(2,-1,3):
            for start in (0,135):
                rows=block[start:start+135].reshape(3,45,3)
                rows[:,:,1]+=.47*value('LashWeight')*(rows[:,:,1]-rows[1:2,:,1])
            strength=max(0.,value('BrowWeight'))
            lashes=block[270:].reshape(-1,11,3,3)
            lashes[:]-=.77*strength*(lashes-lashes[:,:1])
        # Preserve a fine upward tip at the outer canthus.
        tip=smooth((ax-.049)/.014)*(1.-max(0.,value('BrowWeight')))
        pos[:,1]+=.0024*tip
        pos[:,0]+=.0028*tip*np.sign(x)
    if layer in ('anime-mouth','anime-upper','anime-lower') and any(k in profile for k in FEATURES['mouth']):
        shift=.009*value('LipHeight')
        pos[:,1]+=shift
        if layer!='anime-mouth':
            sign=1 if layer=='anime-upper' else -1
            u=ax/.0153
            band=attrs['TEXCOORD_0'][:,1]
            curve=np.maximum(0.,1.-u*u)
            cupid=1.-.45*np.exp(-(u/.16)**2) if sign==1 else 1.
            volume=value('LipVolume')
            if volume<0:
                y_rows=pos[:,1].reshape(3,-1)
                y_rows+=.46*volume*(y_rows-y_rows[:1])
            else:
                pos[:,1]+=sign*.0042*band*curve*cupid*volume
            attach(pos,surface,.00078)
            pos[:,2]+=.00026*curve*value('LipVolume')
        else:
            attach(pos,surface,.0012)
    if layer in ('anime-brow','anime-lid','anime-mouth','anime-lower','anime-upper'):
        prevent_folds(layer,original,base,pos,indices)
    return surface


def makeup(color,attrs,layer,profile):
    if not any(key in profile for key in FIELDS):
        return color
    dark=profile.get('LipShade',0.)
    mature=max(0.,profile.get('BrowWeight',0.))
    if layer=='anime-skin' and 'BrowWeight' in profile:
        # Preserve the sampled albedo while softening the fixed pink cheek stamp.
        patch=attrs['TEXCOORD_0']
        cheek=np.exp(-((abs(patch[:,0]-.5)-.25)/.153)**2-((patch[:,1]-.325)/.063)**2)
        color=color*(1.+cheek[:,None]*np.array([0.,.25,.23])*(1.+.55*mature))
    if layer in ('anime-lower','anime-upper') and any(k in profile for k in FEATURES['mouth']):
        ramp=np.repeat([0.,.5,1.],len(color)//3)[:,None]
        base=np.array([.72,.185,.205]) if layer=='anime-lower' else np.array([.52,.086,.1])
        base=base*(1.-dark)+dark*np.array([.081,.018,.035])
        strength=np.clip(.86+.14*dark-.32*mature,0.,1.)*(1.-ramp*(.55-.4*dark))
        tone=np.array([.98,.65,.55]) if layer=='anime-lower' else np.array([.93,.52,.46])
        color=tone*(1.-strength)+base*strength
    if layer=='anime-mouth':
        color*=1.-.66*dark
    return np.clip(color,0.,1.)

"""Procedural linear data maps for the ported anime shaders. UV origin matches the GLB."""
import logging
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt
from shape import smooth


def save(dest, name, field):
    if not np.isfinite(field).all():
        raise ValueError('Invalid map '+name)
    im = Image.fromarray(np.round(np.clip(field,0,1)*255).astype('uint8'))
    im.save(dest/(name+'.png'))
    logging.info('map=%s size=%s channels=%s',name,im.size,im.mode)


def face(dest, shape=None):
    # Encode the angle at which the cheek falls into shadow. R faces forward,
    # alpha faces back. Blending both channels hides the seam at side light.
    t = (np.arange(512)+.5)/512
    x,h = np.meshgrid(t*2-1,t)
    if shape:
        # Invert the displacement of the skin field in bind UV. Recompute the
        # shadow cutoffs as the bridge, cheek width and eye sockets move.
        y=1.4977+h*.2356
        x=x*(1.+.105*shape.get('Cheeks',0)*smooth((1.616-y)/.064))
        x*=1.+.13*shape.get('Jaw',0)*smooth((1.566-y)/.063)
        x*=1.-.16*shape.get('Taper',0)*smooth((1.566-y)/.054)
        h=h-.034*shape.get('Chin',0)*smooth((1.54-y)/.044)
        if 'JawArc' in shape or 'ChinPoint' in shape:
            t=np.clip((1.595-y)/.0973,0.,1.)
            x*=1.+.12*shape.get('JawArc',0)*np.exp(-((t-.58)/.245)**2)
            x*=1.-.46*shape.get('ChinPoint',0)*t**3.65
        length=shape.get('FaceLength',0.)
        h=h-(.055 if length>0 else .025)*length*smooth((1.54-y)/.044)
    cheek = .087*np.exp(-((h-.331)*11)**2)
    chin = .095*(1-smooth((h-.04)/.19))
    socket = .05*np.exp(-((h-.441)*19)**2)
    taper = smooth((.321-h)/.067)
    nose = .235*np.exp(-((x+.033+.024*taper)/(.023+.045*taper))**2-((h-.277)/.031)**2)
    angle = 1.+.77*x+cheek-chin-socket-nose
    if shape:
        angle-=nose*(.35*shape.get('Bridge',0)+.15*shape.get('NoseDrop',0))+socket*.53*shape.get('Sockets',0)
        angle+=cheek*.12*shape.get('Spacing',0)
    mask = np.stack([np.clip(angle,0,1),np.zeros_like(x),np.zeros_like(x),np.clip(angle-1.,0,1)],-1)
    save(dest,'anime-sdf',mask)
    if shape is not None:
        return
    # The three curves are neutral at both ends to prevent visible hard seams.
    u = (np.arange(512)+.5)/512
    ramps = []
    for a,b,feather in [(.19,.83,.125),(.31,.75,.068),(.29,.72,.081)]:
        shine = smooth((u-a)/feather)*smooth((b-u)/feather)
        ramps.append(.5+.5*shine)
    # Repeatable 1D strand signal, normalised for direct lookup at any zoom.
    rng = np.random.default_rng(407)
    freq = np.arange(1,8)
    waves = np.sin((u[:,None]*freq+rng.random(len(freq)))*2*np.pi)
    signal = (waves/freq**.58).sum(1)*.36
    # A few tapered peaks rather than subpixel high-frequency shimmer.
    peaks = np.interp(u,[0,.095,.24,.258,.33,.45,.51,.56,.63,.78,.93,1],
                      [0,.7,-.15,-1,.26,.48,.1,.84,-.68,.17,-.23,0])
    ramps.append(.5+.42*peaks+.22*signal)
    save(dest,'anime-ramp',np.repeat(ramps,4,axis=0))


def fringe(dest,obj,*,exclude_scalp=False):
    """Project the actual front locks, storing signed distance in a 4 cm range."""
    size = 768
    image = Image.new('L',(size,size))
    draw = ImageDraw.Draw(image)
    for idx_s,(vertices,*_,triangles) in enumerate(obj.surfaces['anime-hair']):
        if exclude_scalp and obj.name=='anime-hairdeck' and idx_s==0:
            continue
        xyz = vertices*100
        x,y,z = xyz.T
        # Ignore the rear curtain and any locks behind the cheek plane.
        keep = (z>6.15)&(y>148.)
        uv = np.stack([x/18+.5,(y-149.77)/23.56],-1)
        for face_pts in uv[triangles[keep[triangles].all(1)]]:
            draw.polygon((face_pts*size).reshape(-1).tolist(),fill=255)
    mask = np.asarray(image)>0
    if obj.name=='anime-hairdeck' and mask.mean()<=.08:
        # A swept-back style may leave the entire forehead uncovered.
        logging.info('Open hairline, projected coverage %.3f',mask.mean())
        if not mask.any():
            save(dest,obj.name+'-shadow',np.zeros_like(mask,dtype=float))
            return
    elif not .08<mask.mean()<.8:
        raise ValueError('Unexpected fringe silhouette: '+obj.name)
    spacing = np.array([23.56,18.])/size
    d = distance_transform_edt(mask,spacing)-distance_transform_edt(~mask,spacing)
    save(dest,obj.name+'-shadow',.5+d/4)

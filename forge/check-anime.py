"""Regression for the attached skin shells, deformation fields and closing eye margins."""
import numpy as np
from PIL import Image
from glb import Part
from anime_hair import STYLES
from shape import smooth
from anime import head, EYE_STEPS
from morph import deltas, targets
from verify import read, ROOT


def check_maps():
    masks = []
    for name in STYLES:
        read(ROOT/('models/'+name+'.glb'))
        with Image.open(ROOT/('models/'+name+'-shadow.png')) as img:
            mask = np.asarray(img)
            assert mask.shape==(768,768) and np.min(mask)==0 and np.max(mask)==255
            assert all(np.count_nonzero((mask>127)!=(other>127))>5000 for other in masks)
            masks.append(mask)
    # Sweep the same R/A shadow thresholds as faceShadow() through side lighting.
    with Image.open(ROOT/'models/anime-sdf.png') as img:
        data = np.asarray(img)[::6,::6]/255.
        assert data.shape==(86,86,4)
    angles = np.linspace(0,2,401)
    blend = smooth((angles-.88)/.24)
    width = .022
    front = np.clip(angles,0,1)
    back = np.clip(angles-1,0,1)
    threshold = (front*(1-blend)+back*blend)*(1+2*width)-width
    field = data[...,0,None]*(1-blend)+data[...,3,None]*blend
    lit = smooth(.5+(field-threshold)/(2*width))
    assert np.all(np.diff(lit,axis=-1)<1.e-6)
    assert lit[...,0].min()>.999 and lit[...,-1].max()<.001
    assert .44<lit[...,200].mean()<.56
    print('ANIME_MAPS fringes=',len(masks),'angles=',len(angles))


def check():
    read(ROOT/'models/anime.glb')
    part = Part('anime')
    head(part)
    rng = np.random.default_rng(2077)
    keys = ['Cheeks','Eyes','Jaw','Bridge','Sockets','Spacing','Mouth','Chin','Brows','Smile']
    count = 128
    identities = rng.uniform(-1,1,(count,len(keys)))
    # Preserve the original random sample, then exercise the extended face range.
    extended = np.column_stack((identities,rng.uniform(-1,1,count)))
    identities=np.vstack((np.column_stack((identities,np.zeros(count))),extended))
    keys.append('Taper')
    for mat, blocks in part.surfaces.items():
        for p,n,c,uv,j,w,f in blocks:
            assert np.isfinite([p,n,c]).all() and np.isfinite(uv).all()
            assert np.all(w.sum(axis=1)==1)
            if mat=='anime-skin':
                edges = np.vstack([f[:,[i,(i+1)%3]] for i in range(3)])
                e,uses = np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
                assert (uses==2).all() and len(p)-len(e)+len(f)==2
                assert len(np.unique(edges,axis=0))==len(edges)
                a,b,d = p[f].transpose(1,0,2)
                normals = np.cross(b-a,d-a)
                assert np.all((normals*n[f[:,0]]).sum(axis=1)>0)
                morphs = dict(zip(targets('anime'),deltas('anime',p,j,w,mat)))
                for idx,weights in enumerate(identities):
                    q = p+sum(morphs[key]*v for key,v in zip(keys,weights))
                    a,b,d = q[f].transpose(1,0,2)
                    alignment = (np.cross(b-a,d-a)*normals).sum(axis=1)
                    assert np.all(alignment>0), (idx,weights,alignment.min())
            if mat=='anime-eye':
                morphs = dict(zip(targets('anime'),deltas('anime',p,j,w,mat)))
                for shut in ['Blink','Joy']:
                    for size in [-1,0,1]:
                        q = p+morphs[shut]+size*(morphs['Eyes']+morphs['ScaleLeft']+morphs['ScaleRight'])
                        rows = q.reshape(-1,EYE_STEPS+1,3)
                        assert np.ptp(rows,axis=0).max()<1.e-7
                        # Each identity must close exactly, including extreme cheek and bridge settings.
                        for key in keys:
                            if key!='Eyes':
                                displaced = rows+morphs[key].reshape(rows.shape)
                                residual = np.ptp(displaced,axis=0).max()
                                assert residual<1.e-7,(shut,key,residual*1000,'mm')
                for shut in ['Blink','Joy']:
                    for tilt in [-1.,-.67,.4,1.]:
                        for almond in [0.,.5,1.]:
                            for size in (-1.,.63,1.):
                                scale=size-tilt*.23/.34-almond*.18/.34
                                q=p+morphs[shut]+tilt*morphs['Tilt']+almond*morphs['Almond']
                                q+=size*morphs['Eyes']+scale*(morphs['ScaleLeft']+morphs['ScaleRight'])
                                residual=np.ptp(q.reshape(-1,EYE_STEPS+1,3),axis=0).max()
                                assert residual<1.e-7,(shut,tilt,almond,size,residual*1000,'mm')
    print('ANIME_TOPOLOGY closed=3 identities=',len(identities),'margin_tests=12 extended=144')


if __name__=='__main__':
    check_maps()
    check()

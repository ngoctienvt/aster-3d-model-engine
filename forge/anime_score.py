"""Measurements from a fresh viewport. No identity or aesthetic pass is inferred."""
from copy import deepcopy
import cv2
import numpy as np
from PIL import Image
from anime_fit import landmarks, REGIONS, WEIGHTS
from anime_options import members
from anime_features import refine_region
from anime_contour import compare_outline
from anime_vision import detect, feature_masks, read_image

AREAS={'eyes':list(range(5,23)),'jaw':list(range(5)),'mouth':list(range(24,28)),'nose':[23]}


def visibility(directory):
    result={}
    for angle in (-35,0,35):
        counts={}
        pupils={}
        for label in ('bare','full'):
            with Image.open(directory/f'{label}{angle}.png') as im:
                r,g,b=np.asarray(im.convert('RGB')).transpose(2,0,1)
                eyes=[(r<80)&(g>180)&(b<80),(r>180)&(g<80)&(b<80)]
                counts[label]=[int(mask.sum()) for mask in eyes]
                pupils[label]=[int((mask&(b>41)).sum()) for mask in eyes]
        if min(counts['bare'])<8:
            raise ValueError('Unusable bare eye mask '+str(directory))
        percentages=[round(100*a/b,2) for a,b in zip(counts['full'],counts['bare'])]
        total=round(100*sum(counts['full'])/sum(counts['bare']),2)
        near=percentages[int(angle<0)] if angle else min(percentages)
        side=int(angle<0) if angle else int(np.argmin(percentages))
        n=pupils['bare'][side]
        center=round(100*pupils['full'][side]/n,2) if n>=8 else None
        result[str(angle)]={**counts,'eyes_pct':percentages,'combined_pct':total,'near_pct':near,
                            'near_pupil_pct':center,'warning':total<60. or near<60. or (center is not None and center<60.)}
    return result


def coverage(directory):
    # Visible skin in the central shirt region is a warning, not a proof of mesh intersection.
    out={}
    for name in ('coverage','stride'):
        path=directory/(name+'.png')
        if not path.exists():
            continue
        with Image.open(path) as im:
            r,g,b=np.asarray(im.convert('RGB')).transpose(2,0,1)
        h,w=r.shape
        exposed=(r>180)&(g<80)&(b<80)
        crop=exposed[int(.282*h):int(.49*h),int(.457*w):int(.543*w)]
        out[name]={'exposed_pixels':int(crop.sum()),'warning':crop.sum().item()>16}
    return out


def comparison(directory,source,analysis):
    result={'visibility':visibility(directory),'coverage':coverage(directory),'nme':None,'hair_iou':None,'pin_distance':None,'regions':{}}
    if source is None:
        return result
    if not analysis['normalizer_px']:
        result['unavailable']='reference lacks two clear eyes'
        return result
    detail=directory/'detail.png'
    rgb,alpha=read_image(detail if detail.is_file() else directory/'matched.png')
    found=detect(rgb)
    if not found:
        result['unavailable']='no reliable rendered face'
        return result
    _,measured=found
    width,height=analysis['size']
    ratio=len(rgb)/max(width,height)
    offset=(max(width,height)-np.array([width,height]))*.5
    if detail.is_file():
        span=analysis['camera']['pixels_m']*.46
        ratio=len(rgb)/span
        offset=span*.5-np.asarray(analysis['camera']['center'])
        result['measured_frame']='detail'
    points=np.array(analysis['points'])
    converted=measured[:,:2]/ratio-offset
    delta=converted-points[:,:2]
    normalizer=analysis['normalizer_px']
    errors=np.linalg.norm(delta,axis=1)/normalizer
    weights=WEIGHTS*np.minimum(points[:,2],measured[:,2]).clip(0.,1.)
    if min(weights[11:17].mean(),weights[17:23].mean())<.24:
        result['unavailable']='uncertain rendered eye positions'
        return result
    result['nme']=round(float(np.average(errors,weights=weights)),5)
    result['regions']={k:round(float(np.average(errors[ids],weights=weights[ids])),5)
                       for k,ids in AREAS.items() if weights[ids].sum()>.05}
    result['delta_px']=delta.round(3).tolist()
    result['points']=converted.round(3).tolist()
    result.update(compare_outline(rgb,analysis,ratio,offset))
    if analysis.get('outline',{}).get('radii') and 'contour_error' not in result:
        result['contour_unavailable']=True
    # Compare masks in the exact source frame, not after a second face alignment.
    _,_,_,base,_,_,scale=feature_masks(*source,points)
    _,_,_,candidate,accent,_,_=feature_masks(rgb,alpha,measured)
    a=cv2.warpAffine(base.astype('uint8'),np.array([[ratio,0,offset[0]*ratio],[0,ratio,offset[1]*ratio]]),
                     (len(rgb),len(rgb)),flags=cv2.INTER_NEAREST).astype(bool)
    if a.any() and candidate.any():
        measured_center=np.array(np.nonzero(candidate)).mean(axis=1)[::-1]
        source_center=np.array(np.nonzero(a)).mean(axis=1)[::-1]
        result['hair_delta']=((measured_center-source_center)/(ratio*normalizer)).round(4).tolist()
        result['hair_coverage']=round(float(candidate.sum()/a.sum()),4)
    area=(a|candidate).sum()
    if area:
        result['hair_iou']=round(float((a&candidate).sum()/area),4)
    mask_path=directory/'hairmask.png'
    if mask_path.is_file() and a.any():
        # Shader IDs keep dark hair distinguishable from a dark background. Limit
        # both masks to the same reference-relative crop used by feature_masks.
        with Image.open(mask_path) as mask:
            support=np.asarray(mask.convert('L'))>127
        if support.shape!=a.shape:
            raise ValueError('Misaligned hair mask')
        cx,cy=points[11:23,:2].mean(axis=0)+offset
        y,x=np.ogrid[:len(a),:a.shape[1]]
        x,y=(x/ratio-cx)/scale,(y/ratio-cy)/scale
        support&=(abs(x)<2.35)&(y> -3.52)&(y<2.8)&((abs(x)>.71)|(y<-.19))
        result['hair_mask_iou']=round(float((a&support).sum()/(a|support).sum()),4)
        regions={'fringe':(abs(x)<.84)&(y> -1.12)&(y<0.),
                 'crown':y<=-1.12,'left':(x<=-.84)&(y> -1.12),
                 'right':(x>=.84)&(y> -1.12)}
        result['hair_regions']={k:round(float((a&support&mask).sum()/((a|support)&mask).sum()),4)
                                for k,mask in regions.items() if ((a|support)&mask).sum()>=12}
    if analysis['cues']['pin'] is not None and accent.any():
        _,_,sizes,centers=cv2.connectedComponentsWithStats(accent.astype('uint8'))
        keep=sizes[1:,-1]>.012*(ratio*normalizer)**2
        if keep.any():
            distances=np.linalg.norm(centers[1:][keep]/ratio-offset-analysis['cues']['pin'],axis=1)
            result['pin_distance']=round(float(distances.min()/normalizer),4)
    return result


def loss(metrics):
    occult=0.
    for row in metrics['visibility'].values():
        areas=(row['near_pct'],row['combined_pct'],row.get('near_pupil_pct'))
        occult+=max(0.,.60-min(v for v in areas if v is not None)/100.)
    occult+=sum(1. for item in metrics.get('coverage',{}).values() if item['warning'])
    nme=metrics['nme']
    if 'unavailable' in metrics and metrics['unavailable']!='reference lacks two clear eyes':
        return 10.+occult
    hair=.042*(1.-metrics['hair_iou']) if metrics['hair_iou'] is not None else 0.
    # Twelve eye points must not hide a poor fit on the five contour points.
    regional=metrics.get('regions',{})
    shape=.29*regional.get('jaw',0.)+.09*regional.get('nose',0.)+.13*regional.get('mouth',0.)
    shape+=.62*metrics.get('contour_error',.08 if metrics.get('contour_unavailable') else 0.)
    return round(occult+(nme or 0.)+shape+hair+.018*(metrics['pin_distance'] or 0.),6)


def next_attempt(spec,cut,analysis,metrics,locks,tried):
    current,settings=deepcopy(spec),deepcopy(cut)
    blocked=members(locks)
    if current['outfit']['hair']=='anime-hairdeck':
        blocked.add('hair')  # Imported cards have no procedural sweep or knot.
    if (any(m['warning'] for m in metrics.get('coverage',{}).values()) and 'top' not in blocked
            and 'top' not in tried and current['outfit']['top']=='anime-coat' and settings['top']['ease']<2.1):
        settings['top']['ease']=min(2.1,settings['top']['ease']+.45)
        return current,settings,'top','visible central torso under the coat'
    if (any(m['warning'] for m in metrics['visibility'].values()) and 'hair' not in blocked
            and current['outfit']['hair'].startswith('anime-')):
        clearance=settings['hair']['clearance']
        if clearance<2.6:
            settings['hair']['clearance']=min(2.6,clearance+.78)
            return current,settings,'hair','fringe obscures the near eye'
    if not metrics['nme']:
        return None
    if metrics['pin_distance'] and metrics['pin_distance']>.16 and 'jewels' not in blocked and 'jewels' not in tried:
        if current['outfit']['jewels']=='anime-pin':
            pin=analysis['cues']['pin']
            target=(analysis['camera']['center'][1]-pin[1])/analysis['camera']['pixels_m']*100.-7.23
            settings['jewels']['high']=round(float(np.clip(target,-2.,3.)),2)
            return current,settings,'jewels','temple height differs'
    if ('hair' not in tried and 'hair' not in blocked and 'hair_delta' in metrics
            and metrics['hair_iou']<.62 and current['outfit']['hair'].startswith('anime-')):
        dx,dy=metrics['hair_delta']
        fringe=settings['hair']
        if current['outfit']['hair']=='anime-swept':
            # A tied style has no fringe. Adjust the gathering point, not the brow.
            fringe.update(sweep=round(float(np.clip(fringe['sweep']-1.5*dx,-1.,1.)),3))
            if fringe['knot']>.32:
                fringe['knot']=round(float(np.clip(fringe['knot']+.43*dy,.36,1.)),3)
        else:
            fringe.update(sweep=round(float(np.clip(fringe['sweep']-2.7*dx,-1.,1.)),3),
                          clearance=round(float(np.clip(fringe['clearance']+3.6*dy,0.,2.6)),3))
        if fringe!=cut['hair']:
            return current,settings,'hair','fringe silhouette centroid differs'
    region=refine_region(current['proportions'],analysis,metrics,blocked,tried)
    if region:
        return current,settings,region,'paired landmark residuals in the reference view'
    if metrics['nme']<=.038:
        return None
    # Approximate the viewport derivative with the same template and camera.
    camera=analysis['camera']
    profile=current['proportions']
    args=[camera[k] for k in ('yaw','pitch','roll','perspective')]
    def project(data):
        return landmarks({**data,**analysis['expression']},*args)*camera['pixels_m']
    base=project(profile)
    for region in sorted(metrics['regions'],key=metrics['regions'].get,reverse=True):
        keys=[k for k in REGIONS[region] if k!='IrisSize' and k not in blocked]
        if not keys or region in tried:
            continue
        ids=AREAS[region]
        jacobian=np.array([((project({**profile,k:profile.get(k,0.)+.01})-base)[ids]/.01).ravel() for k in keys]).T
        error=np.array(metrics['delta_px'])[ids].ravel()
        # Levenberg damping in pixels, with bounded steps to avoid expression leakage.
        ridge=(.022*analysis['normalizer_px'])**2
        correction=np.linalg.solve(jacobian.T@jacobian+ridge*np.eye(len(keys)),-jacobian.T@error)
        for k,d in zip(keys,correction):
            profile[k]=round(float(np.clip(profile.get(k,0.)+np.clip(d,-.36,.36),0. if k=='Almond' else -1.,1.)),4)
        if profile!=spec['proportions']:
            return current,settings,region,'largest visible landmark residual'
    return None

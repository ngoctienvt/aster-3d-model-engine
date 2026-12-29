"""Additional portrait measurements for the standalone Three.js authoring path."""
import numpy as np
from anime_fit import eye_line, landmarks
from anime_contour import outline
from anime_brows import brows

FEATURES={'jaw':('JawArc','ChinPoint','FaceLength'),
          'nose':('NoseDrop',),'eyes':('BrowHeight','BrowWeight','LashWeight','BrowSpan','BrowCenter'),
          'mouth':('LipHeight','LipVolume','LipShade')}
FIELDS=tuple(k for items in FEATURES.values() for k in items)


def bounded(value,lo=-1.,hi=1.):
    return round(float(np.clip(value,lo,hi)),4)


def sample(rgb,center,extent):
    x,y=center
    w,h=extent
    roi=rgb[max(0,round(y-h)):max(0,round(y+h+1)),max(0,round(x-w)):max(0,round(x+w+1))]
    return roi.reshape(-1,3).astype(float)


def palette(rgb,points,distance):
    # A median on the lit cheek is less sensitive to linework than the entire face.
    samples=[]
    for eye in (11,17):
        mid=points[eye:eye+6,:2].mean(0)
        samples.append(sample(rgb,mid+[0,.31*distance],np.array([.135,.11])*distance))
    cheek=np.vstack(samples)
    cheek=cheek[(cheek[:,0]>cheek[:,2]-5)&(cheek.mean(1)>75)]
    if len(cheek)<5:
        return None,0.
    tone=np.percentile(cheek,68,axis=0)
    # Keep the lighting of the photograph out of the diffuse albedo.
    skin=np.clip(.78*tone+.22*np.array([255,225,208])+[4,4,3],75,255)
    lip=sample(rgb,points[24:28,:2].mean(0),np.array([.128,.064])*distance)
    dark=0.
    if len(lip)>12:
        contrast=1.-np.percentile(lip.mean(1),55)/max(1,tone.mean())
        dark=bounded((contrast-.25)*2.5,0.,1.)
    return ''.join('%02x'%int(round(x)) for x in skin),dark


def refine(analysis,rgb,locked=None):
    """Keep camera, identity, occlusion and temporary expression separate."""
    locked=locked or {}
    profile=analysis['shape']
    expression=analysis['expression']
    pts=np.asarray(analysis['points'])
    camera=analysis['camera']
    center,axis=eye_line(pts)
    distance=np.linalg.norm(axis)
    along=axis/distance
    down=np.array([-along[1],along[0]])
    height=(pts[:,:2]-center)@down/distance
    cues=analysis['cues']
    beard=bool(cues.get('facewear','').startswith('ink-beard'))
    skin,dark=palette(rgb,pts,distance)
    if skin:
        cues['colors']['skin']=skin
    if not analysis['normalizer_px']:
        return
    if beard:
        dark=0.
        cues['uncertain'].append('mouth and chin below facial hair')
    # A lip contour in a drawing may include pigment on both lips.
    # It is not the opening of the mouth. Keep the quiet pose for dark lipstick.
    gap=(height[27]-height[25])
    expression['Open']=bounded(expression['Open']*(1.-.95*dark)*bounded((gap-.079)/.105,0.,1.),0.,.66)
    if beard:
        expression['Open']=0.
    expression['Blink']=min(expression['Blink'],.045)
    # Avoid compensating a long jaw with an inverted taper or pinching both lids
    # when a small source drives several independent morphs to their limits.
    profile['Taper']=max(-.12,profile['Taper'])
    profile['Cheeks']=bounded(profile['Cheeks']*.63)
    profile['Sockets']=bounded(profile['Sockets']*.94)
    profile['Chin']=bounded(profile['Chin']*.52)
    profile['Jaw']=bounded(profile['Jaw']*.62)
    profile['Mouth']=bounded(profile['Mouth']*.97)
    if beard:
        profile.update(Jaw=max(.3,profile['Jaw']),Chin=.26,Cheeks=-.18,Brows=.57,
                       Almond=.91,Sockets=-.12,Spacing=-.26,IrisSize=-.91)
    minimum=.57 if distance<45 else .53
    floor=(minimum-1.+.23*profile['EyeTilt']+.18*profile['Almond'])/.34
    profile['Eyes']=bounded(max(profile['Eyes'],floor))
    profile.update({k:v for k,v in locked.items() if k in profile})
    args=[camera[k] for k in ('yaw','pitch','roll','perspective')]
    predicted=landmarks({**profile,**expression},*args)*camera['pixels_m']+camera['center']
    delta=(pts[:,:2]-predicted)@down/camera['pixels_m']
    widths=(pts[:,:2]-center)@along
    ratio=(widths[3]-widths[1])/max(.1,widths[4]-widths[0])
    slant=min(1.,abs(camera['yaw'])/36.)
    # The lower outline is unreliable on the far side of a turned head.
    ratio=ratio*(1.-.77*slant)+.77*slant*.78
    lower=bounded((ratio-.79)*6.2)
    narrow=bounded((.85-ratio)*6.6+.29,0.,1.)
    if beard:
        lower,narrow=.38,.04
    heavy=bounded((height[2]-1.27)*1.4,0.,1.)*(1.-slant)
    shape={'JawArc':lower,'ChinPoint':narrow,
           'FaceLength':bounded(delta[2]/.013,-.42,.69),
           'NoseDrop':bounded(delta[23]/.008,-.68,.9),
           'LipHeight':bounded(-np.mean(delta[[24,26]])/.009,-.75,.72),
           'BrowHeight':bounded(-np.mean(delta[5:11])/.009,-.82,.8),
           'BrowWeight':bounded(1. if beard else heavy-.18+dark*.36),
           'LashWeight':bounded(-.87 if beard else -.17+.36*dark),
           'LipVolume':bounded(-.55 if beard else .68+dark*.32),
           'LipShade':dark}
    if beard:
        shape.update(LipHeight=-.89,NoseDrop=.88,BrowHeight=-.7,FaceLength=.34)
    strokes=brows(rgb,pts,camera)
    if strokes:
        analysis['brow_strokes']=strokes
        scale=strokes['metres_per_eye']
        strong=bounded((strokes['weight']-.046)/.029,0.,1.)
        shape.update(BrowSpan=bounded((strokes['span']*scale-.035)/.032),
                     BrowCenter=bounded((strokes['center']*scale-.036)/.015),
                     BrowWeight=bounded((strokes['weight']*scale/.00255-1.)/.72,-.48,1.))
        if strong>0:
            shape.update(LashWeight=bounded(shape['LashWeight']-.68*strong),
                         LipVolume=bounded(shape['LipVolume']-.93*strong),
                         ChinPoint=bounded(shape['ChinPoint']-.63*strong),
                         JawArc=bounded(shape['JawArc']+.31*strong))
            profile['Jaw']=bounded(profile['Jaw']+.35*strong)
            profile['Bridge']=bounded(profile['Bridge']+.31*strong)
        if strokes['span']<.18:
            cues['uncertain'].append('short brow strokes')
    profile.update({k:v for k,v in locked.items() if k in profile})
    profile.update({k:locked.get(k,v) for k,v in shape.items()})
    analysis['outline']={'jaw_ratio':round(float(ratio),4),'oblique':round(float(slant),3),
                         'facial_hair':beard,'lip_pigment':dark}
    if not beard and abs(camera['yaw'])<12 and abs(camera['pitch'])<16:
        radii=outline(rgb,pts)
        if len(radii)>=5:
            analysis['outline']['radii']=radii


def refine_region(profile,analysis,metrics,blocked,tried):
    """Apply one bounded correction in the image plane. Keep both eyes symmetric."""
    if 'outline' not in analysis or 'FaceLength' not in profile:
        return None
    from anime_fit import REGIONS
    camera=analysis['camera']
    delta=np.asarray(metrics['delta_px'])/camera['pixels_m']
    angle=np.radians(camera['roll'])
    along=delta@np.array([np.cos(angle),-np.sin(angle)])
    down=delta@np.array([np.sin(angle),np.cos(angle)])
    # Estimate vertical and transverse error in metres from paired landmarks.
    # Confidence in the invisible side of the jaw reduces as the head turns.
    cap=analysis['normalizer_px']/camera['pixels_m']*.29
    valid=np.linalg.norm(delta,axis=1)<cap
    regions=metrics['regions'].copy()
    shifts={
        'jaw':{'FaceLength':-down[2]/.013 if valid[2] else 0.,
               'JawArc':(along[1]-along[3])/.014-np.mean(down[[1,3]])/.019},
        'nose':{'NoseDrop':-down[23]/.008},
        'mouth':{'LipHeight':np.mean(down[24:])/.009,
                 'Mouth':(along[24]-along[26])/.009},
        'eyes':{'BrowHeight':np.median(down[5:11])/.009,
                'Spacing':(np.mean(along[11:17])-np.mean(along[17:23]))/.0104}}
    contour=metrics.get('contour_delta',{})
    mid=[d for k,d in contour.items() if .44<float(k)<.71]
    tip=[d for k,d in contour.items() if float(k)>.84]
    if len(mid)>=2 and len(tip)>=2:
        regions['jaw']=max(regions.get('jaw',0.),metrics['contour_error']*2.5)
        shifts['jaw']={'JawArc':-np.median(mid)/.078,
                       'FaceLength':-np.median(tip)/.27,
                       'ChinPoint':np.median(tip)/.138}
    for region in sorted(regions,key=regions.get,reverse=True):
        if region in tried or blocked.intersection(REGIONS[region]+FEATURES[region]) or regions[region]<.042:
            continue
        edits={}
        for key,ratio in shifts[region].items():
            value=profile.get(key,0.)
            next_value=bounded(value+np.clip(.62*ratio,-.36,.36))
            if abs(next_value-value)>.042:
                edits[key]=next_value
        if edits:
            profile.update(edits)
            return region
    return None


def ease_lids(profile):
    """Retain the jaw and mouth when the rendered eyelids lose their landmarks."""
    return {**profile,'Eyes':max(-.37,profile.get('Eyes',0.)),
            'Almond':min(.65,profile.get('Almond',0.)),
            'Sockets':profile.get('Sockets',0.)*.42,
            'EyeTilt':profile.get('EyeTilt',0.)*.74}

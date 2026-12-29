"""Local 28-point anime face research and palette sampling. No network at inference."""
from functools import lru_cache
from pathlib import Path
import sys
import cv2
import numpy as np
from PIL import Image, ImageOps
import anime_cues

TOOLS = Path(__file__).resolve().parents[1]/'.build'/'anime-tools'


def read_image(source):
    if (str(source).startswith(('//','\\\\')) or source.suffix.lower() not in ('.png','.jpg','.jpeg','.webp')
            or ':' in str(source)[len(source.drive):]):
        raise ValueError("Expected a local PNG, JPEG or WebP")
    if not source.is_file() or source.stat().st_size>20*1024*1024:
        raise ValueError('Image missing or over 20 MiB')
    with Image.open(source,formats=['PNG','JPEG','WEBP']) as im:
        if min(im.size)<16 or max(im.size)>8192 or im.width*im.height>20_000_000:
            raise ValueError("Invalid image dimensions")
        rgba=ImageOps.exif_transpose(im).convert('RGBA')
    # Composite transparent margins before face detection, keep a foreground mask.
    backdrop=Image.new('RGB',rgba.size,(44,48,61))
    backdrop.paste(rgba,mask=rgba.getchannel('A'))
    k=min(1,1600/max(rgba.size))
    size=tuple(max(1,round(i*k)) for i in rgba.size)
    return np.asarray(backdrop.resize(size)),np.asarray(rgba.getchannel('A').resize(size))>96


@lru_cache(maxsize=1)
def networks():
    if not (TOOLS/'points.safetensors').exists() or not (TOOLS/'face.onnx').exists():
        raise RuntimeError("Run forge/prepare-anime.py once before analysing images")
    import torch
    import onnxruntime as ort
    sys.path.append(str(TOOLS))
    from anime_face_detector.detector import LandmarkDetector
    torch.set_num_threads(min(4,torch.get_num_threads()))
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=3
    face=ort.InferenceSession(str(TOOLS/'face.onnx'),opts,providers=['CPUExecutionProvider'])
    points=LandmarkDetector(TOOLS/'points.safetensors',device='cpu')
    return face,points


def detect(rgb):
    face,points=networks()
    h,w=rgb.shape[:2]
    ratio=640/max(h,w)
    tile=cv2.resize(rgb,(max(1,round(w*ratio)),max(1,round(h*ratio))))
    pad=np.full((640,640,3),114,np.uint8)
    y,x=(640-tile.shape[0])//2,(640-tile.shape[1])//2
    pad[y:y+tile.shape[0],x:x+tile.shape[1]]=tile
    raw=face.run(None,{'images':pad.transpose(2,0,1)[None].astype('float32')/255})[0][0].T
    raw=raw[(raw[:,4]>.278)&(raw[:,2:4].min(axis=1)>8)]
    if not len(raw):
        return None
    boxes=raw[:,:4].copy()
    boxes[:,:2]-=boxes[:,2:]*.5
    idx=cv2.dnn.NMSBoxes(boxes.tolist(),raw[:,4].tolist(),.278,.45)
    if len(idx)!=1:
        raise ValueError('Expected one visible face, crop the source to a single character')
    cx,cy,bw,bh,score=raw[int(np.ravel(idx)[0])]
    center=(np.array([cx,cy])-[x,y])/ratio
    radius=np.array([bw,bh])*.55/ratio
    box=np.r_[center-radius,center+radius,score]
    landmarks=points(cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR),[box])[0]['keypoints']
    if not np.isfinite(landmarks).all():
        return None
    return box,landmarks.astype(float)


def foreground(rgb,alpha):
    if not alpha.all():
        return alpha
    # Remove only edge-connected background to preserve light fabric and eyes.
    sample=np.vstack((rgb[:4].reshape(-1,3),rgb[-4:].reshape(-1,3),
                      rgb[:,:4].reshape(-1,3),rgb[:,-4:].reshape(-1,3)))
    color=np.median(sample,axis=0)
    external=np.max(abs(rgb-color),axis=-1)<max(21.,np.percentile(abs(sample-color),55)+12.)
    _,labels=cv2.connectedComponents(external.astype('uint8'))
    border=np.unique(np.r_[labels[0],labels[-1],labels[:,0],labels[:,-1]])
    return ~np.isin(labels,border[border>0])


def pigment(rgb,region,default=None,bright=.5):
    pixels=rgb[region]
    if len(pixels)<4:
        return default
    pixels=pixels[np.argsort(pixels.max(axis=1))]
    low=int(len(pixels)*max(0.,bright-.16))
    high=int(len(pixels)*min(1.,bright+.16))
    return ''.join(f'{int(k):02x}' for k in np.median(pixels[low:high+1],axis=0))


def feature_masks(rgb,alpha,pts):
    from anime_fit import eye_line
    (cx,cy),axis=eye_line(pts)
    scale=max(np.linalg.norm(axis),float(np.linalg.norm(pts[0,:2]-pts[4,:2]))*.44)
    y,x=np.indices(rgb.shape[:2],dtype='float32')
    x,y=(x-cx)/scale,(y-cy)/scale
    fg=foreground(rgb,alpha)
    hsv=cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV)
    hue,sat,val=hsv.transpose(2,0,1)
    skin=(hue<20)|(hue>165)
    skin&=(sat<109)&(val>154)
    cap=(abs(x)<.64)&(y>-.98)&(y<-.31)
    side=(abs(x)>.79)&(abs(x)<1.16)&(y>-.51)&(y<.91)
    hair=fg&~skin&(cap|side)
    if hair.sum()<12:
        hair=fg&(cap|side)
    hair_color=pigment(rgb,hair,'67568a',.63)
    upper,pale=anime_cues.crown(rgb,x,y,fg,hsv,pigment)
    exposed=fg&(abs(x)<.52)&(y>-.83)&(y<-.39)
    if upper and (pale or (exposed.any() and skin[exposed].mean()>.74)):
        hair_color=upper
    base=np.frombuffer(bytes.fromhex(hair_color),np.uint8)
    lab=cv2.cvtColor(rgb,cv2.COLOR_RGB2LAB).astype('float32')
    color=cv2.cvtColor(base.reshape(1,1,3),cv2.COLOR_RGB2LAB)[0,0]
    hair_zone=~skin
    if pale:
        hair_zone|=(y<-1.11)|(abs(x)>1.03)
    similar=(np.linalg.norm((lab-color)*[.38,1,1],axis=2)<36.)&fg&hair_zone
    halo=similar&(abs(x)<2.35)&(y>-3.52)&(y<2.8)&((abs(x)>.71)|(y<-.19))
    # Separate hue accents from the main strands. Work in the plane of the temples.
    accent=(abs(x)>.54)&(abs(x)<1.72)&(y> -1.68)&(y<-.36)&(sat>115)&(val>147)&~similar&fg
    return x,y,fg,halo,accent,hair_color,scale


def inspect(rgb,alpha,locked=None):
    from anime_fit import fit
    detected=detect(rgb)
    if not detected:
        raise ValueError('No confident anime face. Supply a closer crop or a clearer front view.')
    box,pts=detected
    analysis=fit(pts,locked)
    x,y,fg,halo,accent,hair,scale=feature_masks(rgb,alpha,pts)
    h,w=rgb.shape[:2]
    iris_mask=np.zeros((h,w),np.uint8)
    for visible,start in zip(analysis['eyes_visible'],[11,17]):
        if visible:
            eye=pts[start:start+6,:2]
            center=eye.mean(0).astype(int)
            axes=np.maximum(1,np.ptp(eye,axis=0)*[.22,.39]).astype(int)
            cv2.ellipse(iris_mask,tuple(center),tuple(axes),0.,0.,360.,1,-1)
    hsv=cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV)
    iris=pigment(rgb,(iris_mask>0)&(hsv[:,:,1]>42)&(hsv[:,:,2]>51),bright=.56)
    outer=(abs(x)>1.03)&(abs(x)<1.61)&(y> -1.31)&(y<.55)&fg
    def median(side):
        vals=hsv[outer&side]
        return np.median(vals,axis=0) if len(vals)>10 else np.zeros(3)
    left,right=median(x<0),median(x>0)
    hood=bool(min(left[2],right[2])>18 and abs(left[2]-right[2])>59 and abs(left[1]-right[1])>47
              and outer.sum()>.62*scale**2)
    tail=halo&(y>1.35)
    long=tail.sum()>.57*scale**2
    if not fg.any():
        raise ValueError('No usable silhouette')
    span_y=float(y[fg].max())
    frame='portrait' if span_y<3.75 else 'full' if span_y>13. else 'bust'
    center=(abs(x)<.53)&(y>-.88)&(y<-.33)&fg
    forehead=1.-float(halo[center].mean()) if center.sum()>.13*scale**2 else 0.
    asymmetry=float(((halo&(x>0)&(y<0)).sum()-(halo&(x<0)&(y<0)).sum())/max(1,scale**2))
    rows=np.flatnonzero(fg.sum(1)>.16*scale)
    pixels=int(rows[-1]-rows[0]+1) if len(rows)>1 else None
    # Connected components avoid labelling tiny highlights as jewellery.
    _,_,areas,centers=cv2.connectedComponentsWithStats(accent.astype('uint8'))
    order=np.argsort(-areas[1:,-1])+1
    pin=None
    for i in order:
        area=areas[i,-1]/scale**2
        if .024<area<.51 and min(areas[i,2:4])>scale*.09:
            pin=centers[i].round(2).tolist()
            break
    dyes={'hair':hair}
    if iris:
        dyes['iris']=iris
    if frame!='portrait':
        textile=fg&(y>2.)&(y<7.)&(abs(x)<2.)&(hsv[:,:,1]>45)
        color=pigment(rgb,textile,bright=.57)
        if color:
            dyes['fabric']=color
    lower=fg&(y>7.)&(y<11.)
    extent=float(np.percentile(abs(x[lower]),95)) if lower.any() else None
    silhouette=None
    if frame=='full':
        # Lower torso width and the gap between the legs distinguish a robe from trousers.
        bottom=float(np.percentile(y[fg],99.6))
        band=(y>bottom*.73)&(y<bottom*.88)
        mid=band&(abs(x)<.48)
        coverage=float(fg[mid].mean()) if mid.any() else 0.
        area=abs(x[fg&band])
        width=float(np.percentile(area,92)) if len(area) else 0.
        silhouette='lotus' if width>2.48 and coverage>.59 else 'slacks' if (extent or width)<2.48 else 'anime-flare'
    cues={'hair':'anime-mist' if hood else 'anime-cascade' if long else 'anime-bob',
          'jewels':'tide-veil' if hood else 'anime-pin' if pin else '',
          'side':1 if pin and pin[0]>pts[23,0] else -1,'pin':pin,
          'forehead':round(forehead,3),'asymmetry':round(asymmetry,3),'skirt':silhouette,'span_px':pixels,
          'fabric_extent':extent,'colors':dyes,'frame':frame,
          'uncertain':['back','depth','resting expression','height']+
                      (['hands','boots','skirt','outfit'] if frame=='portrait' else ['weapons','layers'])}
    _,pale=anime_cues.crown(rgb,x,y,fg,hsv,pigment)
    swept=anime_cues.gathered(x,y,fg,scale,forehead,analysis['camera']['yaw'],hood,pale)
    if swept:
        cues.update(swept)
        if swept['knot']>.32 and pale and abs(asymmetry)>.55:
            cues['wrap']=round(float(np.clip(asymmetry,-1.,1.)),3)
        curtain=fg&(abs(x)>.72)&(abs(x)<1.68)&(y>1.31)&(y<2.63)
        if curtain.sum()>.5*scale**2 and not pale and halo[curtain].mean()>.48:
            cues['flow']=round(float(np.clip(halo[curtain].mean(),.5,1.)),3)
        if swept.get('jewels'):
            cues['pin']=None
            cues['uncertain'].append('pin shape, material and depth')
        if swept['knot']<.32:
            cues['uncertain'].append('bun and nape')
    chin=float((pts[2,1]-pts[11:23,1].mean())/scale)
    cues['facewear']=anime_cues.beard(x,y,fg,hsv,chin,scale)
    robe,color=anime_cues.garment(rgb,x,y,fg,hsv,pigment,silhouette)
    cues.update(robe)
    if color:
        dyes['fabric']=color
    anime_cues.neckline(rgb,x,y,fg,hsv,pigment,cues)
    if iris is None:
        cues['uncertain'].append('iris colour')
    if not cues['jewels']:
        cues['uncertain'].append('hair ornaments')
    if not all(analysis['eyes_visible']):
        cues['uncertain'].append('far eye')
    analysis.update(cues=cues,points=pts.round(3).tolist(),box=box.round(3).tolist(),
                    size=[w,h],detector_confidence=round(float(box[4]),3))
    return analysis

"""Measure bilateral ink strokes in a roll-corrected image patch."""
import cv2
import numpy as np
from anime_fit import eye_line


def stroke(gray,origin,axis,anchors,side):
    # The detector supplies a search window. Distracting bangs and lid lines
    # should not count as broad brows if they miss that window.
    unit=200.
    u,v=np.meshgrid(np.arange(200)/unit,np.arange(150)/unit-.7)
    down=np.array([-axis[1],axis[0]])
    patch=origin+side*axis*u[...,None]+down*v[...,None]
    sample=cv2.remap(gray,patch.astype('float32'),None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    x,y=anchors.T
    x=x*side
    left,right=sorted((float(x[0]),float(x[2])))
    short=right-left<.25
    order=x.argsort()
    center=np.interp(u,x[order],y[order])
    window=(u>max(.045,left-.084))&(u<min(.925,right+.084))&(abs(v-center)<(.067 if short else .091))
    dark=window&(sample<np.percentile(sample,87)*.64)
    _,labels,stats,_=cv2.connectedComponentsWithStats(dark.astype('uint8'))
    choices=[]
    for k,(a,b,w,h,size) in enumerate(stats[1:],1):
        if w<7 or h<3 or size<18 or w<.42*(right-left)*unit:
            continue
        region=labels==k
        dist=np.median(abs(v[region]-center[region]))
        if dist>.059:
            continue
        choices.append((float(dist-.045*w/unit),w/unit,(a+.5*w)/unit,size/w/unit))
    return min(choices)[1:] if choices else None


def brows(rgb,points,camera):
    origin,axis=eye_line(points)
    d=np.linalg.norm(axis)
    if d<65 or abs(camera['yaw'])>14 or abs(camera['pitch'])>16:
        return None
    basis=np.stack((axis,[-axis[1],axis[0]]),axis=-1)/(d*d)
    coords=(points[:,:2]-origin)@basis
    gray=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)
    halves=[stroke(gray,origin,axis,coords[k:k+3],s) for s,k in ((-1,5),(1,8))]
    if any(a is None for a in halves):
        return None
    if (np.abs(np.subtract(*halves))>[.19,.11,.035]).any():
        return None
    width,center,weight=np.mean(halves,axis=0)
    return {'span':round(float(width),4),'center':round(float(center),4),
            'weight':round(float(weight),4),'metres_per_eye':round(float(d/camera['pixels_m']),6)}

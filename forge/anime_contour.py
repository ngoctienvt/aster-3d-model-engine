"""Measure the paired silhouette in a near-frontal portrait, in eye-distance units."""
import cv2
import numpy as np
from anime_fit import eye_line


def outline(rgb,points):
    center,axis=eye_line(points)
    distance=np.linalg.norm(axis)
    if distance<42:
        return {}
    run=(points[2,:2]-center)
    along=axis/distance
    down=np.array([-along[1],along[0]])
    depth=float(run@down)
    if depth<.64*distance:
        return {}
    def q(i):
        return float((points[i,:2]-center)@along/distance)
    breadth=np.clip((q(4)-q(0))*.5,.74,1.34)
    jaw=np.clip((q(3)-q(1))*.5,.54,1.09)
    t=np.array([.34,.45,.55,.64,.72,.8,.87,.93,.968])
    prior=np.interp(t,[0.,.32,.54,.68,.82,.935,1.],[breadth,.9*breadth,jaw,.83*jaw,.53*jaw,.24*jaw,0])
    y=t[:,None,None,None]+np.linspace(-.009,.009,5)[None,None,:,None]
    x=prior[:,None,None,None]+np.linspace(-.163,.163,99)[None,None,None,:]
    grid=center+run*y[...,None]+axis*(x*np.array([1.,-1.])[None,:,None,None])[...,None]
    flat=grid.reshape(-1,99,2).astype('float32')
    vals=cv2.remap(cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY),flat,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(float)
    scale=max(2,min(7,round(620/distance)))
    diff=vals[:,:-scale]-vals[:,scale:]
    contrast=diff.max(axis=1)
    valid=diff>=np.maximum(20.,contrast[:,None]*.23)
    xi=np.argmax(valid,axis=1)+scale*.76
    strength=contrast
    offsets=(xi.reshape(len(t),2,-1)/98-.5)*.326
    widths=prior[:,None]+np.median(offsets,axis=2)
    support=np.median(strength.reshape(len(t),2,-1),axis=2)
    ok=(support.min(1)>21)&(abs(widths[:,0]-widths[:,1])<.09)&(np.std(offsets,axis=2).max(1)<.045)
    return {str(k):round(float(v),4) for k,v,good in zip(t,widths.mean(1),ok) if good}


def compare_outline(rgb,analysis,ratio,offset):
    source=analysis.get('outline',{}).get('radii')
    if not source:
        return {}
    points=(np.asarray(analysis['points'])[:,:2]+offset)*ratio
    observed=outline(rgb,points)
    delta={k:round(observed[k]-radius,4) for k,radius in source.items() if k in observed}
    if len(delta)<5:
        return {}
    return {'contour_delta':delta,'contour_error':round(float(np.mean(np.abs(list(delta.values())))),5)}

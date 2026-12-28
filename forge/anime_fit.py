"""Fit the real Aster morph basis to 28 HRNet points in a weak perspective camera."""
from functools import lru_cache
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from anime import head, EYE_STEPS
from glb import Part
from morph import deltas, targets

REGIONS = {'eyes':('Eyes','EyeTilt','Almond','Spacing','IrisSize','Sockets','Brows'),
           'nose':('Bridge',), 'mouth':('Mouth',), 'jaw':('Jaw','Chin','Cheeks','Taper')}
PARAMS = tuple(k for keys in REGIONS.values() for k in keys if k!='IrisSize')
EXPRESSIONS = ('Smile','Open','Blink')
TERMS = PARAMS+EXPRESSIONS
WEIGHTS = np.array([.45,.55,.9,.55,.45,.42,.5,.42,.42,.5,.42,
                    .85,1.,.85,.55,1.,.55,.85,1.,.85,.55,1.,.55,.58,.8,.7,.8,.7])
CENTER = np.array([0.,1.595,.087])


@lru_cache(maxsize=1)
def basis():
    obj=Part('anime')
    head(obj)
    names=targets('anime')
    def sample(mat):
        fields=list(zip(*obj.surfaces[mat]))
        p,j,w=[np.concatenate(fields[i]) for i in (0,4,5)]
        shapes=dict(zip(names,deltas('anime',p,j,w,mat),strict=True))
        return np.stack([p,*[shapes['Tilt' if k=='EyeTilt' else k] for k in TERMS]],axis=1)
    skin=sample('anime-skin')[:len(obj.surfaces['anime-skin'][0][0])]
    eye=sample('anime-eye').reshape(2,13,EYE_STEPS+1,-1,3)
    brow=sample('anime-brow').reshape(2,-1,len(TERMS)+1,3)
    mouth=sample('anime-mouth').reshape(9,37,-1,3)
    def closest(x,y,z):
        return skin[np.linalg.norm(skin[:,0]-[x,y,z],axis=1).argmin()]
    fixed=[closest(0,1.4977,.0742)]
    for side in (0,1):
        for x in ((-.058,-.036,-.015) if not side else (.015,.036,.058)):
            fixed.append(brow[side,np.argmin(abs(brow[side,:,0,0]-x))])
    for side in (0,1):
        a,b=(44,0) if not side else (0,44)
        fixed.extend([eye[side,6,a],eye[side,-1,22],eye[side,6,b],eye[side,0,(3*a+b)//4],
                      eye[side,0,22],eye[side,0,(a+3*b)//4]])
    fixed.extend([closest(0,1.565,.12),mouth[4,0],mouth[-1,18],mouth[4,-1],mouth[0,18]])
    # The outline is an extremum of the projected ring. A fixed vertex would
    # incorrectly drag the far jaw across the face as the camera moves.
    rings=skin[:-2].reshape(-1,96,len(TERMS)+1,3)
    contour=np.vstack([rings[np.argmin(abs(rings[:,0,0,1]-y))] for y in (1.595,1.549)])
    return np.concatenate([np.array(fixed),contour])


def landmarks(shape, yaw=0., pitch=0., roll=0., perspective=0.):
    values=np.r_[1.,[shape.get(k,0.) for k in TERMS]]
    pos=np.einsum('ijk,j->ik',basis(),values)-CENTER
    rot=Rotation.from_euler('yxz',[yaw,pitch,roll],degrees=True).as_matrix()
    pos=pos@rot.T
    uv=pos[:,:2]*[1.,-1.]/(1.-perspective*pos[:,2:3])
    ring=uv[24:].reshape(2,96,2)
    outer=[row[op(row[:,0])] for op in (np.argmin,np.argmax) for row in ring]
    return np.vstack((outer[:2],uv[0],outer[3],outer[2],uv[1:24]))


def eye_line(pts):
    left=pts[11:17,:2].mean(0)
    right=pts[17:23,:2].mean(0)
    return (left+right)*.5,right-left


def fit(points, locked=None):
    locked=locked or {}
    center,axis=eye_line(points)
    distance=float(np.linalg.norm(axis))
    confidence=points[:,2].clip(0,1)
    if distance<6. or confidence[2]<.12:
        raise ValueError('Insufficient face resolution or chin data')
    roll=float(-np.degrees(np.arctan2(axis[1],axis[0])))
    yaw=float(np.clip((points[23,0]-center[0])/distance*92,-54,54))
    # Asymmetry and visibility are checked before normalising errors by the eyes.
    widths=np.array([np.linalg.norm(points[a,:2]-points[b,:2]) for a,b in [(11,13),(17,19)]])
    visible=[bool(confidence[a:a+6].mean()>.38 and widths[i]>.14*distance) for i,a in enumerate((11,17))]
    both=all(visible) and min(widths)/max(widths)>.38
    openness=np.mean([np.linalg.norm(points[i,:2]-points[i+3,:2]) for i in (12,18)])/distance
    blink=openness<.087
    weights=WEIGHTS*confidence
    for i,v in enumerate(visible):
        if not v:
            weights[11+6*i:17+6*i]=0.
    if blink:
        weights[11:23]*=.18
    variables=[k for k in TERMS if k not in locked and not (blink and k in REGIONS['eyes'])]
    prior=np.array([.9 if k=='Blink' and blink else 0. for k in variables])
    low=[0. if k in ('Almond','Open','Blink') else -1. for k in variables]
    hi=[(.18 if not blink else 1.) if k=='Blink' else 1. for k in variables]
    # Weak camera prior prevents changes in pose/expression becoming identity terms.
    camera0=np.array([yaw,0.,roll,0.,0.,1.,.3])
    start=np.r_[camera0,prior]
    def unpack(x):
        return {**locked,**dict(zip(variables,x[7:],strict=True))}
    def project(x):
        y,p,r,dx,dy,scale,focal=x[:7]
        return landmarks(unpack(x),y,p,r,focal)*scale*distance/.0706+center+np.array([dx,dy])*distance
    def residual(x):
        error=(project(x)-points[:,:2])/distance
        reg=(x[:7]-camera0)*[.0016,.0028,.0037,.28,.29,.19,.058]
        return np.r_[(error*weights[:,None]).ravel(),reg,(x[7:]-prior)*(.021 if both else .065)]
    bounds=(np.r_[-73,-29,roll-18,-1,-1,.55,0.,low],np.r_[73,29,roll+18,1,1,2.6,1.8,hi])
    solution=least_squares(residual,start,bounds=bounds,loss='soft_l1',f_scale=.035,max_nfev=65)
    values=unpack(solution.x)
    fitted={k:round(float(values.get(k,0.)),4) for k in PARAMS}
    fitted['IrisSize']=round(float(locked.get('IrisSize',np.clip((openness-.299)*4.,-1.,1.) if not blink else 0.)),4)
    errors=np.linalg.norm(project(solution.x)-points[:,:2],axis=1)/distance
    yaw,pitch,roll,dx,dy,scale,perspective=solution.x[:7]
    both=bool(both and abs(yaw)<54)
    def score(indices):
        valid=[i for i in indices if weights[i]>.1]
        return round(float(np.average(errors[valid],weights=weights[valid])),4) if both and valid else None
    regions={'jaw':score(range(5)),'brows':score(range(5,11)),'eyes':score(range(11,23)),
             'nose':score([23]),'mouth':score(range(24,28))}
    boundary=[k for k,x in fitted.items() if abs(x)>.985 or (k=='Almond' and x<.01)]
    return {'shape':fitted,'expression':{k:round(float(values[k]),4) for k in EXPRESSIONS},
            'camera':{'yaw':round(yaw,2),'pitch':round(pitch,2),'roll':round(roll,2),
                      'center':(center+distance*np.array([dx,dy])).round(3).tolist(),
                      'pixels_m':round(float(scale*distance/.0706),3),'perspective':round(perspective,3)},
            'eyes_visible':visible,'normalizer_px':round(distance,2) if both else None,
            'nme':score(range(28)),'residuals':regions,'at_limit':boundary,
            'outcome':'missing view' if not both else 'outside basis' if max((s or 0) for s in regions.values())>.115 else 'fitted'}

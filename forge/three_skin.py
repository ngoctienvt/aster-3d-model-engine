"""Fit Aster's single bind skeleton and bake permanent changes into the neutral mesh."""
import numpy as np
from scipy.spatial.transform import Rotation
from anime_input import library
from rig import NAMES, BONES, RIG

STOOP={'Spine':.105,'Chest':.091,'Neck':-.048,'Head':-.089}
FINGERS=('Thumb','Index','Middle','Ring','Little')
EXPRESSION=('Blink','BlinkLeft','BlinkRight','Joy','Open','Smile','Brows','Wide','Tilt')


def stature(profile):
    child,elder=profile.get('Junior'),profile.get('Elder')
    cm=profile.get('Height',127. if child else 158. if elder else 173.3)
    head=1.+.39*profile.get('Cranium',0.)
    leg=1.+.18*profile.get('Legs',0.)
    if child:
        t=np.clip((cm-60.)/100.,0.,1.)
        head*=1.78-.60*t
        leg*=.694+.269*t
    elif elder:
        head*=1.027
    neck=.037*profile.get('NeckLength',0.)
    scale=cm*.01/(1.51+neck+.223*head-.81*(1.-leg))
    return cm,head,leg,neck,scale


def nodes(profile):
    _,head,leg,neck,scale=stature(profile)
    scales={'Root':scale,'Head':head,'Mane':head**(-.77)}
    for s in 'LR':
        arm=leg*.76+.24
        scales.update({'Thigh'+s:leg,'Foot'+s:1./leg,'Arm'+s:arm,'Wrist'+s:1./arm})
    result=[{'name':name} for name in NAMES]
    for i,name in enumerate(NAMES):
        parent=BONES[name][0]
        if parent:
            idx=NAMES.index(parent)
            result[idx].setdefault('children',[]).append(i)
            offset=RIG[i]-RIG[idx]
            offset[1]+=neck*{'Head':.68,'Neck':.32}.get(name,0.)
        else:
            offset=np.array([0.,-.81*(1.-leg)*scale,0.])
        result[i]['translation']=offset.round(8).tolist()
        if name in scales and scales[name]!=1.:
            result[i]['scale']=[float(scales[name])]*3
    return result


def motions(spec,add):
    """Retain the free hand's tracks. A baked fist must not be bent a second time."""
    gear=spec['outfit']
    profile=spec['proportions']
    _,_,leg,_,_=stature(profile)
    clips=[]
    for name,clip in library()['clips'].items():
        samples=len(clip['tracks']['offset'])
        inputs=add(np.linspace(0.,clip['length'],samples+1),'SCALAR',bounds=True)
        channels=[]
        samplers=[]
        for key,rows in clip['tracks'].items():
            if key.startswith(FINGERS) and gear['weapon' if key.endswith('R') else 'offhand']:
                continue
            values=np.array(rows+[rows[0]])
            offset=key=='offset'
            if offset:
                values[:,1]=.91+(values[:,1]-.91)*leg
            elif profile.get('Elder') and key in STOOP:
                values=(Rotation.from_rotvec([STOOP[key],0,0])*Rotation.from_quat(values)).as_quat()
            elif not np.allclose(np.linalg.norm(values,axis=1),1.,atol=1.e-5):
                raise ValueError('Non-unit animation quaternion '+key)
            if len(values)!=samples+1:
                raise ValueError('Inconsistent motion length')
            target={'node':NAMES.index('Hips' if offset else key),'path':'translation' if offset else 'rotation'}
            channels.append({'target':target,'sampler':len(samplers)})
            samplers.append({'input':inputs,'output':add(values,'VEC3' if offset else 'VEC4')})
        clips.append(dict(name=name,channels=channels,samplers=samplers))
    return clips


def fit_mesh(spec,name,attrs,morphs):
    profile=spec['proportions']
    gear=spec['outfit']
    weights={**profile,'Tilt':profile.get('EyeTilt',0.),'Wings':gear['back']=='wings','Quiver':gear['back']=='quiver',
             'ManeRoom':1. if gear['hair'] in ('cascade','anime-cascade','anime-hairdeck') else
                        .82 if gear['hair']=='ponytail' and name=='wings' else 0.,
             'GripL':bool(gear['offhand']),'GripR':bool(gear['weapon']),'GripFan':gear['offhand']=='fan',
             'GripPole':gear['weapon'] in ('staff','halberd','bow')}
    for attr in ('POSITION','NORMAL'):
        result=attrs[attr].copy()
        for key,channels in morphs.items():
            if attr in channels and weights.get(key):
                result+=channels[attr]*weights[key]
        if attr=='NORMAL':
            result/=np.linalg.norm(result,axis=-1,keepdims=True).clip(1.e-9)
        attrs[attr]=result
    if name=='ink-beard-ba-chom-dai':
        # Fit the base of the ink beard into the anime chin and the narrower upper lip.
        from shape import smooth
        x,y,z=attrs['POSITION'].T
        if 'LipHeight' in profile:
            # Two moustache strips, then five chin strands. Anchor the roots on
            # the lip line and narrow the goatee where it meets the jaw.
            if len(x)!=2*275+5*297:
                raise ValueError('Unexpected three-tuft beard layout')
            ridge=slice(0,550)
            tuft=slice(550,None)
            upper=smooth((y[ridge]-1.482)/.060)
            x[ridge]*=.86+.055*upper
            y[ridge]+=(.009*profile['LipHeight']+.002)*upper
            z[ridge]+=.00165*upper
            root=smooth((y[tuft]-1.489)/.026)
            x[tuft]*=1.29-1.14*root
            y[tuft]+=.008*root-.0028*root*abs(x[tuft])/.006
            z[tuft]-=.0054*root
        else:
            tuft=(abs(x)<.03)&(y<1.515)
            z-=np.where(tuft,.016*smooth((y-1.46)/.05),.008*smooth((y-1.48)/.05))
            y+=.004*smooth((1.525-y)/.012)*smooth((y-1.46)/.035)*tuft
    if name=='ink-orn-tram-xuong' and 'BrowHeight' in profile and gear['hair']=='anime-swept':
        x,y,z=attrs['POSITION'].T
        y-=.073+.23*x
        z+=.043
        x*=1.12
    if name!='anime':
        return {}
    # These two offsets compensate for the identity's resting aperture at full closure.
    k=profile.get('Eyes',0.)-(.23*weights['Tilt']+.18*profile.get('Almond',0.))/.34
    left=morphs['ScaleLeft']['POSITION']*k
    right=morphs['ScaleRight']['POSITION']*k
    deltas={key:morphs[key]['POSITION'] for key in EXPRESSION}
    for key,extra in [('Blink',left+right),('BlinkLeft',left),('BlinkRight',right),('Joy',left+right)]:
        deltas[key]=deltas[key]+extra
    return deltas


def rgb(value):
    x=np.frombuffer(bytes.fromhex(value.lstrip('#')),dtype='uint8').astype(float)/255.
    return np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)


def pigment(attrs,layer,dyes,piece):
    """Supply usable vertex colours to ordinary glTF readers, even without a custom shader."""
    c=attrs['COLOR_0'][:,:3].copy()
    v=c@np.array([.26,.61,.13])
    if layer=='ink-hair':
        c=rgb(dyes.get('hair','443940'))*(.64+v[:,None]*6.1)
        if piece=='ink-beard-ba-chom-dai' and 'skin' in dyes:
            c*=1.59
    elif layer=='ink-cloth' and 'fabric' in dyes:
        # Preserve the pale crossing collar, lining and gold cords on the overcoat.
        colored=(c[:,0]-c[:,2])>.21
        if piece.endswith('-suon-xam') and 'skin' in dyes:
            piping=colored|(c[:,1]>c[:,0]*1.36)
            main=rgb(dyes['fabric'])*(.69+v[:,None]*6.2)
            trim=rgb(dyes.get('gold','52363e'))*(.92+v[:,None]*1.18)
            c=np.where(piping[:,None],trim,main)
        elif piece in ('ink-sleeves','ink-coat','ink-sash'):
            weight=np.clip((.69-v)*2.4,0.,1.)[:,None]*(~colored[:,None])
            if piece=='ink-sleeves':
                weight=(~colored[:,None])*.92
            tinted=rgb(dyes['fabric'])*(.43+v[:,None]*3.78)
            if piece=='ink-sleeves':
                tinted=rgb(dyes['fabric'])*(.38+v[:,None]*1.47)
            c=c*(1.-weight)+tinted*weight
    elif layer in ('hair','anime-hair') and piece!='anime-hairdeck':
        c=rgb(dyes.get('hair','5e4975'))*(.38+v[:,None]*1.44)
    elif layer=='anime-eye':
        q=(attrs['TEXCOORD_0']-.5)*2.
        r=np.linalg.norm(q,axis=1)
        c[:]=[1.,.91,.87]
        c[r<1]=rgb(dyes.get('iris','5569ac'))*(.65+q[r<1,1:2]*.64)
        c[(r<.34)|((r>.86)&(r<1.))]=[.023,.011,.042]
        c[np.linalg.norm(q+[.39,.2],axis=1)<.16]=1.
    elif layer in ('cloth','satin','tide-brocade','silk') and 'fabric' in dyes:
        fabric=rgb(dyes['fabric'])
        strength=.39 if piece in ('riders','greaves','tide-shoes') else 1.
        lit=fabric*(.087+3.3*v[:,None])*strength+np.array([.005,.006,.019])
        blend=(.91-.78*np.clip((v-.21)/.56,0.,1.))[:,None]
        c=c*(1.-blend)+lit*blend
    elif layer in ('gold','filigree') and 'gold' in dyes:
        c=rgb(dyes['gold'])*(.48+.74*v[:,None])
    elif layer in ('anime-skin','skin') and 'skin' in dyes:
        c=c*rgb(dyes['skin'])/[1.,.753,.624]
    return np.clip(c,0.,1.)

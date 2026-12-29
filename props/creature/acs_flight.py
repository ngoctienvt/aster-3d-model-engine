import numpy as np
from scipy.spatial.transform import Rotation


def animate(joints, scale, bird, sun, mini):
    attacks = ['fire_beam','wing_storm','dive'] if bird else ['day_shift','night_shift','breath'] if sun else ['sweep','breath','dive']
    clips = {}
    markers = {}
    for clip in ['idle','fly',*attacks,'stunned','hit','death']:
        length = {'idle':3,'fly':(.88 if bird else 1.04) if mini else (1.4 if bird else 2.4 if sun else 2.0),'hit':.4,'death':1.9}.get(clip,1.6)
        if clip in attacks and clip!='sweep':markers[clip]={'impact':length/2}
        frames=[]
        for phase in np.unique(np.r_[np.linspace(0,1,33),.15,.18,.35,.46,.48,.52,.54,.6,.62,.8]):
            wave=np.sin(phase*np.pi*2)
            pulse=np.sin(phase*np.pi)
            fall=phase**2*(3-2*phase) if clip=='death' else 0
            storm=clip=='wing_storm'
            shift=clip in ['night_shift','day_shift']
            rise=np.interp(phase,[0,.18,.46,.54,.8,1],[0,-.18,1,1,.28,0]) if shift else 0
            def flap(delay):
                return np.interp(phase-delay,[0,.18,.35,.5,.62,.76,.88,1],[0,-9,51,-36,-8,27,-6,0])
            values={}
            for key,(parent,point) in joints.items():
                loc=np.array(point,dtype=float)
                if parent:loc-=joints[parent][1]
                pitch=yaw=roll=0
                if key=='root':
                    loc[1]+=scale*((.52+.16*wave)*(1-fall) if clip!='dive' else .52+.63*wave)
                    if clip=='hit':loc[2]-=.56*scale*pulse
                    if storm:loc[1]+=scale*np.interp(phase,[0,.18,.35,.5,.62,1],[0,-.18,.25,1.32,1.48,0]);pitch=-8*wave*pulse
                    if clip=='sweep':yaw=-6*wave*pulse
                    if clip=='dive':pitch=11*wave
                    if clip=='stunned':roll=5*np.sin(phase*8*np.pi)*pulse
                if key=='head':
                    pitch=4*wave+fall*22+{'stunned':24,'hit':-20,'breath':-18,'fire_beam':-16,'day_shift':-27,'night_shift':19,'dive':16}.get(clip,0)*pulse
                    if mini:pitch+=7*wave
                    if shift:pitch=-27*rise;loc[1]+=.85*scale*rise
                    if clip=='sweep':yaw=23*np.sin(phase*3*np.pi)*pulse
                if key=='halo':
                    roll=(1 if clip=='day_shift' else -1)*170*rise
                    loc[1]+=scale*rise*1.44
                    pitch=18*rise+3*wave
                if key.startswith('coil'):
                    ratio=int(key[4:])/sum(label.startswith('coil') for label in joints)
                    loc[0]+=scale*ratio*(.45 if clip=='fly' else .19)*np.sin(phase*2*np.pi-ratio*5)*(1-fall)
                    loc[1]+=scale*ratio*.16*np.sin(phase*2*np.pi-ratio*4)*(1-fall)
                    loc[1]+=.85*scale*rise*max(0,1-3*ratio)**2
                    if clip=='sweep':
                        swing=np.interp(phase-.13*ratio,[0,.18,.32,.39,.52,.72,.87],[0,-.82,-.73,1,.58,-.12,0])
                        loc[0]+=scale*ratio**2*1.68*swing
                        yaw=-14*ratio*swing
                if key.startswith(('wing','elbow','primary')):
                    sign=1 if key.endswith('2') else -1
                    if key.startswith('wing'):roll=flap(0) if storm else (25 if clip=='fly' else 6)*wave+17*fall+15*pulse*(clip=='dive')
                    elif key.startswith('elbow'):roll=.44*(flap(.034)-flap(0)) if storm else 5*np.sin(phase*2*np.pi-.5)
                    else:roll=.42*(flap(.074)-flap(.034)) if storm else 7*np.sin(phase*2*np.pi-1)
                    roll*=sign
                if key.startswith('train'):
                    step=int(key[-1])
                    pitch=(4 if storm else 2)*np.sin(phase*2*np.pi-step*.53+int(key[5])*.36)*(1-fall)+2*fall
                values[key]=[loc.tolist(),Rotation.from_euler('xyz',[pitch,yaw,roll],degrees=True).as_quat().tolist()]
            frames.append([phase*length,values])
        clips[clip]=frames
    return dict(clips=clips,markers=markers)

import numpy as np
from scipy.spatial.transform import Rotation


def animate(joints, scale, bird, sun):
    attacks = ['fire_beam','wing_storm','dive'] if bird else ['day_shift','night_shift','breath'] if sun else ['sweep','breath','dive']
    clips = {}
    markers = {}
    for clip in ['idle','fly',*attacks,'stunned','hit','death']:
        length = {'idle':3,'fly':1.4,'hit':.4,'death':1.9}.get(clip,1.6)
        if clip in attacks and clip!='sweep':markers[clip]={'impact':length/2}
        frames=[]
        for phase in np.linspace(0,1,33):
            wave=np.sin(phase*np.pi*2)
            pulse=np.sin(phase*np.pi)
            fall=phase**2*(3-2*phase) if clip=='death' else 0
            values={}
            for key,(parent,point) in joints.items():
                loc=np.array(point,dtype=float)
                if parent:loc-=joints[parent][1]
                pitch=yaw=roll=0
                if key=='root':
                    loc[1]+=scale*((.52+.16*wave)*(1-fall) if clip!='dive' else .52+.63*wave)
                    if clip=='hit':loc[2]-=.56*scale*pulse
                    if clip=='sweep':yaw=-29*wave*pulse
                    if clip=='dive':pitch=11*wave
                    if clip=='stunned':roll=5*np.sin(phase*8*np.pi)*pulse
                if key=='head':
                    pitch=4*wave+fall*22+{'stunned':24,'hit':-20,'breath':-18,'fire_beam':-16,'day_shift':-27,'night_shift':19,'dive':16}.get(clip,0)*pulse
                    if clip=='sweep':yaw=23*np.sin(phase*3*np.pi)*pulse
                if key.startswith('coil'):
                    ratio=int(key[4:])/sum(label.startswith('coil') for label in joints)
                    loc[0]+=scale*ratio*(.45 if clip=='fly' else .19)*np.sin(phase*2*np.pi-ratio*5)*(1-fall)
                    loc[1]+=scale*ratio*.16*np.sin(phase*2*np.pi-ratio*4)*(1-fall)
                if key.startswith('wing'):
                    roll=(1 if key=='wing2' else -1)*((32*np.sin(phase*6*np.pi) if clip=='wing_storm' else (24 if clip=='fly' else 6)*wave)+17*fall+15*pulse*(clip=='dive'))
                if key.startswith('train'):pitch=6*np.sin(phase*2*np.pi+int(key[-1]))*(1-fall)+12*fall
                values[key]=[loc.tolist(),Rotation.from_euler('xyz',[pitch,yaw,roll],degrees=True).as_quat().tolist()]
            frames.append([phase*length,values])
        clips[clip]=frames
    return dict(clips=clips,markers=markers)

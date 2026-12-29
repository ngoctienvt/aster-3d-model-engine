import numpy as np
from scipy.spatial.transform import Rotation


def animate(joints,size,spirit):
    clips={}
    attack='skill' if spirit else 'attack'
    durations={'idle':2.4,'walk':.84}
    durations.update({'run':.49,'skill':1.2,'sleep':3,'eat':1.7} if spirit else {'attack':.78,'hit':.38,'death':1.35})
    for clip,length in durations.items():
        frames=[]
        for phase in np.linspace(0,1,17):
            wave=np.sin(2*np.pi*phase)
            pulse=np.sin(np.pi*phase)**2
            gait={'walk':21,'run':34}.get(clip,0)
            fall=phase**2*(3-2*phase) if clip=='death' else 0
            rest=clip=='sleep'
            strike=pulse if clip==attack else 0
            hurt=pulse if clip=='hit' else 0
            values={}
            for key,(parent,pivot) in joints.items():
                loc=np.array(pivot,dtype=float)
                if parent:loc-=joints[parent][1]
                pitch=yaw=roll=0
                if key=='body':
                    loc[1]+=size*(.006*(1+wave)+.0014*gait*wave**2-.12*rest-.16*fall+.12*strike*spirit)
                    loc[2]+=size*(.21*strike-.12*hurt)
                    roll=fall*79+hurt*13
                    pitch=-11*strike+6*hurt
                elif key=='head':
                    pitch=4*wave+24*rest+32*strike-14*hurt+16*fall
                    if clip=='eat':pitch=31+11*np.cos(4*np.pi*phase)
                    yaw=7*wave+17*rest
                elif key.startswith('leg'):
                    sign=1 if key[-2]==key[-1] or key[-2:]=='21' else -1
                    pitch=gait*wave*sign+(-1 if key[-1]=='2' else 1)*(42*rest+26*strike)
                elif key.startswith('wing'):
                    roll=(1 if key=='wing2' else -1)*((6+gait)*wave+41*strike-27*rest)
                elif key.startswith('coil'):
                    loc[0]+=size*(.023+gait*.0016)*np.sin(phase*2*np.pi-int(key[4:])*.42)
                elif key.startswith('train') or key=='tail':
                    yaw=wave*(8+gait*.4)+32*strike
                    pitch=8*wave-22*rest
                values[key]=[loc.tolist(),Rotation.from_euler('xyz',[pitch,yaw,roll],degrees=True).as_quat().tolist()]
            frames.append([phase*length,values])
        clips[clip]=frames
    return dict(clips=clips,markers={attack:{'impact':durations[attack]/2}})

from rain_ember import *
from combat_ik import RigPose,euler_mat


def bird_pose(bones,clip,time,phase):
    wave=np.sin(phase*2*np.pi)
    pulse=np.sin(phase*np.pi)
    roll=8*wave
    tilt=4*wave
    pitch=0
    lift=.025*wave
    if clip=='rain_mark':
        roll=47*min(time/1.35,1)-69*np.clip((time-1.35)/.15,0,1)+22*np.clip((time-1.5)/.36,0,1)
        tilt=-roll*.63
    elif clip=='shoot':
        tilt=-24*min(time/.32,1)+65*np.clip((time-.32)/.13,0,1)-41*np.clip((time-.45)/.33,0,1)
        roll=-tilt*.55
    elif clip=='shield':
        roll=34+6*np.sin(phase*10*np.pi)
        pitch=48
    elif clip=='stunned':
        tilt=56+7*np.sin(phase*6*np.pi)
        roll=-25
    elif clip=='hit':tilt=-35*pulse;roll=22*pulse
    elif clip=='death':
        drop=min(phase*1.5,1)
        lift=-1.17*drop
        tilt=82*drop
        roll=9*drop
        pitch=23*drop
    rig=RigPose(bones)
    rig.put('root')
    rig.put('body',np.eye(3),[0,1.55+lift,0])
    rig.put_rel('neck',euler_mat(tilt,0,0))
    rig.put_rel('head',euler_mat(-tilt*.3,6*wave,0))
    for sign,suffix in [(1,'.L'),(-1,'.R')]:
        rig.put_rel('wing'+suffix,euler_mat(0,-sign*pitch,sign*roll))
        step=sign*wave if clip=='walk' else 0
        rig.put('leg'+suffix,euler_mat(74*min(phase*1.5,1) if clip=='death' else 0,0,0),[.17*sign,1.6+lift if clip=='death' else 1.6+.14*max(0,step),.29*sign*np.cos(phase*2*np.pi) if clip=='walk' else 0])
    return rig.local


def build(bird,far,out):
    name='boss_rain_crane' if bird else 'boss_ember_tiger'
    size=1 if bird else 1.8
    parts=[]
    bones=(crane if bird else tiger)(shell_builder(parts,size,far),far)
    durations=dict(idle=2,walk=1.22,hit=.35,death=1.6)
    durations.update(dict(shoot=.78,rain_mark=1.86,shield=5,stunned=2) if bird else dict(pounce=1.42,roar=1.62,recover=1))
    markers=dict(shoot={'impact':.45},rain_mark={'impact':1.5}) if bird else dict(pounce={'impact':1},roar={'impact':1.3})
    clips={}
    for clip,length in durations.items():
        frames=[]
        for time in sorted(set(np.round(np.linspace(0,length,round(length*24)+1),6))|set(markers.get(clip,{}).values())):
            phase=time/length
            if bird:local=bird_pose(bones,clip,time,phase)
            else:
                mode={'hit':'hurt','roar':'idle','recover':'idle'}.get(clip,clip)
                tick=np.interp(time,[0,1,length],[0,.5,1.2]) if clip=='pounce' else phase*DURATION[mode]
                local=pose(mode,tick)
                if clip in ('roar','recover'):
                    weight=np.interp(time,[0,.94,1.3,1.62],[0,.25,1,0]) if clip=='roar' else -np.sin(phase*np.pi)*.46
                    for key,angle in [('neck',-18),('head',-12),('jaw',39)]:
                        half=np.radians(angle*weight)/2
                        local[key]=(local[key][0],[np.sin(half),0,0,np.cos(half)])
            frames.append([time,{key:[(np.array(pos)*size).tolist(),np.array(rot).tolist()] for key,(pos,rot) in local.items()}])
        clips[clip]=frames
    folder=out/(name+'_lod_'+('far' if far else 'near'))
    folder.mkdir(exist_ok=True,parents=True)
    joints={key:[parent,(np.array(pos)*size).tolist()] for key,(parent,pos) in bones.items()}
    (folder/'recipe.json').write_text(json.dumps(dict(parts=parts,joints=joints,clips=clips,size=size,markers=markers)))


if __name__=='__main__':
    for bird in [True,False]:
        for far in [False,True]:build(bird,far,Path(sys.argv[1]))

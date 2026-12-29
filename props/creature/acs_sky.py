import json
import sys
from pathlib import Path
import numpy as np
from rain_ember import shell_builder, ink, slate, blue, paper, sand, wood, water, red, gold, jade


def make(name, far, out):
    mini = name.startswith('Mini')
    bird = name.lower().endswith('feng')
    sun = name.endswith('zhulong')
    parts = []
    part = shell_builder(parts, 1, far or mini)
    bones = {'root': (None, np.zeros(3)), 'body': ('root', np.array([0., 2., 0.]))}
    def joint(key, parent, point):
        bones[key] = (parent, np.array(point))
    if bird:
        joint('head','body',(0,2.55,1.2))
        part('body',(0,1.9,-1.8),(0,2.4,1.3),.75,red)
        part('body',(0,2,.42),(0,2.89,1.58),.49,wood,.74)
        part('head',(0,2.74,1),(0,2.93,2.09),.45,red)
        part('head',(0,2.92,1.89),(0,2.64,2.62),.24,gold,.06)
        for side in [-1,1]:
            def pos(xpos,height,length):return np.array([side*xpos,height,length])
            wing = 'wing'+str(side+1)
            joint(wing,'body',pos(.39,2.3,.3))
            elbow, primary = 'elbow'+wing[-1], 'primary'+wing[-1]
            joint(elbow,wing,pos(1.83,2.68,.58))
            joint(primary,elbow,pos(3.36,3.04,.64))
            part(wing,pos(.12,2.24,.35),pos(2.21,2.8,.64),.78,red,.68,1.35)
            part(elbow,pos(1.51,2.61,.58),pos(3.79,3.17,.7),.62,red,.68,1.48)
            part('head',pos(.32,3,1.94),pos(.47,3.13,1.42),.14,ink,.24)
            eye='eye'+wing[-1]
            joint(eye,'head',pos(.37,3.02,1.89))
            part(eye,pos(.37,3.04,1.92),pos(.46,3.1,1.72),.092,paper)
            for index in range(2 if mini else 3):
                part('head',pos(.1,3.14,1.65),pos(.22+index*.23,4.23-index*.43,.21),.18,[red,sand,ink][index],.04)
            for index,ratio in enumerate(np.linspace(0,1,6 if mini else 9)):
                owner=wing if ratio<.27 else elbow if ratio<.54 else primary
                start=pos(.48+3.01*ratio,2.4+.62*ratio,.56+.26*ratio)
                end=pos(.8+5.2*ratio,2.03+2.14*ratio**2,-2.28-1.02*np.sin(np.pi*ratio)+3.54*ratio**3)
                width=(.79 if mini else .59)*(1-.25*ratio)
                part(owner,start,end,width,ink if ratio>.45 else wood,.12,.34)
                part(owner,start+[0,.12,0],start*.21+end*.79+[0,.17,0],width,red,.22,.46)
                if not mini or not far:
                    part(owner,start+[0,.29,0],start*.53+end*.47+[0,.3,0],width*.88,sand if index in [1,4] else red,.31,.45)
            part(elbow,pos(1.6,3.07,1.04),pos(3.6,3.43,1.19),.105,gold,.08)
        for index in range(-1 if mini else -2,2 if mini else 3):
            start=np.array([0.,2.,-.73])
            for step in range(1,6):
                ratio=step/5
                key='train'+str(index+2)+'_'+str(step)
                joint(key,'body' if step==1 else previous,start)
                previous=key
                end=np.array([index*1.42*ratio+.83*np.sin(5*ratio)*ratio,2+.66*np.sin(5*ratio+index*.76),-.73-ratio*(6.6-abs(index)*1.12)])
                width=(.52 if index==0 else .39)*(.78+.28*np.sin(step*1.64))
                part(key,start-.1*(end-start),end+.13*(end-start),width,red if index%2==0 else wood,.05 if step==5 else .93,.39)
                if not far and step>=3:part(key,start+[0,.11,0],end+[0,.1,0],.065,gold if step==5 else ink,.25)
                start=end
    else:
        coat,trim,crest=(red,ink,gold) if sun else (jade,blue,red)
        def spine(ratio):
            bend=(2.3 if sun else 1.83)*np.sin((2 if sun else 2.7)*np.pi*ratio)*np.sin(np.pi*ratio)
            lift=2.12+(.31 if sun else .69)*np.cos(3*np.pi*ratio)
            if sun:lift+=2.15*np.exp(-18*ratio**2)
            return np.array([bend,lift,5.43-11.57*ratio])
        count=10 if mini else 16 if sun else 19
        for index in range(count):
            ratio=index/count
            start,end=spine(ratio),spine((index+1)/count)
            key='coil'+str(index)
            joint(key,'body',start)
            radius=(.82 if sun or mini else .63)*(1-ratio**1.6)+.098+.13*np.exp(-110*(ratio-.19)**2)
            part(key,start-.31*(end-start),end+.32*(end-start),radius,coat,max(.55,1-.82/count/(1.12-ratio)))
            part(key,start+[0,-radius*.55,0]-.22*(end-start),end+[0,-radius*.5,0]+.21*(end-start),radius*.61,wood if sun else water,.79,.78)
            if index%3==0 or index<3:part(key,start+[0,radius*.69,0],end+[0,radius*2.08,.05],radius*.55,crest,.04,.48)
            if index%3==1 and not mini:
                for side in [-1,1]:
                    part(key,start+[side*radius*.18,1.04*radius,0],end+[side*radius*.98,.32*radius,0],radius*.43,trim if index%3 else (wood if sun else water),.14,.54)
            if index in [round(count*.18),round(count*.55)] and not (far and mini):
                for side in [-1,1]:
                    elbow=start+[side*.98,-.48,-.33]
                    paw=start+[side*1.19,-1.06,.24]
                    part(key,start,elbow,.31,coat,.67)
                    part(key,elbow,paw,.23,trim,.72)
                    for toe in [-1,0,1]:part(key,paw,paw+[toe*.21,-.19,.42],.103,sand,.08)
        joint('head','body',spine(0))
        part('head',(0,2.77,4.61),(0,2.96,6.51),.89,coat)
        part('head',(0,2.85,5.77),(0,2.67,7.56),.61,coat,.72,.75)
        part('head',(0,2.47,5.87),(0,2.27,7.45),.51,sand,.72,.45)
        part('head',(0,2.91,7.06),(0,2.89,7.62),.37,ink,depth=.55)
        for side in [-1,1]:
            def pos(xpos,height,length):return np.array([side*xpos,height,length])
            eye='eye'+str(side+1)
            joint(eye,'head',pos(.62,3.18,6.15))
            part('head',pos(.42,3.07,6.53),pos(.94,3.4,5.72),.218,ink,.51)
            part(eye,pos(.56,3.17,6.46),pos(.89,3.35,5.94),.129,paper,.43)
            part('head',pos(.41,3.31,5.47),pos(1.28 if sun else 1.01,4.32,4.38),.208,sand,.49)
            part('head',pos(1.23 if sun else .95,4.21,4.51),pos(1.94 if sun else 1.18,5.12 if sun else 4.76,3.69),.134,gold,.045)
            part('head',pos(.76,3.97,4.85),pos(1.46,4.66,4.84),.108,sand,.04)
            for num in range(2 if mini else 4):
                part('head',pos(.43,3.49-.23*num,5.9),pos(1.34+.32*np.sin(num),4.01-.49*num,4.18),.31,crest if num%2==0 else trim,.06,.65)
            part('head',pos(.42,2.77,7.06),pos(1.71,2.51,6.91),.069,sand,.79)
            part('head',pos(1.68,2.51,6.91),pos(2.52,3.11,5.39),.065,sand,.06)
        if sun:
            joint('halo','body',(0,4.87,3.22))
            for angle in np.arange(16)*np.pi/8:
                def arc(value):return (2.04*np.cos(value),4.87+2.04*np.sin(value),3.22-.57*np.sin(value))
                part('halo',arc(angle),arc(angle+.408),.107,paper if angle<np.pi else slate,.98)
    if not bird or mini:
        pivot=bones['head'][1]
        for item in parts:
            if item[0]=='head' or item[0].startswith('eye'):
                base=np.array([0,2.81,5.43]) if not bird else pivot
                item[2]=(pivot+(np.array(item[2])-base)*(1.55 if mini else 1.21)).tolist()
    points=np.vstack([item[2] for item in parts])
    scale=(1.2 if mini else 12 if bird else 14)/np.ptp(points,axis=0)[0 if bird else 2]
    offset=(points.max(0)+points.min(0))/2
    offset[1]=points[:,1].min()
    for item in parts:item[2]=((item[2]-offset)*scale).tolist()
    joints={key:[parent,((pivot-offset)*scale).tolist() if parent else [0,0,0]] for key,(parent,pivot) in bones.items()}
    from acs_flight import animate
    folder=out/(name+'_lod_'+('far' if far else 'near'))
    folder.mkdir(exist_ok=True,parents=True)
    (folder/'recipe.json').write_text(json.dumps(dict(mini=mini,parts=parts,joints=joints,size=scale*4,**animate(joints,scale,bird,sun,mini))))
    print(folder.name,sum(len(item[3]) for item in parts))


if __name__=='__main__':
    for name in ['acs_boss_long','acs_boss_feng','acs_boss_zhulong','MiniLong','MiniFeng']:
        for far in [False,True]:make(name,far,Path(sys.argv[1]))

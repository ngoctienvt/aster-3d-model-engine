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
            part(wing,pos(.15,2.27,.43),pos(3.62,3.09,.83),.68,red,.5,1.47)
            part('head',pos(.32,3,1.94),pos(.47,3.13,1.42),.12,ink,.24)
            part('head',pos(.369,3.02,1.89),pos(.44,3.08,1.72),.078,paper)
            for index in range(2 if far else 3):
                part('head',pos(.1,3.14,1.65),pos(.22+index*.23,3.93-index*.33,.21),.158,[gold,red,ink][index],.04)
            steps = 7 if mini and far else 12
            for ratio in np.linspace(0,1,steps):
                start = pos(.48+2.91*ratio,2.4+.62*ratio,.56+.26*ratio)
                end = pos(1.09+4.91*ratio,1.98+2.01*ratio**2,-2.58+3.97*ratio**2)
                part(wing,start,end,.47,ink,.055,.52)
                part(wing,start+[0,.14,.09],start*.22+end*.78+[0,.18,0],.43,red,.07,.55)
                if not far or not mini or ratio<.8:
                    part(wing,start+[0,.26,.1],start*.45+end*.55+[0,.36,0],.34,sand if ratio<.68 else gold,.08,.45)
            part(wing,pos(.37,2.67,.97),pos(3.91,3.46,1.26),.22,gold,.08)
        for index in range(-2,3):
            key='train'+str(index+2)
            joint(key,'body',(0,2,-.79))
            start=np.array([0,2,-.73])
            for step in range(1,5):
                ratio=step/4
                end=np.array([index*1.32*ratio+.51*np.sin(6*ratio),1.97+.59*np.sin(6*ratio+index*.8),-.8-ratio*(6.6-abs(index)*.95)])
                part(key,start-.06*(end-start),end+.06*(end-start),.34-.037*step,red if index%2==0 else wood,.08 if step==4 else .83,.54)
                if not far:
                    part(key,start+[0,.13,0],end+[0,.12,0],.083,gold if step==4 else ink,.3)
                start=end
    else:
        coat,trim,crest=(red,ink,gold) if sun else (jade,blue,red)
        def spine(ratio):return np.array([1.39*np.sin(2.55*np.pi*ratio)*np.sin(np.pi*ratio),2.12+.69*np.cos(3*np.pi*ratio),5.43-11.57*ratio])
        count=12 if mini or far else 17 if sun else 21
        for index in range(count):
            ratio=index/count
            start,end=spine(ratio),spine((index+1)/count)
            key='coil'+str(index)
            joint(key,'body',start)
            radius=.61*(1-ratio**2)+.076
            part(key,start-.31*(end-start),end+.32*(end-start),radius,coat,max(.26,1-1.6/count/(1.17-ratio)))
            part(key,start+[0,radius*.69,0],end+[0,radius*2.08,.05],radius*.55,crest,.04,.48)
            if not (mini and far):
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
            part('head',pos(.41,3.31,5.47),pos(1.01,4.32,4.38),.208,sand,.49)
            part('head',pos(.95,4.21,4.51),pos(1.18,4.76,3.69),.134,gold,.045)
            part('head',pos(.76,3.97,4.85),pos(1.46,4.66,4.84),.108,sand,.04)
            for num in range(2 if mini and far else 5):
                part('head',pos(.43,3.49-.23*num,5.9),pos(1.34+.32*np.sin(num),4.01-.49*num,4.18),.31,crest if num%2==0 else trim,.06,.65)
            part('head',pos(.42,2.77,7.06),pos(1.71,2.51,6.91),.069,sand,.79)
            part('head',pos(1.68,2.51,6.91),pos(2.52,3.11,5.39),.065,sand,.06)
        if sun:
            for angle in np.arange(16)*np.pi/8:
                def arc(value):return (1.68*np.cos(value),3.22+1.68*np.sin(value),4.54)
                part('head',arc(angle),arc(angle+.405),.089,gold if angle<np.pi else ink,.94)
    if mini:
        pivot=bones['head'][1]
        for item in parts:
            if item[0]=='head' or item[0].startswith('eye'):
                item[2]=(pivot+(np.array(item[2])-pivot)*1.38).tolist()
    points=np.vstack([item[2] for item in parts])
    scale=(1.2 if mini else 12 if bird else 14)/np.ptp(points,axis=0)[0 if bird else 2]
    offset=(points.max(0)+points.min(0))/2
    offset[1]=points[:,1].min()
    for item in parts:item[2]=((item[2]-offset)*scale).tolist()
    joints={key:[parent,((pivot-offset)*scale).tolist() if parent else [0,0,0]] for key,(parent,pivot) in bones.items()}
    from acs_flight import animate
    folder=out/(name+'_lod_'+('far' if far else 'near'))
    folder.mkdir(exist_ok=True,parents=True)
    (folder/'recipe.json').write_text(json.dumps(dict(parts=parts,joints=joints,size=scale*4,**animate(joints,scale,bird,sun))))
    print(folder.name,sum(len(item[3]) for item in parts))


if __name__=='__main__':
    for name in ['acs_boss_long','acs_boss_feng','acs_boss_zhulong','MiniLong','MiniFeng']:
        for far in [False,True]:make(name,far,Path(sys.argv[1]))

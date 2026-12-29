import json,sys
from pathlib import Path
import numpy as np
from motion_frost_wolf import REST,pose,DURATION
from combat_ik import RigPose, euler_mat


def shell_builder(parts,size,far):
    def part(bone,start,end,radius,color,tip=None,depth=1,mask=False):
        start,end=np.array(start),np.array(end)
        axis=end-start
        axis=axis/np.linalg.norm(axis)
        side=np.cross(axis,[1,0,0] if abs(axis[0])<.9 else [0,1,0])
        side/=np.linalg.norm(side)
        up=np.cross(axis,side)
        count=5 if far else 8
        rings=[(.08,.56),(.32,1),(.67,.94),(.91,.46)] if not far else [(.17,.78),(.55,1),(.88,.62)]
        if tip is not None:rings=[(.02,1),(.72,tip+.18),(.97,tip)] if not far else [(.04,1),(.94,tip)]
        verts=[start];faces=[]
        for index,(along,width) in enumerate(rings):
            for step in range(count):
                angle=2*np.pi*step/count
                verts.append(start+(end-start)*along+radius*width*(side*np.cos(angle)*depth+up*np.sin(angle)))
                first=1+step+index*count;second=1+(step+1)%count+index*count
                if index:faces.extend([[first-count,second-count,second],[first-count,second,first]])
                else:faces.append([0,second,first])
                if index==len(rings)-1:faces.append([first,second,len(rings)*count+1])
        verts.append(end)
        parts.append([bone,color,(np.array(verts)*size).tolist(),faces,mask])
    return part


def build(deer,far,out):
    name='boss_stone_deer' if deer else 'beast_wolf'
    size=2.6 if deer else .9
    folder=out/(name+'_lod_'+('far' if far else 'near'))
    folder.mkdir(exist_ok=True,parents=True)
    joints={key:np.array(rest)*size for key,(parent,rest) in REST.items()}
    parts=[]
    ink,slate,jade,ivory,sand,clay,reed,foam='263334 40605D 288477 F5EDD6 D4BD8B A26A43 78965C 72ADA4'.split()
    coat=slate if deer else sand
    part=shell_builder(parts,size,far)
    part('spine',(0,.71,-.64),(0,.78,.56),.267 if deer else .226,coat,depth=1.09)
    part('hips',(0,.55,-.4),(0,.965,-.34),.24,coat)
    part('chest',(0,.49,.31),(0,1,.35),.29 if deer else .24,coat)
    part('neck',(0,.74,.36),(0,1.17,.72),.235,coat,.58)
    part('neck',(0,.59,.57),(0,1.07,.76),.12,ivory if not deer else foam,.62)
    part('head',(0,1.12,.55),(0,1.115,.88),.184,coat)
    part('head',(0,1.12,.79),(0,1.035,1.117),.125,sand if deer else ivory,.62)
    part('head',(0,1.052,1.067),(0,1.049,1.147),.074,ink,depth=.8)
    part('jaw',(0,1.015,.73),(0,.974,1.09),.076,slate if deer else clay,.7,depth=.68)
    for sign,suffix in [(1,'.L'),(-1,'.R')]:
        def point(xpos,height,forward):return (sign*xpos,height,forward)
        part('head',point(.127,1.139,.835),point(.162,1.149,.806),.034,ink)
        part('head',point(.149,1.148,.837),point(.162,1.15,.833),.017,ivory)
        part('head',point(.065,1.177,.888),point(.188,1.206,.729),.035,foam if deer else clay,.3)
        part('ear'+suffix,point(.085,1.196,.686),point(.351 if deer else .189,1.324 if deer else 1.456,.59),.092,coat,.075,depth=.61)
        part('ear'+suffix,point(.12,1.243,.718),point(.31 if deer else .183,1.32 if deer else 1.416,.63),.051,ink,.09)
        for front in (True,False):
            upper,lower,paw=[base+suffix for base in (('arm','fore','hand') if front else ('thigh','shin','foot'))]
            shoulder,knee,ankle=[np.array(REST[key][1]) for key in (upper,lower,paw)]
            part(upper,shoulder+[0,.113,0],knee-[0,.059,0],.133 if front else .158,coat,.53)
            part(lower,knee+[0,.055,0],ankle-[0,.038,0],.076 if deer else .063,slate if deer else clay,.65)
            part(paw,ankle-[0,.07,0],ankle+[0,.073,.012],.093 if deer else .087,ink if deer else ivory,depth=1.35)
            if not far:part(lower,knee+[0,.047,0],knee-[0,.037,0],.083,jade if deer else sand,.94)
        if deer:
            chain=[(.095,1.22,.704),(.27,1.45,.61),(.54,1.55,.49),(.66,1.78,.39),(.7,1.935,.43)]
            for index,(base,top) in enumerate(zip(chain,chain[1:])):
                part('head',point(*base),point(*top),[.106,.093,.078,.052][index],ivory,.78 if index<3 else .09)
            for base,top in [(chain[1],(.23,1.784,.755)),(chain[2],(.448,1.871,.574)),(chain[2],(.84,1.694,.58)),(chain[3],(.893,1.932,.335))]:
                part('head',point(*base),point(*top),.066,ivory,.065)
            for base,top in zip(chain[1:3],chain[2:4]):
                start=np.array(point(*base))
                end=np.array(point(*top))
                part('head',start+[0,.068,.037],end+[0,.058,.032],.014,'DCB568',.35)
            for index in range(3):
                part('chest',point(.187,.96-index*.072,.375),point(.365,.78-index*.062,.204),.112,[jade,foam,slate][index],.18)
            for index in range(3):part('hips',point(.193,.811,-.22-index*.11),point(.247,.814,-.22-index*.11),.046,foam)
        else:
            for index in range(4):
                part('neck',point(.122,.961+index*.052,.53+index*.043),point(.316,.739+index*.068,.158+index*.043),.096,[ivory,clay,reed,sand][index],.065)
            part('head',point(.104,1.079,.774),point(.244,.973,.585),.081,ivory,.06)
    if deer:
        part('head',(0,1.138,.891),(0,1.353,.703),.066,jade,.28)
        part('tail1',(0,.849,-.494),(0,.62,-.762),.112,ivory,.1)
        for index in range(4):part('spine',(0,.901,.321-index*.204),(0,1.109-index*.035,.17-index*.204),.133,[jade,slate,jade,slate][index],.16)
    else:
        part('neck',(0,.927,.521),(0,1.01,.587),.261,'ffffff',.94,mask=True)
        part('tail1',(0,.781,-.48),(0,.614,-.866),.112,sand,.94)
        part('tail2',(0,.649,-.772),(0,.421,-1.102),.142,reed,.67)
        part('tail3',(0,.489,-1.012),(0,.342,-1.35),.119,ivory,.05)
    clips={}
    lengths=dict(idle=2,walk=1.3 if deer else .9,hit=.35,death=1.6)
    lengths.update(dict(sweep=1.13,charge=1.6,stomp=1.83,summon=1.5,stunned=1.8) if deer else dict(run=.48,bite=.72,sleep=3,carry=1.1))
    for clip,duration in lengths.items():
        frames=[]
        for time in sorted(set(np.round(np.linspace(0,duration,round(duration*24)+1),6))|set({'sweep':[.8],'charge':[1.2],'stomp':[1.4]}.get(clip,[]))):
            phase=time/duration
            mode={'hit':'hurt','bite':'pincer','carry':'walk'}.get(clip,clip if clip in DURATION else 'idle')
            if clip=='charge' and time>=1.2:mode='run';phase=(time-1.2)/.4
            local=pose(mode,phase*DURATION[mode])
            if clip=='sleep':
                rest=RigPose(REST)
                rest.put('root')
                rest.put('hips',np.eye(3),[0,.302+.009*np.sin(phase*2*np.pi),-.38])
                for bone in ('spine','chest','neck','head','jaw','ear.L','ear.R','tail1','tail2','tail3'):
                    rest.put_rel(bone,euler_mat(dict(neck=38,head=9,tail1=-18,tail2=-18).get(bone,0),0,0))
                for sign,suffix in [(1,'.L'),(-1,'.R')]:
                    rest.bend('arm'+suffix,'fore'+suffix,'hand'+suffix,[sign*.18,.07,.778],[sign*.24,-1,-1],min_mid_y=.08)
                    rest.bend('thigh'+suffix,'shin'+suffix,'foot'+suffix,[sign*.21,.07,-.15],[sign*.53,-1,-1],min_mid_y=.08)
                local=rest.local
            frames.append([time,{key:[(np.array(pos)*size).tolist(),np.array(rot).tolist()] for key,(pos,rot) in local.items()}])
        clips[clip]=frames
    (folder/'recipe.json').write_text(json.dumps(dict(parts=parts,joints={key:[REST[key][0],value.tolist()] for key,value in joints.items()},clips=clips,size=size)))

if __name__=='__main__':
    for animal in [False,True]:
        for low in [False,True]:build(animal,low,Path(sys.argv[1]))

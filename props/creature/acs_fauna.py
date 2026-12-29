import json
import sys
from pathlib import Path
import numpy as np
from rain_ember import shell_builder, ink, slate, blue, paper, sand, wood, water, red, gold, jade
from acs_fauna_motion import animate
from acs_sky import make as sky


species = 'LsDragon LsPhoenix LsXuanWu LsFox LsDog LsPandaXian LsPandaXiu Rabbit Chicken Snake Boar Bear Turtle Frog Cat Cattle Tiger Panda Fei Lushu'.split()
lengths = [1.95,1.91,1.68,1.49,1.37,1.45,1.53,.68,.74,1.38,1.42,1.76,.85,.52,.88,1.98,1.95,1.41,1.87,1.85]
coats = [jade,red,blue,paper,sand,paper,paper,paper,paper,jade,wood,wood,slate,'78965C',sand,wood,wood,paper,slate,wood]


def make(index,far,out):
    name,coat=species[index],coats[index]
    lod='_lod_'+('far' if far else 'near')
    folder=out/(name+lod)
    folder.mkdir(exist_ok=True,parents=True)
    parts=[]
    part=shell_builder(parts,1,far)
    panda='Panda' in name
    bear=panda or name=='Bear'
    shell=name in ['LsXuanWu','Turtle']
    ox=name in ['Fei','Cattle','Lushu']
    frog=name=='Frog'
    hen=name=='Chicken'
    rabbit=name=='Rabbit'
    snake=name=='Snake'
    low=shell or frog
    height=.36 if low else .93 if ox else .64 if bear or rabbit or hen or name=='Boar' else .73
    head=height+(.55 if hen or name=='Lushu' else .04 if low or name=='Boar' else .25)
    front=.48 if hen or rabbit or frog else .76
    width=.42 if bear or low or rabbit else .31
    bones={'root':[None,[0,0,0]],'body':['root',[0,height,0]],'head':['body',[0,head-.1,front-.2]]}
    def ball(key,center,radii,color):
        xpos,ypos,zpos=center
        wide,tall,long=radii
        part(key,(xpos,ypos,zpos-long),(xpos,ypos,zpos+long),wide,color,depth=tall/wide)
    if index<2:
        source=['MiniLong','MiniFeng'][index]
        sky(source,far,out)
        data=json.loads((out/(source+lod)/'recipe.json').read_text())
        bones,parts=data['joints'],data['parts']
        for piece in parts:
            piece[1]=({red:water,blue:gold} if index==0 else {ink:blue,wood:paper}).get(piece[1],piece[1])
    elif snake:
        previous=np.array([0,.14,-1.18])
        for step in range(16):
            ratio=(step+1)/16
            end=np.array([.37*np.sin(8*ratio)*np.sin(np.pi*ratio),.15+.71*ratio**7,-1.18+1.97*ratio])
            key='coil'+str(step)
            bones[key]=['body',previous.tolist()]
            part(key,previous-.32*(end-previous),end+.29*(end-previous),.045+.11*min(1,ratio*2),jade if step%4 else slate,.94)
            previous=end
        head=.88
        bones['head'][1]=[0,.82,.72]
    else:
        ball('body',(0,height,0),(width,.31 if low else .44 if bear or rabbit else .36,.62 if rabbit or hen or frog else .8),coat)
        part('body',(0,height,.19),(0,head,front),.28,ink if panda else coat,.76)
        if shell:
            ball('body',(0,.47,-.06),(.55,.39,.76),jade if index==2 else '78965C')
            ball('body',(0,.36,-.06),(.58,.12,.8),sand)
            for num in range(6):
                angle=num*np.pi/3
                ball('body',(.32*np.cos(angle),.69,-.06+.43*np.sin(angle)),(.19,.12,.25),blue if index==2 else slate)
            ball('body',(0,.824,-.06),(.21,.081,.26),gold if index==2 else jade)
            if index==2:
                part('body',(0,.43,-.56),(.63,1.18,-.55),.105,jade,.8)
                ball('body',(.63,1.19,-.44),(.14,.13,.23),jade)
        if hen:
            for step in range(3):
                part('head',(0,head+.18,front-.12+step*.12),(0,head+.44,front-.22+step*.15),.094,red,.48)
            part('head',(0,head,front+.16),(0,head-.06,front+.54),.12,sand,.05)
            ball('head',(0,head-.21,front+.21),(.075,.15,.08),red)
        if name in ['Boar','Lushu','Fei']:
            for num in range(7):
                part('body',(0,height+.28,.54-num*.14),(0,height+.59-num*.03,.35-num*.14),.11,ink if name!='Lushu' else paper,.06)
    if index>=2:
        radius=.23 if hen or snake or shell else .38 if bear or rabbit or frog else .31
        ball('head',(0,head,front),(radius,radius*.94,radius*1.08),paper if name=='Lushu' else coat)
        if not (hen or low or snake):
            reach=.56 if ox or name=='Boar' else .39
            ball('head',(0,head-.09,front+.23),(.205,.154,reach-.2),sand if ox or bear else paper)
            ball('head',(0,head-.053,front+reach-.02),(.15 if ox or name=='Boar' else .082,.078,.07),ink)
        for side in [-1,1]:
            def face(across,up,forward):return (side*across,head+up,front+forward)
            if panda:ball('head',face(.214,.03,.264),(.125,.154,.098),ink)
            if frog:ball('head',face(.234,.24,.136),(.151,.173,.167),coat)
            eye=face(radius*.68,.296 if frog else radius*.17,radius*.71 if not panda else .34)
            ball('head',eye,(.061,.075,.059),ink)
            if not far:ball('head',np.add(eye,[side*.028,.024,.046]),(.026,.028,.025),paper)
            if bear:ball('head',face(.27,.291,-.07),(.149,.153,.113),ink)
            elif not (low or snake or hen):
                tip=face(.29,.91 if rabbit else .52 if not ox else .22,-.22)
                part('head',face(.14,.18,-.04),tip,.136,ink if name=='LsDog' else coat,.43 if rabbit else .07)
                if not far:part('head',face(.15,.22,.043),np.add(tip,[0,-.056,.047]),.073,sand if rabbit else red,.08)
            if ox and name!='Lushu':
                part('head',face(.18,.18,0),face(.57,.34,-.12),.103,sand,.61)
                part('head',face(.54,.32,-.11),face(.65,.71 if name=='Fei' else .53,-.02),.072,red if name=='Fei' else paper,.04)
            if name=='Boar':part('head',face(.131,-.17,.34),face(.29,.069,.51),.065,paper,.05)
            if frog:
                ball('body',(side*.395,.29,-.29),(.196,.205,.36),jade)
                part('body',(side*.46,.28,-.11),(side*.57,.079,-.72),.109,coat,.41)
            if name=='LsPandaXian':
                part('head',face(0,.32,0),face(.43,.63,-.15),.089,jade,.065)
            if name=='LsPandaXiu':
                part('body',(side*.24,height+.24,.21),(side*.33,height+.58,-.18),.104,red,.18)
            if snake:continue
            if hen:ball('body',(side*.263,height,.01),(.14,.248,.411),sand)
            for fore in ([0] if hen else [-1,1]):
                key='leg'+str(side+1)+str(fore+1)
                xpos=side*(.15 if hen else width*.77)
                depth=fore*(.285 if rabbit or frog else .407)
                bones[key]=['body',[xpos,height,depth]]
                thick=.05 if hen else .166 if bear or (fore<0 and (frog or rabbit)) else .109
                limb=ink if panda else sand if hen else coat
                part(key,(xpos,height+.07,depth),(xpos,.074,depth-.054),thick,limb,.68)
                ball(key,(xpos,.09,depth+.041),(thick*1.07,.09,.17),ink if ox else limb)
            if name=='Cat':
                for num in range(3):
                    part('body',(side*.04,height+.34,.25-num*.21),(side*.29,height+.11,.16-num*.21),.058,paper,.16)
            if name=='Tiger':
                for stripe in range(5):
                    depth=.42-stripe*.21
                    part('body',(side*.084,height+.34,depth),(side*.317,height-.03,depth-.11),.064,ink,.13)
                part('head',face(.09,.28,.03),face(.309,.04,-.04),.051,ink,.09)
            if name in ['LsPandaXian','LsPandaXiu','LsDog','LsFox']:
                trim={'LsPandaXiu':red,'LsDog':blue}.get(name,jade)
                part('body',(0,height,.33),(0,height+.14,.49),.405,trim,.91)
                part('body',(side*.19,height+.24,.39),(side*.51,height+.33,-.48),.102,trim,.09)
                ball('head',face(.084,.27,.166),(.048,.071,.056),gold)
        if not (snake or low):
            bones['tail']=['body',[0,height,-.39]]
            count=5 if name=='LsFox' else 3 if hen else 1
            for num in range(count):
                spread=num-(count-1)/2
                fluffy=name in ['LsDog','LsFox','Lushu']
                end=np.array([spread*.405 if count>1 else .16,height+(.17 if bear or rabbit else 1.02 if name=='LsFox' else .69)-abs(spread)*.24,-.68 if bear or rabbit else -1.49 if name=='LsFox' else -1.17])
                start=np.array([0,height,-.39])
                if bear or rabbit:ball('tail',end,(.154,.156,.159),paper if rabbit else ink)
                else:
                    mid=start*.38+end*.62
                    part('tail',start,mid,.143 if fluffy or hen else .064,blue if hen else coat,1.15)
                    part('tail',mid,end,.172 if fluffy or hen else .076,[jade,ink,red][num] if hen else red if name=='Lushu' else paper if fluffy else ink,.056)
    points=np.vstack([piece[2] for piece in parts])
    scale=lengths[index]/np.ptp(points,axis=0).max()
    offset=(points.max(0)+points.min(0))/2
    offset[1]=points[:,1].min()
    for piece in parts:piece[2]=((piece[2]-offset)*scale).tolist()
    joints={key:[parent,((point-offset)*scale).tolist() if parent else [0,0,0]] for key,(parent,point) in bones.items()}
    size=np.ptp(points[:,1])*scale
    recipe=dict(parts=parts,joints=joints,size=size,**animate(joints,size,index<7))
    (folder/'recipe.json').write_text(json.dumps(recipe))


if __name__=='__main__':
    for index in range(len(species)):
        for far in [False,True]:make(index,far,Path(sys.argv[1]))

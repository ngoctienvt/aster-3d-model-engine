"""Fit a rounded visual hull to registered creature turnarounds."""
import json
from pathlib import Path
import cv2
import numpy as np
from scipy import ndimage as ndi
from skimage.measure import marching_cubes
from PIL import Image


def register(source, folder, cuts, center, height, body):
    folder.mkdir(exist_ok=True, parents=True)
    image = np.asarray(Image.open(source).convert('RGB'))
    rows, width = image.shape[:2]
    bounds = [0, *[round(value * width / 750) for value in cuts], width]
    views = []
    design = np.full_like(image, 255)
    for index, (name, yaw) in enumerate(zip(('front','side','back'),(0,90,180))):
        left, right = bounds[index:index+2]
        tile = image[:,left:right].copy()
        mask = tile.min(2) < 223
        labels, count = ndi.label(ndi.binary_closing(mask,iterations=2))
        mask = np.isin(labels,np.flatnonzero(np.bincount(labels.ravel())[1:] > 250)+1)
        vertical, horizontal = np.nonzero(mask)
        top, bottom = int(vertical.min()), int(vertical.max())
        mid = round(center*width/750) if index==1 else left+int((horizontal.min()+horizontal.max())/2)
        if folder.name=='beast_wolf' and index!=1:
            mid=round((101 if index==0 else 645)*width/750)
        design[rows-10-(bottom-top):rows-9,left:right] = tile[top:bottom+1]
        views.append(dict(name=name,yaw=yaw,centre=mid,span=[left,right],source_box=[int(horizontal.min())+left,top,int(horizontal.max())+left,bottom]))
    Image.fromarray(design).save(folder/'design.jpg',quality=98,subsampling=0)
    info = dict(image='design.jpg',floor=rows-10,pixels_per_metre=(views[1]['source_box'][3]-views[1]['source_box'][1])/height,views=views,body=body)
    (folder/'sheet.json').write_text(json.dumps(info,indent=2))
    return info


def solve(folder, info, step=3):
    image = np.asarray(Image.open(folder/'design.jpg'))
    floor = info['floor']
    fields = []
    for view in info['views']:
        left,right = view['span']
        mask = image[:,left:right].min(2)<226
        mask = ndi.binary_fill_holes(ndi.binary_closing(mask,iterations=2))
        labels,count = ndi.label(mask)
        mask = np.isin(labels,1+np.flatnonzero(np.bincount(labels.ravel())[1:]>350))
        distance = ndi.distance_transform_edt(mask)-ndi.distance_transform_edt(~mask)
        fields.append((distance,view['centre']-left))
    front, side, back = fields
    radius = max(abs(col-front[1]) for col in np.where(front[0]>0)[1]) + 12
    lateral = np.arange(-radius,radius+step,step)
    along = np.arange(-side[1],side[0].shape[1]-side[1],step)
    vertical = np.arange(-6,floor+1,step)
    volume = np.zeros((len(vertical),len(along),len(lateral)),np.float32)
    bird = info['body']=='bird'
    for index,level in enumerate(vertical):
        row = floor-level
        flank = side[0][row,along+side[1]][:,None]
        def profile(field):
            line,mid = field
            return line[row,np.clip(lateral+mid,0,line.shape[1]-1)]
        front_row, rear_row = profile(front),profile(back)[::-1]
        across = (front_row+rear_row)*.5 + 2
        flank = flank + 1.4
        height = level/floor
        scale = image.shape[1]/750
        depth = along[:,None]/scale
        span = abs(lateral)[None,:]/scale
        deer = radius>245
        if bird:
            if height<.36:
                ankle = 3.1+max(0, .027-height)*105
                legs = (ankle-np.sqrt((span-6.6)**2+((depth+1)/1.65)**2))*scale
                if height<.025:
                    toes = np.maximum.reduce([1.45-abs(span-6.6-shift*np.clip(-depth/22,0,1)) for shift in (-3,3,12)])
                    legs = np.maximum(legs, np.minimum(toes, np.minimum(depth+23,depth*-1+6))*scale)
                feather = (np.clip((level-15)/24,0,5)-abs(span-np.clip((depth-68)*.39,0,14)))*scale
                across = np.where(depth>30,np.minimum(feather,front_row+2),legs)
                flank=np.where(depth>30,flank,flank+3)
            elif height<.72:
                cap = np.interp(depth,[-80,-47,-16,30,62,111],[6,15,35,36,27,7])
                across=np.minimum(across,(cap-span)*scale)
                if height<.425:
                    across=np.where(abs(depth)<12,np.maximum(across,(3.4-abs(span-6.6))*scale),across)
        else:
            if height<.31:
                offset = np.where(depth<0,14 if deer else 13,38 if deer else 34)
                across=np.minimum(across,(10-abs(span-offset))*scale)
                if not deer:
                    across=np.where(depth>113,np.minimum(rear_row+1,(19-abs(span))*scale),across)
            else:
                if deer:
                    cap=np.interp(depth,[-130,-118,-102,-84,-61,-38,0,57,87,114],[6,10,18,24,48,46,32,38,26,8])
                else:
                    cap=np.interp(depth,[-165,-145,-125,-104,-75,-48,-20,52,95,159,211],[5,9,18,32,53,43,28,33,29,21,6])
                across=np.minimum(across,(cap-span)*scale)
                if not deer:
                    across=np.maximum(across,np.minimum((cap-span)*scale,(np.interp(depth,[-165,-127,-88,-30,75,115,165,206],[4,13,21,16,15,17,13,1])-span)*scale))
        field = np.minimum(flank,across)-np.maximum(0,1-np.abs(flank-across)/18)**2*3.5
        if bird and height>.415:
            width=np.interp(depth,[-80,-54,-44,-30,-12,20,45,65,90,110],[2,7,12,16,32,36,30,21,13,4])
            if height>.73:
                width=np.interp(level/scale,[176,193,209,222,231,242],[10,6,4,5,7,4])
            field=np.minimum(flank-(span/width)**2*width*scale*.55,(width-span)*scale)
        if not bird and height>.325:
            width=cap
            if deer:
                width=np.interp(depth,[-130,-117,-102,-85,-62,-44,-24,15,58,84,112],[5,9,16,21,32,44,37,27,36,21,6])
                if level/scale>165:
                    width=np.minimum(width,np.interp(level/scale,[165,181,195],[29,19,14]))
            else:
                width=np.interp(depth,[-165,-147,-127,-106,-78,-54,-32,10,45,75,100,140,170,210],[4,9,15,25,44,46,32,21,32,31,22,30,25,4])
            rounded=flank-scale*span**2/(1.65*width)
            field=np.minimum(rounded,(width-span)*scale)
            if level/scale<164:
                rim=np.minimum(flank,across)-np.maximum(0,1-np.abs(flank-across)/27)**2*5
                field=np.where(span>width*.62,np.maximum(field,rim),field)
                field=np.minimum(field,np.maximum(across,scale*(width*.62-span)))
            if deer and level/scale>139:
                field=np.minimum(field,(-39-depth-(level/scale-139)*.74)*scale)
            if deer and level/scale>186:
                field=np.minimum(field,(196-level/scale)*scale)
                field=np.minimum(field,(-56-depth)*scale)
        volume[index]=field
    def sweep(knots):
        for start,end in zip(knots,knots[1:]):
            first,last=np.array(start),np.array(end)
            if deer and first[0]>=188:
                first[1]=-93+(first[1]+93)*.27
                last[1]=-93+(last[1]+93)*.27
                first[0]+=max(0,first[2]-30)*.17
                last[0]+=max(0,last[2]-30)*.17
            margin=max(first[3],last[3])+4
            axes=[vertical/scale,along/scale,abs(lateral)/scale]
            indices=[np.flatnonzero((axis>=min(first[num],last[num])-margin)&(axis<=max(first[num],last[num])+margin)) for num,axis in enumerate(axes)]
            region=np.ix_(*indices)
            offsets=[axis[selector]-first[num] for num,(axis,selector) in enumerate(zip(axes,region))]
            delta=last-first
            ratio=np.clip(sum(value*change for value,change in zip(offsets,delta))/(delta[:3]@delta[:3]),0,1)
            distance=np.sqrt(sum((value-ratio*change)**2 for value,change in zip(offsets,delta)))
            volume[region]=np.maximum(volume[region],scale*(first[3]+ratio*delta[3]-distance))
    if deer and not bird:
        sweep([(121,-61,0,30),(154,-78,0,22),(179,-87,0,15),(181,-98,0,13),(173,-120,0,6)])
        sweep([(179,-86,9,6),(187,-72,22,5),(194,-62,32,1.8)])
        sweep([(188,-94,6,4),(198,-88,13,4.3),(204,-76,24,5),(205,-57,42,5.3),(202,-31,60,4.5),(199,1,84,4),(201,19,94,3.4),(211,24,98,2.6),(221,23,97,1.2)])
        sweep([(204,-65,33,4),(210,-49,45,5),(225,-31,40,4),(234,-41,36,3),(240,-50,31,1)])
        sweep([(205,-53,44,4),(215,-29,54,4),(230,-22,58,3),(238,-30,62,1)])
        sweep([(201,-18,69,3.6),(210,2,78,3.6),(224,14,80,3),(234,9,72,1)])
        sweep([(209,1,77,3),(209,19,86,2.6),(220,26,84,1)])
        sweep([(203,-47,49,3.8),(191,-29,61,3.2),(185,-18,71,2.6),(188,-8,77,1)])
        sweep([(201,-85,17,3),(211,-79,20,2.6),(216,-83,26,1)])
        sweep([(196,-89,11,3),(194,-107,20,3),(197,-116,29,2.4),(211,-118,32,1)])
        sweep([(203,-74,24,3),(215,-78,30,2.7),(227,-69,29,2),(235,-76,26,1)])
        sweep([(116,73,0,13),(111,95,0,10),(94,107,0,4)])
        for shift in (0,12,23):
            sweep([(117-shift*.48,-68+shift,30,10),(140-shift*.5,-49+shift,41,9),(165-shift*.7,-18+shift,34,2)])
    elif not bird:
        for shift in (0,13,27):
            sweep([(177-shift,-94+shift*.6,26,10),(160-shift,-76+shift,42,10),(142-shift,-61+shift,50,5),(122-shift,-51+shift,49,1.6)])
            sweep([(122,92,8,11),(116-shift,131,20+shift*.42,11),(100-shift,163,28+shift*.42,8),(75-shift,180,32+shift*.42,2)])
        sweep([(198,-109,0,16),(189,-134,0,10),(184,-156,0,5)])
        sweep([(207,-106,12,8),(221,-114,14,6),(238,-118,16,1.8)])
    else:
        for shift in (0,12,24):
            sweep([(144-shift,-17,23,9),(139-shift,7,31,8),(124-shift,34,31,7),(103-shift,58,26,4),(89-shift,71,22,1.8)])
    return volume, np.array([vertical[0],along[0],lateral[0]]),step


def section_field(folder,info):
    image = np.asarray(Image.open(folder/'design.jpg'))
    view = info['views'][1]
    left,right = view['span']
    scale = image.shape[1]/960
    mask = image[:,left:right].min(2)<225
    mask = ndi.binary_fill_holes(ndi.binary_closing(mask,iterations=3))
    distance = (ndi.distance_transform_edt(mask)-ndi.distance_transform_edt(~mask))/scale
    step = 3
    depth = np.arange(left,right,step)
    levels = np.arange(-8,info['floor']+1,step)
    radius = int(scale*info['radius'])
    lateral = np.arange(-radius,radius+1,step)
    span = abs(lateral)[None,:]/scale
    along = depth[:,None]/scale
    coordinate=along
    if info.get('companion') and info['body']!='drake':
        start,_,end,_=view['source_box']
        coordinate=(along*scale-start)/(end-start)
    cap = np.interp(coordinate,*zip(*info['sections']))
    volume = np.empty((len(levels),len(depth),len(lateral)),np.float32)
    for index,level in enumerate(levels):
        height = level/scale
        flank = distance[info['floor']-level,depth-left,None]
        width = cap.copy()
        offset = np.zeros_like(width)
        if info['body']=='coiled':
            fraction=height*scale/(view['source_box'][3]-view['source_box'][1])
            reach=(end-start)/scale
            ring=np.hypot((coordinate-.5)*reach,span)
            loop=1-((ring-.39*reach)/(.108*reach))**2-((fraction-.097)/.099)**2
            midline=np.interp(fraction,[0,.12,.22,.31,.46,.65,.79,1],[.12,.12,.23,.29,.27,.46,.48,.24])
            bend=np.interp(fraction,[0,.2,.46,.74,1],[0,3,-20,9,0])
            tube=np.interp(fraction,[0,.27,.64,.85,.94,1],[.15,.126,.092,.081,.135,.098])*reach
            neck=tube-np.hypot((coordinate-midline)*reach,lateral[None,:]/scale-bend)
            if fraction>.31:
                neck=np.minimum(flank-.49*((lateral[None,:]/scale-bend)**2)/tube,tube-abs(lateral[None,:]/scale-bend))
            volume[index]=scale*np.maximum(loop*14,np.minimum(neck,height-.1*reach))
            continue
        if info.get('companion') and info['body']!='drake':
            from companion_profiles import section
            flank,width,offset=section(info,along,height,flank,width,scale,lateral[None,:]/scale)
        elif info['body']=='drake':
            from sky_profiles import drake_section
            flank,width,offset=drake_section(along,height,flank,width,lateral/scale,info['young'])
        elif info['body']=='serpent':
            width=np.minimum(width, np.maximum(4,flank*1.05+9))
            legs=((along<315)|((along>459)&(along<610))) & (height<np.where(along<315,54,49))
            offset=np.where(legs,32*np.clip((54-height)/14,0,1),0)
            width=np.where(legs,13+3*(height<12),width)
            near_leg=((along>246)&(along<330))|((along>531)&(along<616))
            split=np.where(near_leg,1,-1)*lateral[None,:]/scale
            flank=np.minimum(flank, np.maximum(split, height-np.where(along<330,57,51)))
            if height>245:
                offset[:]=min(36,(height-245)*.58)
                width=np.minimum(width,9)
            elif height>192:
                width=np.where(along<245, np.minimum(width,17),width)
        else:
            legs=(along<655)&(height<127)
            offset=np.where(legs,np.interp(height,[0,70,107,127],[51,47,34,0]),0)
            width=np.where(legs,np.interp(height,[0,24,53,90,126],[34,29,25,34,65]),width)
            width=np.where((along>641)&(height<171),np.minimum(width,19),width)
            if height>125:
                width=np.minimum(width,np.sqrt(np.maximum(1,2*width*flank)))
        radial=abs(span-offset)
        if info['body']=='vulpine':
            radial=np.where(along*scale>view['source_box'][0]+.49*(view['source_box'][2]-view['source_box'][0]),abs(lateral[None,:]/scale-offset),radial)
        volume[index]=scale*np.minimum(flank-.54*radial**2/width,width-radial)
    if info.get('crests'):
        for ridge in info['crests']:
            for start,end in zip(ridge,ridge[1:]):
                start,end=np.array(start),np.array(end)
                delta=end-start
                pad=max(start[3],end[3])+6
                axes=[levels/scale,depth/scale,abs(lateral)/scale]
                region=np.ix_(*[np.flatnonzero((axis>=min(low,high)-pad)&(axis<=max(low,high)+pad)) for axis,low,high in zip(axes,start,end)])
                offsets=[axis[indices]-value for axis,indices,value in zip(axes,region,start)]
                phase=np.clip(sum(part*amount for part,amount in zip(offsets,delta))/np.dot(delta[:3],delta[:3]),0,1)
                distance=np.sqrt(sum((part-phase*amount)**2 for part,amount in zip(offsets,delta)))
                field=start[3]+phase*delta[3]-distance
                volume[region]=np.maximum(volume[region],field*scale)
    return volume,np.array([levels[0],depth[0]-view['centre'],lateral[0]]),step


def sculpt(folder,info):
    if info['body']=='fan':
        from sky_profiles import fan_field
        volume,origin,step=fan_field(folder,info)
    elif 'sections' in info:
        volume,origin,step = section_field(folder,info)
    else:
        volume,origin,step = solve(folder,info)
    if info['body']=='bird':
        volume=ndi.gaussian_filter(volume,.52)
    volume = ndi.gaussian_filter(volume,.85 if info["body"]=="bird" else 1.18)
    volume[:,[0,-1],:]=-8
    volume[:,:,[0,-1]]=-8
    volume[[0,-1]]=-8
    labels,count = ndi.label(volume>0)
    sizes = np.bincount(labels.ravel())[1:]
    print(folder.name,sorted(sizes,reverse=True)[:12],flush=True)
    discard = ~np.isin(labels, 1+np.flatnonzero(sizes>=sizes.max()))
    volume[discard] = np.minimum(volume[discard],-.1)
    vertices,faces,_,_ = marching_cubes(volume,0,allow_degenerate=False)
    points = (vertices*step+origin)[:,[2,1,0]] / info['pixels_per_metre']
    points[:,2] -= points[:,2].min()
    unit=Image.open(folder/'design.jpg').width/750/info['pixels_per_metre']
    levels=points[:,2]/unit
    if folder.name=='boss_stone_deer':
        lift=np.clip((levels-125)/53,0,1)*np.clip((-points[:,1]/unit-32)/32,0,1)
        points[:,2]+=unit*lift*16
        points[:,1]-=unit*lift*5
    elif info['body']=='bird':
        points[:,1]+=unit*3*np.sin((levels-174)/12)*np.clip((levels-170)/15,0,1)
        points[:,0]*=1+.1*np.clip((levels-95)/15,0,1)*np.clip((174-levels)/15,0,1)
    if 'dimension' in info:
        factor=info['dimension']/np.ptp(points[:,info['axis']])
        points*=factor
        info['pixels_per_metre']/=float(factor)
        (folder/'sheet.json').write_text(json.dumps(info,indent=2))
    np.savez(folder/'dense.npz',v=points,f=faces)

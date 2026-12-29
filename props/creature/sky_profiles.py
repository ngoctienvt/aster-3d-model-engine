import numpy as np
from PIL import Image
from scipy import ndimage as ndi

profiles={
    'acs_boss_feng':('fan',[270,484],316,12,0,[], 'sky60'),
    'MiniFeng':('fan',[234,514],291,1.2,0,[], 'sky60'),
    'acs_boss_zhulong':('drake',[137,614],378,14,73,[(195,7),(230,19),(272,30),(315,28),(392,21),(451,30),(519,14),(604,10),(718,18),(775,4)],'sky60'),
    'MiniLong':('drake',[163,591],374,1.2,68,[(228,8),(263,21),(302,24),(362,18),(430,23),(475,26),(550,11),(630,6),(691,13),(745,4)],'sky60')}

def fan_field(folder,info):
    image=np.asarray(Image.open(folder/'design.jpg'))
    front,side=info['views'][:2]
    left,right=front['span']; step=3
    mask=ndi.binary_fill_holes(ndi.binary_closing(image[:,left:right].min(2)<225,iterations=3))
    distance=ndi.distance_transform_edt(mask)-ndi.distance_transform_edt(~mask)
    lateral=np.arange(left,right,step)-front['centre']
    levels=np.arange(-8,info['floor']+1,step)
    depth=np.arange(side['span'][0],side['span'][1],step)-side['centre']
    volume=np.empty((len(levels),len(depth),len(lateral)),np.float32)
    wide=(front['source_box'][2]-front['source_box'][0])/2
    span=abs(lateral)/wide
    for index,level in enumerate(levels):
        high=level/(front['source_box'][3]-front['source_box'][1]); flank=distance[info['floor']-level,lateral+front['centre']-left]
        tail=np.clip((.43-high)/.16,0,1)
        reach=np.maximum(0,span-.09)
        sweep=tail*1.22*reach+(1-tail)*.68*reach**1.35
        arch=np.interp(high,[0,.19,.36,.49,.62,.76,.87,1],[0,.045,.08,0,-.07,-.06,-.17,.12])
        mid=wide*(sweep+arch+.08*np.sin(span*7)*reach)
        radius=np.minimum(np.maximum(4,flank*1.25+6),wide*np.interp(span,[0,.1,.22,.6,1],[.17,.13,.065,.038,.018]))
        radial=abs(depth[:,None]-mid)
        volume[index]=np.minimum(flank+1.6-.32*radial**2/radius,radius-radial)
    return volume,np.array([levels[0],depth[0],lateral[0]]),step

def drake_section(along,height,flank,width,lateral,young):
    front,rear,limit=(274,443,62) if young else (247,462,70)
    legs=(along<520)&(height<limit)
    width=np.minimum(width*1.18,np.maximum(5,flank*1.18+8))
    offset=np.where(legs, (29 if young else 39)*np.clip((limit-height)/22,0,1),0)
    width=np.where(legs,(9 if young else 14)+3*(height<12),width)
    split=np.where(((along>front)&(along<355))|(along>rear),1,-1)*lateral[None,:]
    flank=np.minimum(flank,np.maximum(split,np.where(along<520,height-limit,100)))
    if height>237:
        offset[:]=min(36,(height-237)*.68);width=np.minimum(width,8)
    return flank+1.1,width,offset

def sky_joint(info,point,joints):
    lateral,height,depth=point
    front,side=info['views'][:2];scale=info['pixels_per_metre']
    level=height*scale/(front['source_box'][3]-front['source_box'][1])
    if info['body']=='drake':
        along=(side['centre']-depth*scale-side['source_box'][0])/(side['source_box'][2]-side['source_box'][0])
        count=sum(key.startswith('coil') for key in joints)
        return 'head' if level>.69 and along<.32 else 'coil'+str(round(np.clip(along,0,1)*(count-1)))
    span=abs(lateral)*scale*2/(front['source_box'][2]-front['source_box'][0])
    if span<.13:return 'head' if level>.69 else 'body'
    if level<.34:
        train=1 if lateral<0 else 3
        return 'train%d_%d'%(train,min(5,1+int(span*5)))
    return ('wing' if span<.39 else 'elbow' if span<.68 else 'primary')+('0' if lateral<0 else '2')

import numpy as np
from sky_profiles import profiles as sky

sources={'LsDragon':'MiniLong','LsPhoenix':'MiniFeng','LsPandaXiu':'LsPandaXian'}
profiles={
    'LsXuanWu':('squat',[198,535],379,1.34,132,[(0,5),(.06,26),(.21,30),(.29,87),(.55,114),(.82,99),(.93,33),(1,3)],'fauna62'),
    'LsFox':('vulpine',[196,559],322,1.43,128,[(0,3),(.08,17),(.14,32),(.27,24),(.43,28),(.5,18),(.73,36),(.9,24),(1,3)],'fauna62'),
    'LsDog':('hound',[202,529],366,1.39,65,[(0,4),(.09,18),(.2,37),(.35,48),(.53,37),(.78,48),(.91,36),(1,6)],'fauna62'),
    'Panda':('bear',[198,542],382,1.22,117,[(0,7),(.07,39),(.17,68),(.29,99),(.48,106),(.77,103),(.91,82),(1,8)],'fauna62'),
    'LsPandaXian':('bear',[216,514],371,1.52,126,[(0,6),(.09,42),(.2,61),(.32,103),(.47,115),(.74,103),(.93,79),(1,8)],'fauna62')}
profiles['LsPandaXiu']=(*profiles['LsPandaXian'][:3],1.32,121,[(0,6),(.09,41),(.2,62),(.32,95),(.47,105),(.74,91),(.93,75),(1,7)],'fauna62')
for name in ('LsDragon','LsPhoenix'):
    body,cuts,center,_,radius,sections,_=sky[sources[name]]
    profiles[name]=(body,cuts,center,1.92 if body=='fan' else 1.98,radius,sections,'fauna62')


def section(info,along,height,flank,width,scale,lateral):
    left,top,right,bottom=info['views'][1]['source_box']
    fraction=(along*scale-left)/(right-left)
    level=height*scale/(bottom-top)
    body=info['body']
    if info.get('wild'):
        from wild_profiles import section as wild_section
        return wild_section(body,fraction,level,flank,width,lateral)
    limit,spread,girth={'squat':(.32,78,33),'bear':(.44,58,41),'hound':(.41,32,14),'vulpine':(.45,16,8)}[body]
    offset=np.zeros_like(width)
    if body=='squat':
        serpent=level>.63
        if serpent:
            narrow=(fraction<.38) | (level>.86)
            width=np.where(narrow,np.minimum(13,flank+6),width)
        width=np.where(fraction>.93,12,width)
    if body=='vulpine':
        tail=fraction>.49
        split=np.clip((fraction-.49)*200,0,72)
        middle=.58+.19*(fraction-.5)
        offset=np.where(tail,np.where(level>.77,0,np.where(level>middle,split,-split)),offset)
        width=np.where(tail,np.minimum(width,np.maximum(3,flank+9)),width)
    if body=='hound':
        width=np.where((fraction>.65)&(level>.64),np.minimum(20,flank+8),width)
    if body=='bear' and level>.64:
        width=np.where(fraction>.51,np.minimum(width,36 if info.get('compact') else 44),width) if info.get('mantle') else width
    if body!='squat' and level>.875:
        ears=(fraction<.35)
        offset=np.where(ears,spread*.65*np.clip((level-.875)*26,0,1),offset)
        width=np.where(ears,np.minimum(width,10+girth*.21),width)
    blend=np.clip((limit-level)/.115,0,1)
    if body=='vulpine':blend=np.where(fraction>.49,0,blend)
    offset=offset*(1-blend)+spread*blend
    width=width*(1-blend)+girth*(1+.18*(level<.08))*blend
    if body in ('hound','vulpine') and level<.34:
        cut=.62 if body=='vulpine' else .89
        separate=np.where(fraction<cut,-1,1)*lateral
        flank=np.where((fraction>.39)&(fraction<(.72 if body=='vulpine' else 1.01)),np.minimum(flank,np.maximum(separate,(level-.24)*280)),flank)
    if info.get('mantle'):
        pendant=(fraction<.205)&(level<.54)
        width=np.where(pendant,8,width)
        offset=np.where(pendant,0,offset)
    return flank,np.maximum(2,width),offset


def joint(info,point,joints):
    lateral,height,depth=point
    view=info['views'][1];left,top,right,bottom=view['source_box'];scale=info['pixels_per_metre']
    along=(view['centre']-depth*scale-left)/(right-left)
    level=height*scale/(bottom-top)
    body=info['body']
    if body in ('coiled','rooster','anuran','carapace'):
        from wild_profiles import wetland_joint
        return wetland_joint(body,along,level,lateral)
    if info.get('wild') and 'tail' in joints:
        from wild_profiles import tail_start
        if along>tail_start[body] or (body=='ophidian' and along>.68 and level>.72):return 'tail'
    if 'tail' in joints and ((body=='vulpine' and along>.48) or (body=='hound' and along>.7 and level>.63)):return 'tail'
    if along<(.23 if body=='squat' else .25) and level>.36:return 'head'
    if level<(.29 if body=='squat' else .43):return 'leg'+('2' if lateral>0 else '0')+('2' if along<.53 else '0')
    return 'body'

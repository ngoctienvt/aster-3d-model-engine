import numpy as np

profiles={
    'Tiger':('panther',[137,598],364,1.28,76,[(0,6),(.05,32),(.12,48),(.23,58),(.44,48),(.66,60),(.78,51),(.82,11),(1,8)],'fauna62'),
    'Cat':('feline',[212,536],382,.72,48,[(0,4),(.09,26),(.18,29),(.28,37),(.49,29),(.73,38),(.84,26),(.88,10),(1,8)],'fauna62'),
    'Bear':('ursine',[199,553],383,1.65,111,[(0,8),(.06,28),(.17,58),(.29,78),(.43,97),(.65,84),(.84,92),(.95,64),(1,9)],'fauna62'),
    'Boar':('tusked',[196,554],390,1.14,100,[(0,12),(.07,23),(.2,46),(.35,75),(.5,89),(.74,79),(.89,55),(.95,9),(1,4)],'fauna62')}


pasture={
    'Cattle':('zebu',[178,562],375,1.54,100,[(0,8),(.07,24),(.16,32),(.31,76),(.48,67),(.64,61),(.82,71),(.94,45),(.969,6),(1,7)],'fauna62'),
    'Fei':('ophidian',[183,562],364,1.52,95,[(0,7),(.09,26),(.19,40),(.32,70),(.53,51),(.72,66),(.83,45),(.86,10),(1,9)],'fauna62'),
    'Lushu':('courser',[184,555],350,1.79,63,[(0,6),(.09,19),(.18,28),(.26,50),(.46,39),(.64,51),(.73,34),(.82,24),(1,4)],'fauna62'),
    'Rabbit':('hare',[195,518],355,.58,70,[(0,4),(.09,19),(.18,26),(.28,43),(.48,35),(.71,48),(.85,39),(.93,15),(1,5)],'fauna62')}

tail_start={'panther':.81,'feline':.84,'ursine':1.1,'tusked':.94,'zebu':.952,'ophidian':.862,'courser':.744,'hare':.913}


def pasture_section(body,fraction,level,flank,width,lateral):
    knee,spread,girth,front,rear={
        'zebu':(.30,43,14,.332,.816), 'ophidian':(.33,45,16,.27,.747),
        'courser':(.41,24,9,.26,.667), 'hare':(.34,29,10,.255,.826)}[body]
    tail=(fraction>tail_start[body])
    if body=='ophidian':tail=tail|((fraction>.68)&(level>.72))
    if body=='zebu':tail=tail|((fraction>.942)&(level<.64))
    blend=np.clip((knee+.09-level)/.14,0,1)
    offset=np.where(tail,0,spread*blend)
    width=np.where(tail,np.minimum(width,24 if body=='courser' else 12),width*(1-blend)+girth*blend*(1+.25*(level<.06)))
    if level<knee+.035:
        paired=(fraction>.5) if body in ('zebu','hare') else np.ones_like(fraction,dtype=bool)
        if body=='hare':
            paired=np.zeros_like(fraction,dtype=bool)
            offset=np.where(fraction>.5,40*blend,18*blend)
            width=np.where(fraction>.5,width*1.19,width)
        split=np.where(fraction<.5,front,rear)
        side=np.where(fraction<split,-1,1)*lateral
        flank=np.where(paired&~tail,np.minimum(flank,side+max(0,level-knee+.05)*580),flank)
    if body in ('hare','courser'):
        ear=np.clip((level-(.74 if body=='hare' else .93))/(.26 if body=='hare' else .07),0,1)
        tips=fraction<.42
        offset=np.where(tips,offset+np.sqrt(ear)*(29 if body=='hare' else 16),offset)
        width=np.where(tips,width*(1-min(1,ear*4))+min(1,ear*4)*(11 if body=='hare' else 6),width)
    elif level>.845:
        if level>.922:
            flank=np.where((fraction<.30)&(fraction>.125),np.minimum(flank,(.927-level)*300),flank)
        width=np.where(fraction<.31,np.minimum(width,max(4,32-(level-.845)*230)),width)
    return flank,np.maximum(width,2),offset


wetland={
    'Chicken':('rooster',[210,544],382,.76,94,[(0,5),(.09,19),(.18,34),(.3,70),(.43,79),(.54,53),(.63,29),(.88,17),(1,4)],'fauna62'),
    'Snake':('coiled',[246,499],375,1.03,151,[(0,9),(.1,34),(.26,37),(.6,27),(1,12)],'fauna62'),
    'Turtle':('carapace',[213,529],370,.53,141,[(0,12),(.07,36),(.21,31),(.29,82),(.44,123),(.59,132),(.76,118),(.91,62),(.96,14),(1,3)],'fauna62'),
    'Frog':('anuran',[245,500],369,.5,159,[(0,14),(.08,61),(.21,82),(.38,89),(.55,85),(.71,80),(.87,64),(1,8)],'fauna62')}


def wetland_joint(body,along,level,lateral):
    side='2' if lateral>0 else '0'
    if body=='coiled':
        return 'head' if level>.86 else 'coil'+str(int(np.clip((level-.16)*21,0,15)))
    if body=='rooster':
        if level<.23:return 'leg'+side+'1'
        return 'tail' if along>.54 else 'head' if level>.61 and along<.32 else 'body'
    if along<.24 and level>.37:return 'head'
    if level<(.36 if body=='carapace' else .42):return 'leg'+side+('2' if along<.53 else '0')
    return 'body'


def section(body,fraction,level,flank,width,lateral):
    if body=='rooster':
        blend=np.clip((.265-level)/.07,0,1)*(fraction<.44)
        width=np.where((level>.89)&(fraction<.32),8,width)
        width=np.where(fraction>.56,np.minimum(width,flank*.72+6),width)
        flank=np.where((blend>.6)&(fraction>.313),np.minimum(flank,(.313-fraction)*300),flank)
        return flank,np.maximum(2,width*(1-blend)+blend*(5+10*(level<.045))),blend*31
    if body=='carapace':
        legs=((fraction>.16)&(fraction<.43))|((fraction>.71)&(fraction<.92))
        blend=np.clip((.393-level)/.126,0,1)*legs
        return flank,width*(1-blend)+blend*30,blend*88
    if body=='anuran':
        rear=fraction>.55
        blend=np.clip((np.where(rear,.48,.51)-level)/.21,0,1)
        offset=blend*np.where(rear,101,65)
        girth=np.where(rear,44,18)+np.clip((.14-level)*130,0,17)
        return flank,width*(1-blend)+blend*girth,offset
    if body in ('zebu','ophidian','courser','hare'):
        return pasture_section(body,fraction,level,flank,width,lateral)
    shoulder,spread,girth,ear,tail,split={
        'panther':(.46,32,19,.91,.806,.665),
        'feline':(.42,17,10,.70,.842,.8),
        'ursine':(.40,54,34,.86,1.1,.80),
        'tusked':(.32,40,11,.76,.94,.83)}[body]
    distal=fraction>tail
    if body=='feline' and level>.58: distal=fraction>.72
    width=np.where(distal,np.minimum(width,10),width)
    legs=np.clip((shoulder-level)/.14,0,1)
    offset=np.where(distal,0,spread*legs)
    width=np.where(distal,width,width*(1-legs)+legs*girth*(1+.18*(level<.07)))
    if level<shoulder:
        side=np.where(fraction<split,-1,1)*lateral
        rear=(fraction>.53)&(fraction<tail)
        if body=='tusked':
            rear=rear|((fraction>.25)&(fraction<.52))
            side=np.where(fraction<.52,np.where(fraction<.385,-1,1)*lateral,side)
        flank=np.where(rear,np.minimum(flank,side+(level-shoulder+.11)*330),flank) if level>shoulder-.11 else np.where(rear,np.minimum(flank,side),flank)
    if body=='tusked' and level>.82:width=np.minimum(width,12+max(0,.98-level)*240)
    if body=='ursine':ear=.80
    if level>ear:
        tips=(fraction<(.37 if body=='tusked' else .25)) & (fraction>.10 if body=='ursine' else True)
        blend=min(1,(level-ear)*20)
        offset=np.where(tips,spread*.88*blend,offset)
        width=np.where(tips,width*(1-blend)+blend*girth*.65,width)
    return flank,np.maximum(width,2),offset

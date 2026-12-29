import numpy as np

profiles={
    'Tiger':('panther',[137,598],364,1.28,76,[(0,6),(.05,32),(.12,48),(.23,58),(.44,48),(.66,60),(.78,51),(.82,11),(1,8)],'fauna62'),
    'Cat':('feline',[212,536],382,.72,48,[(0,4),(.09,26),(.18,29),(.28,37),(.49,29),(.73,38),(.84,26),(.88,10),(1,8)],'fauna62'),
    'Bear':('ursine',[199,553],383,1.65,111,[(0,8),(.06,28),(.17,58),(.29,78),(.43,97),(.65,84),(.84,92),(.95,64),(1,9)],'fauna62'),
    'Boar':('tusked',[196,554],390,1.14,100,[(0,12),(.07,23),(.2,46),(.35,75),(.5,89),(.74,79),(.89,55),(.95,9),(1,4)],'fauna62')}


def section(body,fraction,level,flank,width,lateral):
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

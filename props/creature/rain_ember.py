import json
import sys
from pathlib import Path
import numpy as np
from reed_stone import shell_builder
from motion_frost_wolf import REST, DURATION, pose

ink, slate, blue, paper, sand, wood, water, red, gold, jade = '263334 40605D 285679 F5EDD6 D4BD8B A26A43 72ADA4 B94A3D DCB568 288477'.split()


def crane(part, far):
    bones = {'root':(None,(0,0,0)), 'body':('root',(0,1.55,0)), 'neck':('body',(0,1.74,.32)), 'head':('neck',(0,2.78,.64))}
    part('body',(0,1.63,-.98),(0,1.69,.65),.41,paper,depth=.82)
    part('body',(0,1.75,-.93),(0,1.89,.28),.3,water,depth=.7)
    part('neck',(0,1.61,.31),(0,2.22,.62),.235,paper,.58)
    part('neck',(0,2.11,.6),(0,2.53,.46),.144,ink,.76)
    part('neck',(0,2.43,.46),(0,2.84,.72),.119,ink,.92)
    part('head',(0,2.77,.48),(0,2.8,.99),.187,paper)
    part('head',(0,2.82,.89),(0,2.68,1.65),.105,sand,.035,depth=.73)
    part('head',(0,2.89,.89),(0,3,.53),.103,red,.1,depth=.6)
    for sign,suffix in [(1,'.L'),(-1,'.R')]:
        def pt(xpos,height,depth):return (sign*xpos,height,depth)
        wing='wing'+suffix
        leg='leg'+suffix
        bones[wing]=('body',pt(.21,1.84,.17))
        bones[leg]=('root',pt(.17,1.6,0))
        part(leg,pt(.17,1.67,0),pt(.21,.83,-.13),.113,slate,.62)
        part(leg,pt(.21,.89,-.13),pt(.21,.043,.04),.074,ink,.81)
        part(leg,pt(.21,0,.1),pt(.21,.104,.1),.087,ink,depth=2.1)
        for toe in [-.1,.1]:part(leg,pt(.21,.055,.11),pt(.21+toe,.031,.39),.039,ink,.19)
        part('head',pt(.133,2.78,.89),pt(.181,2.81,.62),.064,ink,.45)
        part('head',pt(.15,2.8,.859),pt(.184,2.808,.81),.031,gold)
        part('head',pt(.108,2.875,.67),pt(.22,2.65,.05),.057,blue,.04)
        for num in range(3):
            part('body',pt(.08*num,1.74,-.46),pt(.21*num,1.36+num*.04,-1.65+num*.16),.16,[blue,ink,water][num],.06,depth=.51)
        part(wing,pt(.12,1.78,.24),pt(1.45,2.18,.08),.33,paper,.84,depth=1.25)
        part(wing,pt(.27,1.78,-.18),pt(1.97,2.08,-.39),.315,blue,.36,depth=1.56)
        for num in range(9):
            ratio=num/8
            start=pt(.29+ratio,1.83+.31*ratio,.13)
            end=pt(.52+2.09*ratio,1.39+.65*ratio+.17*ratio**2,-1.29+1.34*ratio**2)
            part(wing,start,end,.203,ink if num>5 else blue,.095,depth=.49)
            if not far or num%2==0:
                part(wing,np.array(start)+[0,.126,.06],np.array(end)*.68+np.array(start)*.32+[0,.13,0],.176,water if num>4 else paper,.1,depth=.53)
        part(wing,pt(.22,1.99,.32),pt(1.64,2.29,.17),.126,jade,.18)
    return bones


def tiger(part,far):
    ink, red = '1B2729', 'E46A58'
    part('spine',(0,.74,-.68),(0,.748,.59),.292,ink,depth=.94)
    part('hips',(0,.47,-.39),(0,.979,-.34),.284,ink)
    part('chest',(0,.42,.31),(0,1,.35),.343,wood)
    part('neck',(0,.72,.29),(0,1.107,.712),.326,ink,.79)
    part('head',(0,1.082,.483),(0,1.075,.989),.275,wood)
    part('jaw',(0,.985,.748),(0,.921,1.036),.114,sand,.84,depth=.65)
    part('head',(0,1.076,.969),(0,1.028,1.103),.074,ink,depth=.66)
    for sign,suffix in [(1,'.L'),(-1,'.R')]:
        def pt(xpos,height,depth):return (sign*xpos,height,depth)
        part('ear'+suffix,pt(.123,1.211,.69),pt(.246,1.368,.609),.095,ink)
        part('head',pt(.037,1.018,.9),pt(.136,.987,1.054),.099,sand)
        part('head',pt(.086,1.132,.966),pt(.244,1.184,.793),.049,ink,.51)
        part('head',pt(.108,1.12,.96),pt(.191,1.145,.905),.025,gold,.54)
        part('head',pt(.09,.981,1.038),pt(.111,.851,1.049),.033,paper,.05)
        for num in range(3):
            part('head',pt(.18,1.146-.057*num,.793),pt(.376-.031*num,1.057-.077*num,.543),.091,[ink,sand,ink][num],.055)
            part('head',pt(.012,1.292-.035*num,.751+.069*num),pt(.197,1.263-.045*num,.732+.069*num),.042,ink,.1)
        for front in (True,False):
            upper,lower,paw=[key+suffix for key in (('arm','fore','hand') if front else ('thigh','shin','foot'))]
            shoulder,knee,ankle=[np.array(REST[key][1]) for key in (upper,lower,paw)]
            part(upper,shoulder+[0,.16,0],knee-[0,.091,0],.195,ink,.58)
            part(lower,knee+[0,.075,0],ankle-[0,.04,0],.109,wood,.77)
            part(paw,ankle-[0,.07,0],ankle+[0,.102,0],.115,ink,depth=1.36)
            part(lower,knee+[0,.021,0],knee-[0,.059,0],.119,ink,.91)
            if not far:
                for toe in [-.055,0,.055]:part(paw,ankle+[toe,.002,.064],ankle+[toe,-.04,.19],.038,sand,.23)
        for num in range(5):
            depth=.32-.175*num
            part('spine',pt(.03,.995,depth),pt(.289,.669,depth-.108),.066,wood,.12)
            part('spine',pt(.036,1.01,depth),pt(.235,.911,depth-.069),.059,red,.14)
            if not far:part('spine',pt(.199,.94,depth-.047),pt(.258,.876,depth+.015),.018,red,.08)
        for num in range(3):
            part('chest',pt(.212,.875+.052*num,.39),pt(.399,.72+.074*num,.138),.103,ink,.1)
            part('chest',pt(.285,.886+.052*num,.36),pt(.394,.753+.074*num,.16),.039,red,.08)
    for index,(start,end) in enumerate([((0,.78,-.5),(0,.61,-.83)),((0,.64,-.78),(0,.445,-1.07)),((0,.46,-1.035),(.14,.55,-1.38))]):
        bone='tail'+str(index+1)
        part(bone,start,end,.064,ink,.86)
        part(bone,np.array(start)*.55+np.array(end)*.45,np.array(start)*.34+np.array(end)*.66,.068,wood,.93)
    return REST

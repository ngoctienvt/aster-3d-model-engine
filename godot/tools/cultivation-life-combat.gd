extends "cultivation-labor.gd"

const LIFE = {
    "sleep":["Idle",4.,true,""], "sit_eat":["Idle",2.,true,"","contact",1.],
    "drink":["Drink",2.,false,"","contact",1.], "meditate":["Idle",3.,true,""],
    "talk":["Idle_Talking_Loop",2.4,true,""], "teach":["Idle",2.8,true,""],
    "listen":["Idle",2.2,true,""], "sick_idle":["Idle",2.,true,""]}
const COMBAT = {
    "slash":["Slash",.8,false,"steel_sword","contact",.4], "dart":["Throw",.9,false,"","release",.45],
    "storm":["Idle",2.,false,"steel_sword","contact",.5,1.,1.5], "guard":["Guard",1.6,true,""],
    "pull":["Idle",1.2,false,"","release",.6], "quake":["Idle",1.2,false,"","contact",.8],
    "mend":["Cast",1.4,false,"bell","release",.7], "ward":["Idle",2.,true,"","release",.5],
    "vow":["Idle",2.,false,"bell","release",1.2], "bow_shot":["Idle",1.2,false,"bow","release",.72],
    "spear_attack":["Thrust",1.,false,"spear","contact",.5], "hit":["Hit",.55,false,""],
    "stun":["Idle",1.4,true,""]}

func shape(key, phase, spec):
    var wave = sin(TAU*phase)
    var pulse = .5-.5*cos(TAU*phase)
    var pose = {"offset":Vector3(0,.903,0),"Hips":Vector3.ZERO}
    for side in ["L","R"]:
        var hand = 1. if side=="L" else -1.
        for bone in ["Thigh","Knee","Foot","Tail","Hem"]: pose[bone+side]=Vector3.ZERO
        if key in ["meditate","sit_eat"]:
            pose.offset=Vector3(0,.544,0)
            pose["Thigh"+side]=Vector3(-1.55,hand*.88,0)
            pose["Knee"+side]=Vector3(.14,0,-hand*2.29)
            pose["Foot"+side]=Vector3(.94,0,0)
            pose["Tail"+side]=Vector3(-1.24,hand*.5,0)
            pose["Hem"+side]=Vector3(.35,0,0)
            var eat=pulse if key=="sit_eat" and side=="R" else 0.
            pose["Arm"+side]=Vector3(-.48-.46*eat,0,.17*hand)
            pose["Elbow"+side]=Vector3(-.8-1.41*eat,0,-.74*hand)
            pose.Chest=Vector3(.12-.105*pulse,0,0)
            pose.Head=Vector3(.26+.09*wave if key=="sit_eat" else .2-.12*pulse,0,0)
        if key=="guard":
            pose.Chest=Vector3(.28+.04*wave,.44,0)
            pose["Arm"+side]=Vector3(-.89,0,hand*.34)
            pose["Elbow"+side]=Vector3(-1.82,0,-hand*.59)
        if key=="sleep":
            pose.offset=Vector3(0,.96,0)
            pose.Hips=Vector3(-PI/2,0,0)
            pose.Spine=Vector3(.055,0,0)
            pose.Chest=Vector3(.025*pulse,0,0)
            pose.Head=Vector3(.08,.34,0)
            pose["Arm"+side]=Vector3(-.11,0,.12*hand)
            pose["Elbow"+side]=Vector3(-.34,0,-.45*hand)
        if key=="ward":
            pose["Arm"+side]=Vector3(-2.35-.1*wave,0,hand*.85)
            pose["Elbow"+side]=Vector3(-.42,0,0)
            pose.Head=Vector3(-.29,0,0)
        if key=="pull":
            pose["Arm"+side]=Vector3(-1.48+.88*pulse,0,hand*.48)
            pose["Elbow"+side]=Vector3(-.12-1.78*pulse,0,0)
        if key=="vow":
            var rise=smoothstep(.08,.6,phase)-smoothstep(.64,1.,phase)
            pose["Arm"+side]=Vector3(-.45-2.3*rise,0,hand*.34)
            pose["Elbow"+side]=Vector3(-1.72+1.5*rise,0,-hand*.51)
            pose.Chest=Vector3(.35-.52*rise,0,0)
    match key:
        "teach":
            pose.ArmR=Vector3(-.8-.74*pulse,.2,-.46)
            pose.ElbowR=Vector3(-1.32+1.21*pulse,0,0)
            pose.Chest=Vector3(.08,.38*wave,0)
        "listen": pose.Head=Vector3(.28*pulse,.06,.08)
        "sick_idle":
            pose.Chest=Vector3(.38+.16*pulse,0,.15)
            pose.Head=Vector3(.41,0,0)
            pose.ArmR=Vector3(-.53,0,-.37)
            pose.ElbowR=Vector3(-1.9,0,1.18)
        "stun":
            pose.Spine=Vector3(.26,.11*wave,.29*wave)
            pose.Head=Vector3(.4,.4*wave,.22*cos(TAU*phase))
        "storm":
            var strike=pow(maxf(0.,cos(phase*TAU*4)),2) if phase>.125 and phase<.875 else 0.
            pose.Chest=Vector3(.32*strike,.65*sin(phase*TAU*4)+.36*cos(phase*TAU*2),0)
            pose.ArmR=Vector3(-2.63+1.85*strike,0,-.48)
            pose.ElbowR=Vector3(-.68+.59*strike,0,0)
        "quake":
            var lift=smoothstep(.05,.48,phase)-smoothstep(.49,2./3.,phase)
            var slam=smoothstep(.48,2./3.,phase)-smoothstep(.67,1.,phase)
            pose.ThighR=Vector3(-1.46*lift,0,0)
            pose.KneeR=Vector3(1.72*lift,0,0)
            pose.Chest=Vector3(-.18*lift+.71*slam,0,0)
            pose.ArmR=Vector3(-.28-2.27*lift,0,-.56)
            pose.ArmL=Vector3(-.41,0,.94*lift)
        "bow_shot":
            var draw=smoothstep(.03,.57,phase)-smoothstep(.6,.69,phase)
            pose.ArmL=Vector3(-1.47,0,.05)
            pose.ElbowL=Vector3(-.1,0,0)
            pose.ArmR=Vector3(-1.44+1.45*draw,0,-1.25*draw)
            pose.ElbowR=Vector3(-.21-1.51*draw,0,.68)
    return pose

func _initialize():
    var source=load(BASE+"shared/motion.res")
    for group in ["life","combat"]:
        var library=AnimationLibrary.new()
        var specs=LIFE if group=="life" else COMBAT
        for key in specs:
            var spec=specs[key]
            var clip=bake(key,spec,source.get_animation(spec[0]))
            var result=library.add_animation(key,clip)
            assert(result==OK)
            print(key," ",spec)
        var saved=ResourceSaver.save(library,BASE+"anim_"+group+".res")
        if saved!=OK: quit(saved); return
    quit()


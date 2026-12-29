extends SceneTree

const BASE = "res://assets/cultivation-together/characters/"
const STATE = {
    "idle":["Idle",2.4,true,""], "walk":["Walk",.32,true,"", "step",0.,.18],
    "run":["Run",.44,true,"","step",0.,.22], "downed":["Death",2.,true,""],
    "carried":["Idle",.32,true,""], "carry_person":["Walk",.32,true,"","step",0.,.16],
    "first_aid":["Fixing_Kneeling",1.6,true,"","contact",.56,1.2],
    "death":["Death",1.6,false,""], "breakthrough":["Cast",2.,false,"","release",1.26]}
const WORK = {
    "chop":["Idle",1.2,true,"axe","contact",.72], "mine":["Idle",1.4,true,"pickaxe","contact",.84],
    "build":["Idle",1.,true,"hammer","contact",.6], "draw_water":["Farm_Watering",2.,true,"bucket","contact",1.2],
    "sow":["Farm_PlantSeed",1.6,true,"hoe","contact",.96], "irrigate":["Farm_Watering",1.8,true,"bucket","release",1.08],
    "reap":["Farm_Harvest",1.4,true,"sickle","contact",.84], "cook":["Idle",1.6,true,"ladle","contact",.96],
    "craft":["Idle",1.2,true,"pestle","contact",.72], "smith":["Idle",.8,true,"hammer","contact",.48],
    "pickup":["PickUp",1.,false,"","contact",.58], "setdown":["SetDown",1.,false,"","release",.48],
    "carry_walk":["Walk",.32,true,"","step",0.,.16]}

func stride(pose, phase, duration, sprint):
    var support = .32 if sprint else .5
    var span = 4.5 * duration / (.989446 * .81445)
    var lift = .048 if sprint else .032
    var height = .798 - lift*cos(4*PI*(phase-support*.5)+PI)
    pose.offset = Vector3(0,height,0)
    pose.Hips = Vector3.ZERO
    for side in ["L","R"]:
        var cycle = fposmod(phase+(.5 if side=="R" else 0.),1.)
        var swing = maxf(0.,(cycle-support)/(1.-support))
        var reach = span*(support*.5-cycle+smoothstep(0.,1.,swing))
        var drop = height-.11-(.19 if sprint else .095)*pow(sin(PI*swing),2)
        var distance = sqrt(reach*reach+drop*drop)
        var bend = acos(clampf((distance*distance-.41*.41-.4*.4)/(.328),-1.,1.))
        var thigh = -atan2(reach,drop)-atan2(.4*sin(bend),.41+.4*cos(bend))
        pose["Thigh"+side] = Vector3(thigh+atan2(.015,.41),0,0)
        pose["Knee"+side] = Vector3(bend-atan2(.015,.41)-atan2(.015,.4),0,0)
        pose["Foot"+side] = Vector3(-thigh-bend+atan2(.015,.4)+.45*sin(PI*swing),0,0)
        pose["Tail"+side] = Vector3(thigh*.68,0,0)
        pose["Hem"+side] = Vector3(bend*.52,0,0)

func shape(key, phase, spec):
    var pose = {}
    var wave = sin(TAU*phase)
    var beat = smoothstep(.29,.6,phase)-smoothstep(.6,.96,phase)
    var wind = smoothstep(0.,.29,phase)-smoothstep(.29,.6,phase)
    if key in ["walk","run","carry_person","carry_walk"]:
        stride(pose,phase,spec[1],key=="run")
    if key in ["carry_person","carried","carry_walk"]:
        var rider = key=="carried"
        var goods = key=="carry_walk"
        pose.Chest = Vector3(.12 if goods else .38,0,0)
        if rider: pose.offset = Vector3(0,1.13-.024*cos(4*PI*phase),-.32)
        for side in ["L","R"]:
            var sign_side = 1 if side=="L" else -1
            pose["Arm"+side] = Vector3(-1.23 if rider else (-.68 if goods else .81),0,.23*sign_side)
            pose["Elbow"+side] = Vector3(-.78 if rider else -1.15,0,-.29*sign_side)
            if rider:
                pose["Thigh"+side] = Vector3(-1.45,0,.46*sign_side)
                pose["Knee"+side] = Vector3(1.54+.08*wave,0,0)
                pose["Tail"+side] = Vector3(-1.21,0,.34*sign_side)
    if key=="first_aid":
        var press = pow(cos(PI*(phase-.35)/.4),2) if phase>.15 and phase<.95 else 0.
        pose.Chest = Vector3(.42+.32*press,0,0)
        for side in ["L","R"]:
            pose["Arm"+side] = Vector3(-1.03+.22*press,0,0)
            pose["Elbow"+side] = Vector3(-.66+.53*press,0,0)
    if spec[3]!="":
        var low = key in ["mine","sow","reap","draw_water"]
        var force = key in ["mine","chop","build","smith","sow"]
        var sweep = .68*wave if key in ["cook","reap"] else -.37*wind+.26*beat
        pose.Chest = Vector3(.09+(.77 if low else .32)*beat-.18*wind,sweep,0)
        pose.Head = Vector3(.14,-.4*sweep,0)
        pose.ArmL = Vector3(-.48+.48*beat,0,.48)
        pose.ElbowL = Vector3(-.89,0,0)
        pose.ArmR = Vector3(-.9-(1.34 if force else .34)*wind+.27*beat,.1,-.32)
        pose.ElbowR = Vector3(-.78-.36*wind+.61*beat,0,.15)
        pose.WristR = Vector3(.16+.48*beat,1.57 if force else 0.,0.)
        if key=="chop": pose.Chest = Vector3(.12+.18*beat,1.05*sweep-.41*wind,.12*beat)
        if key=="craft": pose.ArmR.x = -.92-.52*wind+.43*beat
        if spec[3]=="bucket": pose.WristR = Vector3(1.58+.64*wind-.35*beat,0,beat if key=="irrigate" else 0.)
    return pose

func bake(key,spec,source):
    var clip = Animation.new()
    clip.resource_name = key
    clip.length = spec[1]
    clip.loop_mode = Animation.LOOP_LINEAR if spec[2] else Animation.LOOP_NONE
    var samples = 100
    for idx in source.get_track_count():
        var kind = source.track_get_type(idx)
        if kind not in [Animation.TYPE_POSITION_3D,Animation.TYPE_ROTATION_3D]: continue
        var track = clip.add_track(kind)
        var path = source.track_get_path(idx)
        clip.track_set_path(track,path)
        var bone = str(path.get_subname(0))
        for frame in samples+1:
            var phase = float(frame)/samples
            var pose = shape(key,phase,spec)
            var sample = phase
            if key=="downed": sample = .99
            elif spec[2] and source.loop_mode==Animation.LOOP_NONE: sample = .5-.5*cos(TAU*phase)
            elif spec[2] and frame==samples: sample=0.
            var at = sample*source.length
            if kind==Animation.TYPE_POSITION_3D:
                var pos = pose.get("offset",source.position_track_interpolate(idx,at))
                if key=="downed": pos.y+=.006*sin(TAU*phase)
                clip.position_track_insert_key(track,phase*spec[1],pos)
            else:
                var rotation = Quaternion.from_euler(pose[bone]) if pose.has(bone) else source.rotation_track_interpolate(idx,at)
                clip.rotation_track_insert_key(track,phase*spec[1],rotation)
    if spec.size()>4:
        var marker = clip.add_track(Animation.TYPE_METHOD)
        clip.track_set_path(marker,NodePath("MotionEvents"))
        for time in spec.slice(5):clip.track_insert_key(marker,time,{"method":spec[4],"args":[]})
    return clip

func _initialize():
    var source = load(BASE+"shared/motion.res")
    for group in ["state","work"]:
        var lib = AnimationLibrary.new()
        var specs = STATE if group=="state" else WORK
        for key in specs:
            var spec = specs[key]
            var clip = bake(key,spec,source.get_animation(spec[0]))
            assert(lib.add_animation(key,clip)==OK)
            print(key," ",spec," tracks=",clip.get_track_count())
        assert(ResourceSaver.save(lib,BASE+"anim_"+group+".res")==OK)
    quit()


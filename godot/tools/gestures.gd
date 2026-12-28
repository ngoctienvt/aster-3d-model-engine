extends RefCounted
# FK gestures in local radians. Build one-shots with explicit rest keys at both ends.
static func append(lib: AnimationLibrary) -> void:
    for key in ["Thrust","Draw","Sheathe","TurnLeft","TurnRight"]:
        var clip := Animation.new()
        clip.resource_name=key
        clip.length=.82 if key=="Thrust" else 1.08
        var source := lib.get_animation("Idle")
        for i in source.get_track_count():
            var kind := source.track_get_type(i)
            var path := source.track_get_path(i)
            var bone := String(path.get_subname(0))
            var idx := clip.add_track(kind)
            clip.track_set_path(idx,path)
            for j in 49:
                var t := j/48.
                var pose := sample(key,t)
                var at := t*clip.length
                if kind==Animation.TYPE_POSITION_3D:
                    clip.position_track_insert_key(idx,at,pose.get("offset",Vector3(0,.883,0)))
                else:
                    var q := source.rotation_track_interpolate(i,t*.9)
                    if bone in pose:
                        q=Quaternion.from_euler(pose[bone])
                    clip.rotation_track_insert_key(idx,at,q)
        lib.add_animation(key,clip)

static func sample(key: String,t: float) -> Dictionary:
    var pose := {}
    if key.begins_with("Turn"):
        var side := 1. if key=="TurnLeft" else -1.
        var yaw := side*PI*.5*smoothstep(.09,.92,t)
        pose.Hips=Vector3(0,yaw,0)
        pose.Head=Vector3(0,side*.54*sin(PI*t),0)
        pose.Chest=Vector3(0,side*.31*sin(PI*t),0)
        for s in [1.,-1.]:
            var suffix := "L" if s==1. else "R"
            var u := clampf((t-(.06 if s==side else .47))/.45,0.,1.)
            var bend := .61*sin(PI*u)
            pose["Thigh"+suffix]=Vector3(-.12-bend*.6,side*PI*.5*smoothstep(0.,1.,u)-yaw,0)
            pose["Knee"+suffix]=Vector3(.24+bend,0,0)
            pose["Foot"+suffix]=Vector3(-.12-bend*.4,0,0)
        return pose
    if key=="Thrust":
        var wind := smoothstep(0.,.27,t)*(1.-smoothstep(.27,.48,t))
        var reach := smoothstep(.26,.47,t)*(1.-smoothstep(.57,.96,t))
        pose.ThighR=Vector3(-.49,0,-.085)
        pose.ThighL=Vector3(.045,0,.085)
        pose.KneeR=Vector3(.45,0,0)
        pose.KneeL=Vector3(.405,0,0)
        pose.FootR=Vector3(.04,0,0)
        pose.FootL=Vector3(-.45,0,0)
        pose.Chest=Vector3(.21*reach,.53*reach-.42*wind,0)
        pose.Head=Vector3(-.12*reach,-.35*reach+.22*wind,0)
        pose.ArmR=Vector3(.18+.54*wind-1.46*reach,-.25*reach,-.32)
        pose.ElbowR=Vector3(-1.56-.48*wind+1.45*reach,0,.18)
        pose.WristR=Vector3(.16,-.18,.04)
        pose.ArmL=Vector3(-.55+.97*reach,0,.44)
        pose.ElbowL=Vector3(-.77+.55*reach,0,-.3)
    else:
        var f := 1.-t if key=="Sheathe" else t
        var draw := smoothstep(.29,.64,f)
        var lift := smoothstep(.02,.28,f)*(1.-smoothstep(.65,.98,f))
        pose.Chest=Vector3(.12*lift,.44*lift-.66*draw,0)
        pose.Head=Vector3(.32*lift,-.21*lift+.22*draw,0)
        pose.ArmR=Vector3(-.54*lift-.32*draw,.15,.59*lift-1.45*draw-.12)
        pose.ElbowR=Vector3(-.32-.88*lift+.47*draw*lift,0,.45*lift)
        pose.ArmR.z+=.93*draw*smoothstep(.58,1.,f)
        pose.ArmL=Vector3(-.08,0,.26)
        pose.ElbowL=Vector3(-.68,0,-.11)
    return pose

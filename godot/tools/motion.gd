extends RefCounted
# Coordinates are +Y up and +Z forward. The original studio loops stay in place.
const CLIPS := {"Idle": 4.2, "Walk": 1.16, "Salute": 3.8}

static func stride(t: float, height: float) -> Vector3:
    # Two-link IK in the sagittal plane. The support foot tracks a constant belt speed.
    var f := fposmod(t,1.0)
    var swing := clampf(2.0*f-1.0,0.,1.)
    var z := .209*(1.-4.*f) if f<.5 else -.209*cos(swing*PI)
    # Hips pivot is 1 cm above Thigh. Account for both that offset and the sole.
    var rise := maxf(0.,sin(swing*PI))
    var down := height-.1005-.105*pow(rise,1.35)
    var reach := clampf(Vector2(down,z).length(),.06,.8103)
    var a := Vector2(.41,.015).length()
    var b := Vector2(.40,.015).length()
    var hip := atan2(-z,down)-acos(clampf((a*a+reach*reach-b*b)/(2*a*reach),-1,1))+atan2(.015,.41)
    var bend := PI-acos(clampf((a*a+b*b-reach*reach)/(2*a*b),-1,1))-atan2(.015,.41)-atan2(.015,.40)
    var toe := (-.31*sin(2.*PI*swing)+.14*rise)*rise
    return Vector3(hip,bend,-hip-bend+toe)

static func pose(name: String, t: float) -> Dictionary:
    var step := TAU*t
    var walk := name=="Walk"
    var salute := smoothstep(.08,.34,t)*(1.0-smoothstep(.57,.85,t)) if name=="Salute" else 0.0
    var breath := cos(step)*.009
    var lean := sin(step)
    var h := .889-.011*cos(2*step) if walk else .903
    var q := {}
    q["Hips"] = Vector3(0.,-.048*cos(step) if walk else .069,.013*lean if walk else -.012)
    q["Spine"] = Vector3(.046 if walk else -.01+breath,.05*cos(step) if walk else -.038,.007*lean)
    q["Chest"] = Vector3(breath-.023+.056*salute,.065*cos(step) if walk else -.141+.039*lean,.01)
    q["Neck"] = Vector3(.028-breath,0.,0.)
    q["Head"] = Vector3(.076+.022*lean+.085*salute,
            -.052*cos(step) if walk else .131+.114*sin(step-.6),-.057+.046*lean)
    q["Mane"] = Vector3(.13+.046*sin(2*step) if walk else .037+.032*lean,-.064*lean,.032*cos(step))
    q["Ends"] = Vector3(.092*lean if walk else .043*sin(step-.86),.027,.055*sin(step-.63))
    for s in [-1,1]:
        var side := "L" if s==1 else "R"
        var lift: float = salute if s==-1 else 0.0
        var leg := stride(t if s==1 else t+.5,h) if walk else Vector3(-.096*s-.069,.12,.096*s-.051)
        # Hip yaw already sweeps the planted leg. Extra thigh yaw pushes the ankle sideways.
        q["Thigh"+side] = Vector3(leg.x,0. if walk else .039*s,-.014*s if walk else .022*s)
        q["Knee"+side] = Vector3(leg.y,0,0)
        q["Foot"+side] = Vector3(leg.z,.077*s,0)
        var relax := 0.0 if walk else (1.0 - lift)
        q["Clavicle"+side] = Vector3(0.,-.036*s,(.061*lift-.032*relax)*s)
        var sweep: float = .332*cos(step)*s if walk else .058*lean*s+.055*s
        q["Arm"+side] = Vector3(sweep-.467*lift,(.036+.045*relax)*s-.42*lift*s, (.099-.052*relax+.008*lean+.289*lift)*s)
        q["Elbow"+side] = Vector3(-.255-.151*absf(sin(step)) if walk else -.31-.065*s-1.29*lift,0.,-.048*s-.456*lift*s)
        q["Wrist"+side] = Vector3(.14-.167*lift,(.211-.035*relax)*s,(-.087+.028*relax)*s)
        q["Pendant"+side] = Vector3(.115*lean,.03,.08*sin(step-.3))
        q["Tail"+side] = Vector3((.171+.084*s*cos(step)) if walk else .052+.026*lean,-.034*s,.027*s)
        q["Hem"+side] = Vector3(.092*sin(step-.71)*s,.031,.039*s*cos(step))
    # Sweep the root slowly. Distal joints trail the hips or shoulder.
    for j in 9:
        var u := j/8.
        var wave := step-u*1.92
        q["Brush"+str(j)] = Vector3(.028*sin(2.*wave) if walk else .012*sin(wave),
            (.084-.056*u)*sin(wave),.019*cos(wave))
    for j in 7:
        var u := j/6.
        var wave := step*2.-u*2.68
        q["Silk"+str(j)] = Vector3((.089 if walk else .021)+.018*cos(wave),.022*sin(wave),.026*cos(wave))
    # Counter the pelvis roll and the lateral arc of the stance leg.
    q["offset"] = Vector3(-.018*sin(step) if walk else -.016,h,.0)
    return q

static func library() -> AnimationLibrary:
    var lib := AnimationLibrary.new()
    for name: String in CLIPS:
        var clip := Animation.new()
        clip.resource_name = name
        clip.length = CLIPS[name]
        clip.loop_mode = Animation.LOOP_LINEAR
        var samples := 48 if name=="Walk" else 36
        var tracks := {}
        for i in range(samples):
            var t := i/float(samples)
            var pose_data := pose(name,t)
            for key: String in pose_data:
                var point := key=="offset"
                if i==0:
                    var idx := clip.add_track(Animation.TYPE_POSITION_3D if point else Animation.TYPE_ROTATION_3D)
                    clip.track_set_path(idx,NodePath("Rig:"+("Hips" if point else key)))
                    tracks[key] = idx
                var at := t*clip.length
                if point:
                    clip.position_track_insert_key(tracks[key],at,pose_data[key])
                else:
                    clip.rotation_track_insert_key(tracks[key],at,Quaternion.from_euler(pose_data[key]))
        lib.add_animation(name,clip)
    preload("res://tools/action-baker.gd").append(lib)
    return lib

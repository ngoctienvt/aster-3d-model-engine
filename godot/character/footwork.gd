extends RefCounted
const Stature=preload("res://character/stature.gd")
# Time of mid-support, half width of planted interval, and forward metres per cycle.
const GAIT := {"Run":[.13,.69,.043,5.36],"Jog":[.118,.618,.056,4.68]}

static func speed(clip: String,rig: Skeleton3D,profile: Dictionary,player: AnimationPlayer) -> float:
    if not player.has_animation(clip):
        return 0.
    var leg:=Stature.leg_ratio(profile)
    var distance:=0.
    if clip in GAIT:
        distance=GAIT[clip][3]*leg
    elif clip in ["Walk","WalkGuard","WalkCharge","WalkCast","WalkShield","WalkLantern","WalkTorch","WalkTalking"]:
        distance=.836*leg+.024
        if clip=="WalkCast":
            return distance*rig.scale.y/player.get_animation("Walk").length
    return distance*rig.scale.y/player.get_animation(clip).length

static func stride(rig: Skeleton3D,key: String,t: float,ground: float) -> void:
    var cfg: Array=GAIT[key]
    var scale:=rig.get_bone_pose_scale(rig.find_bone("ThighL")).x
    var hips:=rig.find_bone("Hips")
    for i in 2:
        var dt: float=t-cfg[i]
        var w:=1.-smoothstep(cfg[2],cfg[2]+.047,absf(dt))
        if w<=0.:
            continue
        var foot:=rig.get_bone_global_pose(rig.find_bone("FootL" if i==0 else "FootR"))
        var target_z: float=(-.087-dt*cfg[3])*scale if key=="Run" else (-.069-dt*cfg[3])*scale
        var correction:=Vector3((.088+.043*scale)*(1. if i==0 else -1.)-foot.origin.x,
            -maxf(ground,0.),target_z-foot.origin.z)
        rig.set_bone_pose_position(hips,rig.get_bone_pose_position(hips)+correction*w)

static func turn(rig: Skeleton3D,key: String,t: float,solver) -> void:
    var sign_y:=1. if key=="TurnLeft" else -1.
    var hips:=rig.find_bone("Hips")
    var p:=rig.get_bone_pose_position(hips)
    p.y-=.026*sin(PI*t)
    rig.set_bone_pose_position(hips,p)
    for side in ["L","R"]:
        var s:=1. if side=="L" else -1.
        var u:=clampf((t-(.06 if s==sign_y else .5))/.44,0.,1.)
        var yaw:=sign_y*PI*.5*smoothstep(0.,1.,u)
        var basis:=Basis(Vector3.UP,yaw)
        var ratio:=rig.get_bone_pose_scale(rig.find_bone("Thigh"+side)).x
        var goal:=basis*Vector3(s*(.088+.043*ratio),.091+.81*(1.-ratio)+.084*ratio*sin(PI*u),0.)
        solver.reach(rig,side,goal,basis,true)

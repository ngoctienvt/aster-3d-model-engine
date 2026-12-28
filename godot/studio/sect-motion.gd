extends RefCounted
# Built locally from fitted Aster tracks. Studio playback does not require source files.
const PATH := "res://studio/sect-motion.res"

static func packed() -> AnimationLibrary:
    if not ResourceLoader.exists(PATH):
        return null
    return load(PATH) as AnimationLibrary

static func attach(actor, library: AnimationLibrary) -> bool:
    if not library or actor.player.add_animation_library("sect",library)!=OK:
        return false
    actor.player.mixer_applied.connect(adjust.bind(actor))
    return true

static func description() -> Dictionary:
    var library:=packed()
    var info:={}
    if library:
        for key in library.get_animation_list():
            var clip:=library.get_animation(key)
            info["sect/"+key]={"style":clip.get_meta("style"),"label":clip.get_meta("label"),
                "weapon":clip.get_meta("weapon"),"loop":clip.loop_mode!=Animation.LOOP_NONE,
                "seconds":snappedf(clip.length,.001)}
    return info

static func adjust(actor) -> void:
    var key:=String(actor.player.assigned_animation)
    if not key.begins_with("sect/"):
        return
    var rig: Skeleton3D=actor.rig
    var contacts=actor.contacts
    var clip: Animation=actor.player.get_animation(key)
    var phase: float=actor.player.current_animation_position/actor.player.current_animation_length
    if key.ends_with("_Death") or clip.has_meta("lift"):
        contacts.solve(rig,actor.worn,"Death",phase)
        if clip.has_meta("lift"):
            var lift: PackedFloat32Array=clip.get_meta("lift")
            var t:=clampf(phase,0.,1.)*(lift.size()-1)
            var h:=lerpf(lift[floori(t)],lift[ceili(t)],t-floorf(t))
            var hip:=rig.find_bone("Hips")
            rig.set_bone_pose_position(hip,rig.get_bone_pose_position(hip)+Vector3.UP*h)
    if not "weapon" in actor.worn or actor.worn.weapon.name not in ["halberd","staff"]:
        return
    var id:=rig.find_bone("WristR")
    var hand:=rig.get_bone_global_pose(id)
    var grip: Vector3=hand*contacts.RIGHT
    var aim: Vector3=(hand.basis*contacts.SHAFT).normalized()
    var room_y:=maxf(0.,grip.y+rig.position.y/rig.scale.y-.1)/hand.basis.y.length()
    var y:=clampf(aim.y,-room_y/1.14,room_y/.66)
    if y!=aim.y:
        var horizontal:=Vector3(aim.x,0.,aim.z).normalized()
        if horizontal.length_squared()<.5:
            horizontal=Vector3.BACK
        var safe:=horizontal*sqrt(maxf(0.,1.-y*y))+Vector3.UP*y
        contacts.orient(rig,id,Basis(Quaternion(aim,safe))*hand.basis.orthonormalized())

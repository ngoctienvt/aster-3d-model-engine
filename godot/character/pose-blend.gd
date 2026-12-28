extends RefCounted
# Capture the visible pose, including the preceding IK and procedural joints.
var previous := {}
var source_hip := Vector3.ZERO
var duration := 0.
var target := ""
var from_free := false
var grip := 0.

func begin(rig: Skeleton3D,clip: Animation,key: String,hand: MeshInstance3D,source: String) -> void:
    from_free=source in preload("res://character/actions.gd").FREE
    previous.clear()
    target=key
    duration=minf(.21,clip.length*.85)
    var markers: Dictionary=preload("res://character/actions.gd").EVENTS.get(key,{})
    for event in markers:
        if event.begins_with("step_"):
            continue
        var times: Array=markers[event]
        if times[0]>0.:
            duration=minf(duration,clip.length*times[0])
    for i in clip.get_track_count():
        if clip.track_get_type(i)!=Animation.TYPE_ROTATION_3D:
            continue
        var path:=clip.track_get_path(i)
        if path.get_subname_count()!=1 or path.get_concatenated_names()!=&"Rig":
            continue
        var bone:=rig.find_bone(path.get_subname(0))
        if bone>=0:
            previous[bone]=rig.get_bone_pose_rotation(bone)
    for side in ["L","R"]:
        for prefix in ["Thumb","Index","Middle","Ring","Little","Toe"]:
            for suffix in ([""] if prefix=="Toe" else ["1","2","3"]):
                var idx:=rig.find_bone(prefix+suffix+side)
                if idx>=0:
                    previous[idx]=rig.get_bone_pose_rotation(idx)
    source_hip=rig.get_bone_pose_position(rig.find_bone("Hips"))
    var idx:=hand.find_blend_shape_by_name("GripL") if hand else -1
    grip=hand.get_blend_shape_value(idx) if idx>=0 else 0.

func apply(rig: Skeleton3D,player: AnimationPlayer,contacts,worn: Dictionary) -> float:
    if previous.is_empty():
        return 1.
    var t:=player.current_animation_position
    if target!=player.assigned_animation or not player.is_playing() or t>=duration:
        previous.clear()
        return 1.
    # Zero acceleration at the boundary avoids a visible kick on short transitions.
    var u:=clampf(t/duration,0.,1.)
    var w:=u*u*u*(10.+u*(-15.+6.*u))
    for idx in previous:
        var start: Quaternion=previous[idx]
        rig.set_bone_pose_rotation(idx,start.slerp(rig.get_bone_pose_rotation(idx),w).normalized())
    var hip:=rig.find_bone("Hips")
    var p:=source_hip.lerp(rig.get_bone_pose_position(hip),w)
    rig.set_bone_pose_position(hip,p)
    if "body" in worn and not from_free and not target.begins_with("Swim_"):
        var floor_y: float=contacts.floor_height(rig,worn)+rig.position.y/rig.scale.y
        if floor_y<0.:
            rig.set_bone_pose_position(hip,p-Vector3.UP*floor_y)
    return w

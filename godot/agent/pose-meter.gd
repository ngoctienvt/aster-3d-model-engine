extends RefCounted
# Rigid sole, skull and grip vertices use the same morph weights and bone poses as the game.
const Stature = preload("res://character/stature.gd")
var actor
var rig: Skeleton3D
var bone_ids := {}
var inv_bind := {}

func skin(key: String) -> Transform3D:
    return rig.transform*rig.get_bone_global_pose(bone_ids[key])*inv_bind[key]

func points(slot: String) -> PackedVector3Array:
    var piece: MeshInstance3D = actor.worn[slot]
    var mesh: ArrayMesh = piece.mesh
    var output := PackedVector3Array()
    for i in mesh.get_surface_count():
        var coords: PackedVector3Array = mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
        var src := coords.duplicate()
        var targets := mesh.surface_get_blend_shape_arrays(i)
        for q in piece.get_blend_shape_count():
            var weight := piece.get_blend_shape_value(q)
            if weight==0.:
                continue
            var dst: PackedVector3Array = targets[q][Mesh.ARRAY_VERTEX]
            for k in coords.size():
                coords[k] += (dst[k]-src[k])*weight
        output.append_array(coords)
    return output

func lowest(vertices: PackedVector3Array, key: String) -> float:
    var floor_y:=INF
    for v in skin(key)*vertices:
        floor_y=minf(floor_y,v.y)
    return floor_y*1000.

func measure(subject, sample_count:=48) -> Dictionary:
    actor=subject
    rig=subject.rig
    var issues: Array[String]=[]
    actor.set_process(false)
    actor.blink(0.)
    actor.player.stop()
    rig.reset_bone_poses()
    Stature.apply(rig,actor.proportions)
    rig.force_update_all_bone_transforms()
    for idx in rig.get_bone_count():
        var key:=rig.get_bone_name(idx)
        bone_ids[key]=idx
        inv_bind[key]=rig.get_bone_global_rest(idx).affine_inverse()
    var height := Stature.height(actor.proportions)
    var top := -INF
    var skull:=skin("Head")
    var wolf: bool=actor.worn.head.name=="wolf"
    var tip:=-INF
    for vertex in points("head"):
        var v:=skull*vertex
        tip=maxf(tip,v.y)
        # Stature is measured at the skull, excluding projecting ears and scalp fur.
        if not wolf or absf(vertex.x)<.032:
            top=maxf(top,v.y)
    var error_mm := absf(top*1000.-height*10.)
    if not is_finite(error_mm) or error_mm>=.4:
        issues.append("height mismatch %.3f mm"%error_mm)
    var left := PackedVector3Array()
    var right := PackedVector3Array()
    for v in points("boots" if actor.worn.has("boots") else "body"):
        if v.y<.009:
            if v.x>0.:
                left.append(v)
            else:
                right.append(v)
    if left.is_empty() or right.is_empty():
        issues.append("missing sole")
    var readings := {"height_cm":height,"top_with_ears_cm":snappedf(tip*100.,.01),"skull_error_mm":snappedf(error_mm,.001),"issues":issues,
        "frames":3*sample_count,"worst_foot_mm":0.}
    for clip in ["Idle","Walk","Salute"]:
        var drop:=INF
        var rise:=-INF
        var hip:=-INF
        var head_front:=0.
        actor.player.play(clip)
        actor.player.pause()
        for j in sample_count:
            actor.player.seek(actor.player.current_animation_length*j/sample_count,true)
            rig.force_update_all_bone_transforms()
            var y := minf(lowest(left,"FootL"),lowest(right,"FootR"))
            drop = minf(drop,y)
            rise = maxf(rise,y)
            hip = maxf(hip,rig.get_bone_global_pose(bone_ids.Hips).origin.y)
            head_front += rig.get_bone_global_pose(bone_ids.Head).origin.z/sample_count
        readings[clip] = {"min_mm":snappedf(drop,.01),"max_mm":snappedf(rise,.01),"head_z":snappedf(head_front,.001)}
        var worst:=maxf(absf(drop),absf(rise))
        readings.worst_foot_mm=maxf(readings.worst_foot_mm,snappedf(worst,.01))
        if not is_finite(hip) or not is_finite(worst) or worst>2.:
            issues.append(clip+" sole %.2f..%.2f mm"%[drop,rise])
    return readings

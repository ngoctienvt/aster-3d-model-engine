extends SceneTree
const Hero = preload("res://character/lyra.tscn")
const Slots = preload("res://character/slots.gd")

func _initialize() -> void:
    test.call_deferred()

func test() -> void:
    var actor = Hero.instantiate()
    root.add_child(actor)
    var rig: Skeleton3D = actor.rig
    var frames := []
    var names := []
    for i in rig.get_bone_count():
        names.append(rig.get_bone_name(i))
    var passed := true
    for clip in ["Idle","Salute","Walk"]:
        actor.player.play(clip)
        actor.player.pause()
        for i in 48:
            var t := i/48.
            actor.player.seek(actor.player.current_animation_length*t,true)
            rig.force_update_all_bone_transforms()
            var transforms := []
            for k in rig.get_bone_count():
                var bind := rig.get_bone_global_rest(k).affine_inverse()
                var mat := rig.get_bone_global_pose(k)*bind
                if not mat.is_finite() or absf(mat.basis.determinant()-1.)>.002:
                    passed = false
                transforms.append([
                    [mat.basis.x.x,mat.basis.y.x,mat.basis.z.x,mat.origin.x],
                    [mat.basis.x.y,mat.basis.y.y,mat.basis.z.y,mat.origin.y],
                    [mat.basis.x.z,mat.basis.y.z,mat.basis.z.z,mat.origin.z]])
            frames.append({"clip":clip,"time":t,"transforms":transforms})
    var f := FileAccess.open(ProjectSettings.globalize_path("res://../logs/poses.json"),FileAccess.WRITE)
    if f==null:
        quit(1)
        return
    f.store_string(JSON.stringify({"names":names,"frames":frames}))
    f.close()
    print("POSES_SAMPLED ",frames.size()," finite=",passed)
    actor.free()
    quit(0 if passed else 1)

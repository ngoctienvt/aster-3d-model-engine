extends SceneTree
# Freeze the studio's own motions and authoring vocabulary. The web path reads
# this compact library without launching the editor or loading any Godot scene.
const Actor = preload("res://character/lyra.tscn")
const Slots = preload("res://character/slots.gd")
const Recipe = preload("res://agent/recipe.gd")
const Describe = preload("res://agent/describe.gd")
const Stature = preload("res://character/stature.gd")

func _initialize() -> void:
    run.call_deferred()

func motion(actor, key: String) -> Dictionary:
    var tracks := {"offset":[]}
    var rig: Skeleton3D = actor.rig
    var player: AnimationPlayer = actor.player
    player.play(key)
    player.pause()
    for j in rig.get_bone_count():
        tracks[rig.get_bone_name(j)] = []
    for frame in 48:
        player.seek(player.current_animation_length*frame/48.,true)
        rig.force_update_all_bone_transforms()
        var pos := rig.get_bone_pose_position(rig.find_bone("Hips"))
        tracks.offset.append([pos.x,pos.y,pos.z])
        for j in rig.get_bone_count():
            var q := rig.get_bone_pose_rotation(j).normalized()
            tracks[rig.get_bone_name(j)].append([q.x,q.y,q.z,q.w])
    for bone in tracks.keys():
        if bone!="offset" and tracks[bone].all(func(q):return q==[0.,0.,0.,1.]):
            tracks.erase(bone)
    return {"length":player.current_animation_length,"tracks":tracks}

func run() -> void:
    var actor=Actor.instantiate()
    root.add_child(actor)
    actor.set_process(false)
    if not Recipe.apply(actor,Recipe.resolve("--preset","base")):
        actor.free()
        quit(1)
        return
    var data:={"schema":1,"clips":{},"slots":Slots.OPTIONS,"colors":Describe.COLORS,
        "terms":Describe.LOADOUT,"remove":Describe.REMOVE,"subjects":Describe.SUBJECTS,
        "dimensions":Stature.KEYS,"child":Slots.CHILD_OPTIONS}
    for key in ["Idle","Walk","Salute"]:
        data.clips[key]=motion(actor,key)
    actor.free()
    var payload:=JSON.stringify(data).to_utf8_buffer().compress(FileAccess.COMPRESSION_GZIP)
    var file:=FileAccess.open("res://../forge/atelier-data.json.gz",FileAccess.WRITE)
    if not file or payload.is_empty() or not file.store_buffer(payload):
        push_error("Cannot write studio library")
        quit(1)
        return
    file.close()
    print("ATELIER_LIBRARY_OK clips=",data.clips.size()," slots=",data.slots.size()," bytes=",payload.size())
    quit(0)

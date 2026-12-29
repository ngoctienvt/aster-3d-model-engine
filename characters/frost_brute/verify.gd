extends SceneTree

func _initialize():
    var doc := GLTFDocument.new()
    var state := GLTFState.new()
    var file := OS.get_cmdline_user_args()[0]
    if doc.append_from_file(file, state) != OK:
        quit(1)
        return
    var model := doc.generate_scene(state)
    root.add_child(model)
    var player := model.find_child("*", true, false)
    var players := model.find_children("*", "AnimationPlayer", true, false)
    var armor := model.find_children("armor_*", "MeshInstance3D", true, false)
    var clips := []
    if players.size() == 1:
        player = players[0]
        for clip in player.get_animation_list():
            player.play(clip)
            player.advance(0.1)
            clips.append(clip)
    print("GLB ", Engine.get_version_info().string, " armor=",armor.size()," clips=",clips)
    model.queue_free()
    quit(0 if armor.size()==10 and clips.size()==13 else 1)


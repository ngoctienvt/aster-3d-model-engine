extends SceneTree
func _initialize():
    seed(71)
    take.call_deferred()
func take():
    change_scene_to_file('res://main.tscn')
    await scene_changed
    for frame in range(25): await process_frame
    var cam = root.get_camera_3d()
    var center = cam.get_parent().global_position
    var args = OS.get_cmdline_user_args()
    var jobs = JSON.parse_string(FileAccess.get_file_as_string(args[1]+'/jobs.json'))
    var keys = jobs.filter(func(entry): return entry[0] + '.glb' == entry[1] and not entry[0].begins_with('old_'))
    cam.size = 23
    for index in range(keys.size()):
        var job = keys[index]
        var doc = GLTFDocument.new()
        var state = GLTFState.new()
        if doc.append_from_file(args[0]+'/'+job[1],state) != OK:
            quit(2)
            return
        var model = doc.generate_scene(state)
        current_scene.add_child(model)
        for part in model.find_children('*','MeshInstance3D',true,false): part.visible = job[2] == "" or part.name == job[2]
        model.global_position = center + Vector3((index%5-2)*3.45,.04,(floor(index/5.0)-1)*4.0).rotated(Vector3.UP,PI/4)
    for frame in range(24): await RenderingServer.frame_post_draw
    root.get_texture().get_image().save_png(args[1]+'/game.png')
    quit()

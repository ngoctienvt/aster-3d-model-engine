extends SceneTree

func _initialize():
    run.call_deferred()

func run():
    var args = OS.get_cmdline_user_args()
    change_scene_to_file("res://main.tscn")
    for frame in 24:
        await process_frame
    var actors = current_scene.find_children("Actor*", "Node3D", true, false).filter(func(node): return node.has_node("Rig"))
    var camera = root.get_camera_3d()
    if actors.size()<3 or not camera:
        quit(2)
        return
    current_scene.process_mode = Node.PROCESS_MODE_DISABLED
    var center = actors[0].global_position
    var right = Vector3(1,0,-1).normalized()
    var down = Vector3(1,0,1).normalized()
    var entries = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
    for original in actors: original.hide()
    for entry in entries:
        if not entry.file.ends_with(".scn"): continue
        var actor = load("res://assets/cultivation-together/"+entry.file).instantiate()
        actors[0].get_parent().add_child(actor)
        actor.global_position = center + right*entry.x*1.5 + down*entry.z*1.5
        actor.rotation_degrees.y = 180
        print("CAST ",entry.group)
    camera.keep_aspect = Camera3D.KEEP_WIDTH
    camera.global_rotation_degrees = Vector3(-45,45,0)
    camera.size = 48.
    camera.global_position = center + camera.global_basis.z*48.
    for frame in 5: await RenderingServer.frame_post_draw
    quit(root.get_texture().get_image().save_png(args[1]))

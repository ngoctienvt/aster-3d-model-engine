extends SceneTree

func _initialize():
    seed(71)
    capture.call_deferred()

func capture():
    var args = OS.get_cmdline_user_args()
    var jobs = JSON.parse_string(FileAccess.get_file_as_string(args[0] + "/game-jobs.json"))
    change_scene_to_file("res://main.tscn")
    await scene_changed
    for frame in range(30): await process_frame
    var camera = root.get_camera_3d()
    var center = camera.get_parent().global_position
    var group = Node3D.new()
    current_scene.add_child(group)
    for page in jobs:
        for previous in group.get_children(): previous.free()
        for entry in page.models:
            var document = GLTFDocument.new()
            var state = GLTFState.new()
            if document.append_from_file(args[0] + "/studio/assets/cultivation-together/" + entry.file, state) != OK:
                quit(2)
                return
            var model = document.generate_scene(state)
            group.add_child(model)
            for part in model.get_children():
                if part.name == "pillar_broken" or (entry.parts and part.name not in entry.parts.split("+")):
                    part.visible = false
            model.global_position = center + Vector3(entry.across, .065, entry.depth).rotated(Vector3.UP, PI/4)
        camera.get_parent().rotation_degrees = Vector3(-45, 45, 0)
        camera.size = 48.0
        for frame in range(12): await RenderingServer.frame_post_draw
        print(page.name, " size=", camera.size, " models=", group.get_child_count())
        if root.get_texture().get_image().save_png(args[0] + "/" + page.name + ".png") != OK:
            quit(3)
            return
    quit()

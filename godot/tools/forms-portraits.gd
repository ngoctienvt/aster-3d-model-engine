extends SceneTree

func _initialize():
    run.call_deferred()

func run():
    var args = OS.get_cmdline_user_args()
    var entries = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
    var camera = Camera3D.new()
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.size = 2.14
    root.add_child(camera)
    camera.rotation_degrees = Vector3(-45,225,0)
    camera.position = Vector3.UP*.91+camera.basis.z*8
    var env = Environment.new()
    env.background_mode = Environment.BG_COLOR
    env.background_color = Color("d9dfcd")
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color("e1e8f1")
    env.ambient_light_energy = .55
    camera.environment = env
    var light = DirectionalLight3D.new()
    light.rotation_degrees = Vector3(-55,200,0)
    root.add_child(light)
    for entry in entries:
        if not entry.file.ends_with(".scn"): continue
        var actor = load("res://assets/cultivation-together/"+entry.file).instantiate()
        root.add_child(actor)
        await RenderingServer.frame_post_draw
        await RenderingServer.frame_post_draw
        if root.get_texture().get_image().save_png(args[1].path_join(entry.group+".png"))!=OK:
            quit(1)
            return
        actor.free()
    quit()

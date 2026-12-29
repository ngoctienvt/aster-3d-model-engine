extends SceneTree

func _initialize():
    run.call_deferred()

func run():
    var folder = OS.get_cmdline_user_args()[0]
    var world = load("res://main.tscn").instantiate()
    root.add_child(world)
    current_scene = world
    for frame in 15: await RenderingServer.frame_post_draw
    var pivot = world.get_node("CameraPivot")
    var camera = pivot.get_node("Camera3D")
    var hud_layers = world.find_children("*", "CanvasLayer", true, false).filter(func(layer): return layer.visible)
    for layer in hud_layers: layer.hide()
    var delivery = folder + "/../deliver/S88/env/"
    var weather_script = load(delivery + "weather.gd")
    for period in ["day", "dusk", "night"]:
        for kind in ["clear", "rain", "heat", "cold"]:
            var scene = load(delivery + period + "_" + kind + ".tscn").instantiate()
            scene.set_script(weather_script)
            scene.play()
            scene.play()
            assert(scene.has_node("RainStreaks") == (kind == "rain"))
            scene.restore()
            assert(not scene.has_node("RainStreaks"))
            print("PRESET ", scene.name, " OK")
            scene.free()
    for child in world.get_children():
        if child.has_node("Sky") and child.has_node("Sun"): child.free()
    var lamps = []
    for child in world.get_children():
        if child is Node3D and child.has_node("roof"): lamps.append(child.global_position + Vector3.UP * 2)
    print("LAMPS ", lamps.size(), " PIVOT ", pivot.position)
    var stats = {}
    for key in ["day_clear", "night_clear", "dusk_rain", "night_rain", "day_rain", "battle"]:
        if key == "battle":
            if not world.has_method("ToggleCourt"): continue
            world.call("ToggleCourt")
        var preset = "day_rain" if key == "battle" else key
        var sky = load(delivery + preset + ".tscn").instantiate()
        sky.set_script(weather_script)
        world.add_child(sky)
        var sun = sky.get_node("Sun")
        sun.light_color = sun.light_color.lerp(Color.WHITE, .65) * Color("efffe9").lerp(Color.WHITE, .7)
        sun.light_energy *= .68
        var env = sky.get_node("Sky").environment.duplicate()
        sky.get_node("Sky").environment = env
        env.ambient_light_energy *= .78
        sky.play({"lanterns":lamps})
        for zoom in ([32] if key in ["battle", "night_rain", "dusk_rain"] else [12,32,64]):
            camera.size = zoom * 1.5
            pivot.rotation_degrees = Vector3(-45,45,0)
            for frame in 8: await RenderingServer.frame_post_draw
            var start = Time.get_ticks_usec()
            for frame in 36: await RenderingServer.frame_post_draw
            var tag = key + str(zoom)
            stats[tag] = snappedf(36000000.0 / (Time.get_ticks_usec()-start), .1)
            print(tag, " FPS ", stats[tag], " camera ", camera.size, " density ", env.fog_density)
            root.get_texture().get_image().save_png(folder + "/" + tag + ".png")
            if zoom == 32 and preset.ends_with("_rain"):
                assert(sky.has_node("RainStreaks"))
                for frame in 4: await RenderingServer.frame_post_draw
                root.get_texture().get_image().save_png(folder + "/motion-" + tag + ".png")
            if zoom == 32 and key == "day_rain":
                for layer in hud_layers: layer.show()
                for resolution in [Vector2i(1280,720), Vector2i(1920,1080), Vector2i(2560,1080)]:
                    root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
                    root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_IGNORE
                    root.content_scale_size = resolution
                    for frame in 12: await RenderingServer.frame_post_draw
                    var capture = root.get_texture().get_image()
                    print("HUD ", capture.get_size(), " layers ", hud_layers.size())
                    capture.save_png(OS.get_cmdline_user_args()[1] + "/final-%dx%d.png" % [resolution.x, resolution.y])
                root.content_scale_mode = Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
                root.content_scale_size = Vector2i(1920,1080)
                for layer in hud_layers: layer.hide()
            if zoom == 32 and key == "day_clear":
                for angle in [135,225,315]:
                    pivot.rotation_degrees = Vector3(-45,angle,0)
                    for frame in 5: await RenderingServer.frame_post_draw
                    root.get_texture().get_image().save_png(folder + "/angle" + str(angle) + ".png")
        sky.free()
    var report = FileAccess.open(folder + "/fps.json", FileAccess.WRITE)
    report.store_string(JSON.stringify(stats))
    report.close()
    quit()

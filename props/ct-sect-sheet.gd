extends SceneTree

func _initialize() -> void:
    capture.call_deferred()

func capture() -> void:
    var folder := OS.get_cmdline_user_args()[0]
    var world = load("res://main.tscn").instantiate()
    root.add_child(world)
    current_scene = world
    for frame in 24: await RenderingServer.frame_post_draw
    var pivot = world.get_node("CameraPivot")
    var camera = pivot.get_node("Camera3D")
    var center: Vector3 = pivot.position
    var lamps := []
    var plane: MeshInstance3D
    for layer in world.find_children("*", "CanvasLayer", true, false): layer.hide()
    for child in world.get_children():
        if child.has_node("Sky") and child.has_node("Sun"):
            for lamp in child.get_node("Lamps").get_children(): lamps.append(lamp.position)
            child.free()
        elif child is MeshInstance3D and child.mesh is PlaneMesh and child.visible:
            if child.material_override is ShaderMaterial and child.material_override.shader.resource_path.ends_with("ground.gdshader"): plane = child
        elif child is Node3D and child.has_node("roof"): lamps.append(child.global_position + Vector3.UP * 2)
    print("SECT ", center, " plane ", plane, " lamps ", lamps.size(), " camera ", camera.size)
    if not plane:
        quit(1)
        return
    print("GROUND ", plane.position, " size ", plane.mesh.size)
    var cells: Image = plane.material_override.get_shader_parameter("cells").get_image()
    var samples := {"ct_wheat_crop":"ripe", "ct_herb_crop":"ripe", "ct_tree_persimmon":"a", "ct_iron_ore":"b"}
    var plots := 0
    for asset in samples:
        var source = load("res://assets/cultivation-together/" + asset + ".glb").instantiate()
        var specimen = source.get_node(samples[asset])
        if asset in ["ct_wheat_crop", "ct_herb_crop"]:
            for row in cells.get_height():
                for column in cells.get_width():
                    if roundi(cells.get_pixel(column, row).r * 255) != 4: continue
                    var point := Vector3(column * 1.5, 0, row * 1.5)
                    if point.distance_to(center) > 15: continue
                    if (asset == "ct_wheat_crop") != (column % 3 != 0): continue
                    var crop = specimen.duplicate()
                    world.add_child(crop)
                    crop.position = point
                    plots += 1
        else:
            var sample = specimen.duplicate()
            world.add_child(sample)
            sample.position = center + (Vector3(-7.5,0,1.5) if asset == "ct_tree_persimmon" else Vector3(-9,0,-1.5))
        source.free()
    print("REVIEW ripe plots ", plots)
    var sheet: Image
    var tile := 0
    paused = true
    for key in ["day_clear", "wide", "day_rain", "night_clear"]:
        var preset = "day_clear" if key == "wide" else key
        var sky = load("res://assets/cultivation-together/env/" + preset + ".tscn").instantiate()
        world.add_child(sky)
        var sun = sky.get_node("Sun")
        sun.light_color = sun.light_color.lerp(Color.WHITE, .65) * Color("efffe9").lerp(Color.WHITE, .7)
        sun.light_energy *= .68
        var environment = sky.get_node("Sky").environment.duplicate()
        sky.get_node("Sky").environment = environment
        environment.ambient_light_energy *= .78
        sky.play({"lanterns":lamps})
        camera.size = 96 if key == "wide" else 48
        pivot.rotation_degrees = Vector3(-45,45,0)
        pivot.position = center
        if key == "wide": pivot.position = plane.position - Vector3(1,0,1) * maxf(0, plane.mesh.size.x*.5-43)
        for frame in 12: await RenderingServer.frame_post_draw
        print("FRAME ", key, " border ", sky.has_node("QingluBorder"), " zoom ", camera.size/1.5, " pivot ", pivot.position, " fog ", environment.fog_density)
        var image := root.get_texture().get_image()
        if key == "day_rain":
            for frame in 6: await RenderingServer.frame_post_draw
            print("RAIN MOVES ", image.get_data() != root.get_texture().get_image().get_data())
        if image.save_png(folder + "/" + key + ".png") != OK:
            quit(2)
            return
        if tile == 0: sheet = Image.create_empty(image.get_width()*2, image.get_height()*2, false, image.get_format())
        sheet.blit_rect(image, Rect2i(Vector2i.ZERO, image.get_size()), Vector2i(tile%2, tile>>1)*image.get_size())
        tile += 1
        sky.free()
    if sheet.save_png(folder + "/D4-sect-sheet.png") != OK:
        quit(3)
        return
    paused = false
    quit()

extends SceneTree

const BASE := "res://assets/cultivation-together/characters/disciple_herbalist/"
var failed := false

func _initialize() -> void:
    run.call_deferred()

func check(ok: bool, label: String) -> void:
    if not ok:
        push_error(label)
        failed = true

func run() -> void:
    var camera := Camera3D.new()
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.keep_aspect = Camera3D.KEEP_WIDTH
    camera.environment = Environment.new()
    camera.environment.background_mode = Environment.BG_COLOR
    camera.environment.background_color = Color("d4bd8b")
    camera.environment.tonemap_exposure = .62
    camera.environment.tonemap_mode = Environment.TONE_MAPPER_REINHARDT
    camera.environment.tonemap_white = 2.0
    root.add_child(camera)
    var sun := DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-48,-35,0)
    sun.light_energy = 1.4
    root.add_child(sun)
    var shared: AnimationLibrary
    var measurements := {}
    for level in ["near", "far"]:
        var args := OS.get_cmdline_user_args()
        var folder := BASE
        if args.size() > 2 and args[2].is_valid_identifier():
            folder = BASE.trim_suffix("disciple_herbalist/").path_join(args[2]) + "/"
        var actor = load(folder + level + ".scn").instantiate()
        var base_dye: String = actor.phong_color.to_html(false)
        root.add_child(actor)
        var rig: Skeleton3D = actor.get_node("Rig")
        var player: AnimationPlayer = actor.get_node("Motion")
        var total := 0
        var bounds := AABB()
        var initialized := false
        var invalid := 0
        var empty_faces := 0
        var head_top := 0.0
        rig.reset_bone_poses()
        rig.force_update_all_bone_transforms()
        for part in rig.get_children():
            var baked: ArrayMesh = part.bake_mesh_from_current_skeleton_pose() if DisplayServer.get_name() != "headless" else null
            for surface in part.mesh.get_surface_count():
                total += part.mesh.surface_get_array_index_len(surface)/3
                if not baked:
                    continue
                var arrays := baked.surface_get_arrays(surface)
                var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
                var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
                for point in points:
                    if not point.is_finite():
                        invalid += 1
                        continue
                    var position: Vector3 = part.global_transform * point
                    if part.get_surface_override_material(surface).resource_name == "ink-face":
                        head_top = maxf(head_top,position.y)
                    bounds = bounds.expand(position) if initialized else AABB(position,Vector3.ZERO)
                    initialized = true
                for start in range(0,indices.size(),3):
                    var first := points[indices[start]]
                    if (points[indices[start+1]]-first).cross(points[indices[start+2]]-first).length_squared() == 0.0:
                        empty_faces += 1
        var issues := []
        if invalid or empty_faces:
            issues.append("invalid geometry")
        if absf(head_top-bounds.position.y-1.65) > .005 or absf(bounds.position.y) > .002:
            issues.append("height or ground outside tolerance")
        measurements[level] = {"triangles":total,"height_m":bounds.size.y,"ground_y_m":bounds.position.y,"footprint_xz_m":[bounds.size.x,bounds.size.z],"nonfinite":invalid,"zero_area":empty_faces,"issues":issues}
        if initialized:
            measurements[level]["head_height_m"] = head_top-bounds.position.y
            print(measurements[level])
            check(issues.is_empty(),level+" geometry")
        else:
            check(DisplayServer.get_name() == "headless","missing baked mesh")
        print(level, " triangles=", total, " bones=", rig.get_bone_count())
        check(actor.lod == level and rig.get_bone_count() == 80 and total > 0 and total <= (8000 if level == "near" else 2000),level)
        if shared:
            check(shared == player.get_animation_library(""),"library")
        shared = player.get_animation_library("")
        for clip in ["Walk", "Idle"]:
            player.play(clip)
            player.pause()
            player.seek(0., true)
            var poses := []
            for bone in rig.get_bone_count():
                poses.append(rig.get_bone_pose(bone))
            player.seek(.4 * player.current_animation_length, true)
            var changed := 0
            for bone in poses.size():
                if not poses[bone].is_equal_approx(rig.get_bone_pose(bone)):
                    changed += 1
            print(clip, " changed=", changed)
            check(changed > 0, clip)
        if DisplayServer.get_name() != "headless":
            var previous: Image
            for index in 11:
                var dye: String = ["277568", "426593", "ae562e"][index] if index < 3 else base_dye
                actor.phong_color = Color(dye)
                camera.size = 6.8 if index < 3 else 48.
                camera.rotation_degrees = Vector3(0,25,0) if index < 3 else Vector3(-45,45*(index-3),0)
                camera.position = Vector3.UP*.86 + camera.basis.z*48.
                await RenderingServer.frame_post_draw
                await RenderingServer.frame_post_draw
                var image := root.get_texture().get_image()
                if index < 3 and previous:
                    check(previous.get_data() != image.get_data(), dye)
                previous = image
                var width := 580 if index < 3 else 112
                var crop := image.get_region(Rect2i((image.get_width()-width)/2,(image.get_height()-width)/2,width,width))
                check(crop.save_png(OS.get_cmdline_user_args()[0].path_join(level+str(index)+".png")) == OK, "capture")
        if level == "far" and DisplayServer.get_name() != "headless" and OS.get_cmdline_user_args().size() > 1 and not args[1].is_empty():
            var locations := [-5.0, 0.0, 5.0]
            var names := ["ct_well", "ct_stove", "ct_store"]
            for index in names.size():
                var document := GLTFDocument.new()
                var state := GLTFState.new()
                var path := OS.get_cmdline_user_args()[1].path_join(names[index]+".glb")
                if document.append_from_file(path,state) != OK:
                    push_error(path)
                    quit(1)
                    return
                var house := document.generate_scene(state) as Node3D
                root.add_child(house)
                house.position.x = locations[index]
            actor.position = Vector3(-1.7,0,2.4)
            camera.size = 17.0
            camera.rotation_degrees = Vector3(-40,16,0)
            camera.position = Vector3.UP + camera.basis.z*48.
            await RenderingServer.frame_post_draw
            await RenderingServer.frame_post_draw
            check(root.get_texture().get_image().save_png(OS.get_cmdline_user_args()[0].path_join("houses.png")) == OK,"houses")
        actor.free()
    if OS.get_cmdline_user_args().size() > 0 and DisplayServer.get_name() != "headless":
        var report := FileAccess.open(OS.get_cmdline_user_args()[0].path_join("report.json"),FileAccess.WRITE)
        report.store_string(JSON.stringify(measurements,"  "))
    quit(1 if failed else 0)

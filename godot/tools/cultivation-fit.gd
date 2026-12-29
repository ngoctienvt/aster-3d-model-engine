extends SceneTree
const BASE := "res://assets/cultivation-together/characters/"
const Kit = preload("cultivation-kit.gd")
const JOBS = ["herbalist","swordsman","smith","carpenter","healer","scholar"]
const WEAR = ["wear_warm_coat","wear_armor"]
func _initialize(): run.call_deferred()

func build(id):
    var data = JSON.parse_string(FileAccess.get_file_as_string("res://"+id+".json"))
    var part := MeshInstance3D.new()
    part.name = id
    var mesh := ArrayMesh.new()
    for dye in [false,true]:
        var surface := SurfaceTool.new()
        surface.begin(Mesh.PRIMITIVE_TRIANGLES)
        var mat := StandardMaterial3D.new()
        mat.vertex_color_use_as_albedo = true
        mat.roughness = .9
        mat.resource_name = "phong_mask" if dye else "shell"
        surface.set_material(mat)
        for idx in data[0].size():
            var index = idx + [0,1,-1][idx%3]
            var point = data[0][index]
            var normal = data[1][index]
            var color = data[2][index]
            var tint := Color(color[0],color[1],color[2])
            if (tint.linear_to_srgb().to_html(false)=="288477") != dye: continue
            surface.set_color(Color.WHITE if dye else tint)
            surface.set_normal(Vector3(normal[0],normal[1],normal[2]))
            surface.set_uv(Vector2(data[3][index][0],data[3][index][1]))
            var chest := clampf((point[1]-1.025)/.16,0,1)
            surface.set_bones(PackedInt32Array([2,3,0,0]))
            surface.set_weights(PackedFloat32Array([1.-chest,chest,0,0]))
            surface.add_vertex(Vector3(point[0],point[1],point[2]))
        surface.index()
        surface.commit(mesh)
    part.mesh = mesh
    var scene := PackedScene.new()
    assert(scene.pack(part)==OK)
    DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(BASE+id))
    assert(ResourceSaver.save(scene,BASE+id+"/wear.scn")==OK)
    part.free()

func run():
    var output = OS.get_cmdline_user_args()[0]
    var camera := Camera3D.new()
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.keep_aspect = Camera3D.KEEP_WIDTH
    camera.size = 11.4
    camera.environment = Environment.new()
    camera.environment.background_mode = Environment.BG_COLOR
    camera.environment.background_color = Color("d4bd8b")
    camera.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    camera.environment.ambient_light_energy = .55
    root.add_child(camera)
    var sun := DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-55,-35,0)
    root.add_child(sun)
    var items := []
    for group in ["hand_weapons","hand_tools","carry_goods"]:
        var doc := GLTFDocument.new()
        var state := GLTFState.new()
        assert(doc.append_from_file(BASE+group+".glb",state)==OK)
        var model = doc.generate_scene(state)
        for child in model.get_children():
            model.remove_child(child)
            items.append(child)
        model.free()
    print("items ",items)
    var actors := []
    for id in WEAR:
        build(id)
        for job in JOBS:
            for level in ["near","far"]:
                var actor = load(BASE+"disciple_"+job+"/"+level+".scn").instantiate()
                root.add_child(actor)
                var layer = load(BASE+id+"/wear.scn").instantiate()
                Kit.dress(actor,layer)
                var motion = actor.get_node("Motion")
                for clip in ["Idle","Walk","Slash"]:
                    motion.play(clip)
                    motion.pause()
                    for step in 12:
                        motion.seek(motion.current_animation_length*step/12.,true)
                        actor.get_node("Rig").force_update_all_bone_transforms()
                        var baked = layer.bake_mesh_from_current_skeleton_pose()
                        assert(baked and baked.get_aabb().size.y>.25 and baked.get_aabb().is_finite())
                motion.play("Idle")
                motion.pause()
                motion.seek(.3,true)
                if level=="far":
                    actor.hide()
                    actor.queue_free()
                else: actors.append(actor)
    for idx in items.size():
        for actor in actors:
            var mount = Kit.attach(actor,items[idx].duplicate(),Kit.POINTS.keys()[idx%5] if idx>=14 else ("hand_r" if idx%2==0 else "hand_l"))
            assert(mount.bone_idx>=0)
            mount.free()
    var skin = actors[0].get_node("Rig").get_child(0).skin
    print("bind ",skin.get_bind_bone(2)," ",skin.get_bind_bone(3))
    print("checked 864 wear poses; sockets ",Kit.POINTS.keys())
    for idx in actors.size():
        var actor = actors[idx]
        actor.position = Vector3((idx%6-2.5)*1.65,1.24 if idx<6 else -1.24,0)
    for idx in items.size():
        var piece = items[idx]
        root.add_child(piece)
        piece.hide()
        piece.position=Vector3((idx%8-3.5)*1.36,1.72-floor(idx/8.)*1.8,0)-piece.get_aabb().get_center()
    for angle in [45,135,225,315,0]:
        camera.rotation_degrees.x = -45 if angle else -7
        for mode in ["wear","items"]:
            for actor in actors:
                actor.visible = mode=="wear"
                actor.rotation_degrees.y = -angle
            for piece in items:
                piece.visible = mode=="items"
                piece.rotation_degrees.y = -angle
            camera.position = Vector3.UP*(.86 if mode=="wear" else 0.)+camera.basis.z*40.
            await RenderingServer.frame_post_draw
            await RenderingServer.frame_post_draw
            root.get_texture().get_image().save_png(output.path_join(mode+str(angle)+".png"))
    quit()


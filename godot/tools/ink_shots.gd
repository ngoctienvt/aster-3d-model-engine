extends SceneTree
# Contact sheet of a preset on paper: --script res://tools/ink_shots.gd -- out.png [preset=ink] [clip=Idle] [at=.17] [views=full|face|all] [blink] [weapon=jian]
const Slots = preload("res://character/slots.gd")
const InkRecipe = preload("res://character/ink_recipe.gd")
const FULL := [[0.,Vector3(0,.86,6.4),18.5],[38.,Vector3(0,.86,6.4),18.5],[90.,Vector3(0,.86,6.4),18.5],[180.,Vector3(0,.86,6.4),18.5]]
const FACE := [[0.,Vector3(0,1.47,2.6),14.],[35.,Vector3(0,1.47,2.6),14.],[90.,Vector3(0,1.47,2.6),14.],[180.,Vector3(0,1.42,2.6),16.]]

func _initialize() -> void:
    run.call_deferred()

func run() -> void:
    var opt := {"preset":"ink","clip":"Idle","at":".17","views":"full","weapon":"","back":"","cranium":"","recipe":""}
    var args := OS.get_cmdline_user_args()
    for a in args:
        if "=" in a:
            opt[a.get_slice("=",0)] = a.get_slice("=",1)
    var env := WorldEnvironment.new()
    env.environment = Environment.new()
    env.environment.background_mode = Environment.BG_COLOR
    env.environment.background_color = Color("faf8ef")
    root.add_child(env)
    var sun := DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-42,-38,0)
    sun.light_color = Color("fff3e2")
    sun.shadow_enabled = true
    sun.directional_shadow_max_distance = 12.
    root.add_child(sun)
    root.msaa_3d = Viewport.MSAA_4X
    root.anisotropic_filtering_level = Viewport.ANISOTROPY_16X
    var hero = load("res://character/lyra.tscn").instantiate()
    root.add_child(hero)
    await process_frame
    if opt.recipe != "":
        var rdata := InkRecipe.load_json(opt.recipe)
        if rdata.is_empty() or not InkRecipe.apply(hero, rdata, opt.weapon != ""):
            push_error("Recipe failed: " + opt.recipe)
            quit(1)
            return
        # Apply recipe hair/cloth vertex recoloring to preview meshes (preserving blend shapes).
        for slot in hero.worn:
            var part: MeshInstance3D = hero.worn[slot]
            var orig: ArrayMesh = part.mesh
            var new_mesh := ArrayMesh.new()
            var bs_count := orig.get_blend_shape_count()
            new_mesh.blend_shape_mode = orig.blend_shape_mode
            for b in bs_count:
                new_mesh.add_blend_shape(orig.get_blend_shape_name(b))
            var copied := false
            for s in orig.get_surface_count():
                var mat := part.get_surface_override_material(s)
                var label := mat.resource_name if mat != null else ""
                var arr := orig.surface_get_arrays(s)
                if label in ["ink-hair", "ink-cloth"]:
                    arr = InkRecipe.recolor_arrays(label, arr, rdata)
                    copied = true
                if bs_count > 0:
                    new_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, orig.surface_get_blend_shape_arrays(s))
                else:
                    new_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
                new_mesh.surface_set_name(s, orig.surface_get_name(s))
            if copied:
                var vals := []
                for b in bs_count:
                    vals.append(part.get_blend_shape_value(b))
                part.mesh = new_mesh
                for b in bs_count:
                    part.set_blend_shape_value(b, vals[b])
                for s in part.mesh.get_surface_count():
                    part.set_surface_override_material(s, hero.material_for(part.mesh.surface_get_name(s)))
    else:
        var shape: Dictionary = Slots.profile(opt.preset)
        if opt.cranium!="":
            shape["Cranium"] = float(opt.cranium)
        if not hero.fit(shape) or not hero.dress(Slots.outfit(opt.preset)) or not hero.set_dyes(Slots.palette(opt.preset)):
            push_error("Preset failed")
            quit(1)
            return
    if opt.weapon!="":
        hero.equip("weapon",opt.weapon)
    if opt.back!="":
        hero.equip("back",opt.back)
    hero.set_process(false)
    hero.player.play(opt.clip)
    hero.player.pause()
    var cam := Camera3D.new()
    root.add_child(cam)
    cam.current = true
    var views: Array = FULL if opt.views=="full" else (FACE if opt.views=="face" else FULL+FACE)
    if opt.views=="game":   # Camera of ImmortalCultivation: pitch 55, distance 36, 35 degree lens, clear background.
        root.transparent_bg = true
        env.environment.background_mode = Environment.BG_CLEAR_COLOR
        hero.rotation.y = .5
        cam.fov = 35.
        cam.position = Vector3(0,.9,0)+Vector3(0,sin(deg_to_rad(55.)),cos(deg_to_rad(55.)))*float(opt.get("distance","36"))
        cam.look_at(Vector3(0,.9,0))
        hero.player.seek(.4,true)
        for frame in 4:
            await RenderingServer.frame_post_draw
        root.get_texture().get_image().save_png(args[0])
        print("SHEET_OK ",args[0])
        quit()
        return
    if opt.views=="motion":
        views = []
        for i in 8:
            views.append([25. if i<4 else 115.,Vector3(0,.86,6.4),20.])
    var size := root.size
    var sheet := Image.create(size.x*mini(4,views.size()),size.y*ceili(views.size()/4.),false,Image.FORMAT_RGB8)
    for i in views.size():
        var view: Array = views[i]
        hero.rotation.y = deg_to_rad(view[0])
        cam.position = view[1]
        cam.fov = view[2]
        hero.blink(1. if "blink" in args else (.5 if "half" in args else 0.))
        var at := (i%4+.5)/4. if opt.views=="motion" else float(opt.at)
        hero.player.seek(hero.player.current_animation_length*at,true)
        for frame in 3:
            await RenderingServer.frame_post_draw
        var img := root.get_texture().get_image()
        img.convert(Image.FORMAT_RGB8)
        sheet.blit_rect(img,Rect2i(Vector2i.ZERO,size),Vector2i(i%4*size.x,int(i/4.)*size.y))
    sheet.save_png(args[0])
    print("SHEET_OK ",args[0])
    quit()

extends SceneTree
# A normal game viewport, with no Stage, manual light setter or framing helpers.
const Recipe = preload("res://agent/recipe.gd")
const Hero = preload("res://character/lyra.tscn")
var actor = Hero.instantiate()
var sun := DirectionalLight3D.new()
var camera := Camera3D.new()
var out := ProjectSettings.globalize_path("res://../results/anime-studio").simplify_path()
var baseline := false
var failures := 0
var checks := 0
var snapshots := {}
var gpu := false

func _initialize() -> void:
    run.call_deferred()

func expect(ok: bool, label: String) -> void:
    checks+=1
    if not ok:
        failures+=1
        push_error(label)

func settle() -> void:
    for i in 3:
        if gpu:
            await RenderingServer.frame_post_draw
        else:
            await process_frame

func save_view(label: String) -> void:
    await settle()
    if gpu:
        var image:=root.get_texture().get_image()
        expect(image.save_png(out.path_join(label+".png"))==OK,"save "+label)

func set_angle(degrees: float) -> void:
    var a := deg_to_rad(degrees)
    var target := Vector3(sin(a),.36,cos(a)).normalized()
    sun.look_at(sun.global_position-target,Vector3.UP)
    var label := "sun"+str(int(degrees))
    await save_view(label)
    var result: Vector3=actor.materials["anime-skin"].get_shader_parameter("sunshine")
    snapshots[label]={"light":str(target),"shader":str(result),"tracked":target.is_equal_approx(result)}
    if not baseline:
        for layer in ["anime-skin","anime-eye","anime-hair","skin","cloth"]:
            var actual: Vector3 = actor.materials[layer].get_shader_parameter("sunshine")
            expect(actual.is_equal_approx(target),"direction "+layer+" "+label)

func check_binding() -> void:
    var alternate:=DirectionalLight3D.new()
    root.add_child(alternate)
    alternate.light_energy=.23
    alternate.rotation_degrees.y=-60.
    alternate.add_to_group("aster_key_light")
    await settle()
    var mat: ShaderMaterial=actor.materials["anime-skin"]
    expect(mat.get_shader_parameter("sunshine").is_equal_approx(alternate.global_basis.z),"main group")
    expect(actor.follow_key_light(sun),"assign direct light")
    await settle()
    expect(mat.get_shader_parameter("sunshine").is_equal_approx(sun.global_basis.z),"direct override")
    actor.set_key_light(Vector3.RIGHT)
    sun.rotate_y(.56)
    await settle()
    expect(mat.get_shader_parameter("sunshine")==Vector3.RIGHT,"manual override")
    actor.set_key_light(Vector3.ZERO)
    expect(mat.get_shader_parameter("sunshine")==Vector3.RIGHT,"null direction ignored")
    expect(actor.follow_key_light(),"automatic mode")
    alternate.visible=false
    await settle()
    expect(mat.get_shader_parameter("sunshine").is_equal_approx(sun.global_basis.z),"hide light")
    alternate.free()
    sun.visible=false
    await settle()
    expect(mat.get_shader_parameter("sunshine")==actor.AnimeLight.DEFAULT,"default when dark")
    sun.visible=true
    await settle()
    expect(mat.get_shader_parameter("sunshine").is_equal_approx(sun.global_basis.z),"sun recovered")
    expect(actor.equip("head","mei") and actor.equip("hair","buns"),"legacy load")
    expect(not actor.has_node("AnimeLight"),"release tracker on legacy actor")
    expect(actor.materials["cloth"].get_shader_parameter("anime_style")==false,"restore traditional shading")
    expect(not actor.follow_key_light(sun),"legacy light interface")
    expect(Recipe.apply(actor,Recipe.resolve("--preset","anime-yen")),"return to anime")
    await settle()
    expect(mat.get_shader_parameter("sunshine").is_equal_approx(sun.global_basis.z),"recreate")

func run() -> void:
    baseline="baseline" in OS.get_cmdline_user_args()
    gpu=DisplayServer.get_name()!="headless"
    out=out.path_join("light-before" if baseline else "light-after")
    if DirAccess.make_dir_recursive_absolute(out)!=OK:
        quit(2)
        return
    root.add_child(sun)
    root.add_child(actor)
    root.add_child(camera)
    camera.current=true
    camera.fov=24.
    camera.position=Vector3(.016,1.505,.755)
    camera.look_at(Vector3(0,1.51,.013))
    if not Recipe.apply(actor,Recipe.resolve("--preset","anime")):
        push_error("Missing Anime fixture")
        quit(2)
        return
    actor.set_process(false)
    actor.player.play("Idle")
    actor.player.pause()
    actor.player.seek(.36,true)
    for angle in [-85.,0.,85.,152.]:
        await set_angle(angle)
    sun.look_at(Vector3(.48,-.64,-.58),Vector3.UP)
    for i in 3:
        camera.position=Vector3(.18,[1.39,1.05,1.05][i],[1.56,4.42,7.1][i])
        camera.look_at(Vector3(0,[1.323,.876,.876][i],.0))
        await save_view("distance"+str(i))
    if not baseline:
        expect(actor.materials["cloth"].get_shader_parameter("anime_style")==true,"toon outfit")
        if gpu:
            var edges:=preload("res://character/anime-post.tscn").instantiate()
            camera.add_child(edges)
            for i in 2:
                camera.position=Vector3(.18,[1.39,1.05][i],[1.56,4.42][i])
                camera.look_at(Vector3(0,[1.323,.876][i],.0))
                await save_view("post"+str(i))
            edges.free()
        await check_binding()
    var report:=FileAccess.open(out.path_join("report.json" if gpu else "headless.json"),FileAccess.WRITE)
    if not report:
        quit(2)
        return
    report.store_string(JSON.stringify({"lights":snapshots,"failures":failures,"checks":checks,"gpu":gpu},"  "))
    report.close()
    print("ANIME_LIGHT_TEST tracked=",snapshots.values().filter(func(m):return m.tracked).size(),"/4 checked=",checks," failed=",failures)
    actor.free()
    camera.free()
    sun.free()
    quit(1 if failures else 0)

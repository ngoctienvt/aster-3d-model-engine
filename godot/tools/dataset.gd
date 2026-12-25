extends SceneTree
const Hero = preload("res://character/lyra.tscn")
const Slots = preload("res://character/slots.gd")
const Vision = preload("res://agent/vision.gd")
const Stature = preload("res://character/stature.gd")
const TARGETS := ["hair","top","arms","skirt","boots","weapon","offhand","back","train","shoulders","pouch","facewear"]
const N := 8400
var rng := RandomNumberGenerator.new()

func choose(values: Array):
    return values[rng.randi_range(0,values.size()-1)]

func _initialize() -> void:
    collect.call_deferred()

func collect() -> void:
    var hero = Hero.instantiate()
    var camera := Camera3D.new()
    var scene := Node3D.new()
    root.add_child(scene)
    scene.add_child(hero)
    scene.add_child(camera)
    var sun := DirectionalLight3D.new()
    scene.add_child(sun)
    camera.current = true
    root.mesh_lod_threshold = .46
    camera.fov = 21.75
    hero.set_process(false)
    rng.seed = 941806
    var filename := ProjectSettings.globalize_path("res://../logs/dataset.ndjson")
    var data := FileAccess.open(filename,FileAccess.WRITE)
    if data==null:
        quit(1)
        return
    var expected := {}
    for slot in TARGETS:
        expected[slot]=Slots.OPTIONS[slot]
    data.store_line(JSON.stringify({"count":N,"slots":expected,"seed":rng.seed}))
    for i in N:
        var key: String = choose(Slots.PRESETS.keys())
        var clothes := Slots.outfit(key)
        var profile := Slots.profile(key)
        var mix := rng.randf_range(.11,.91)
        for slot in TARGETS:
            if rng.randf()<mix:
                clothes[slot] = choose(Slots.choices(slot,profile))
        if rng.randf()<.5:
            clothes.jewels = choose(Slots.OPTIONS.jewels)
        if rng.randf()<.43:
            clothes.belt = choose(Slots.OPTIONS.belt)
        if Stature.age(profile)=="adult":
            profile.Frame = rng.randf_range(-.72,.95)
            profile.Build = rng.randf_range(-.4,1.)
        if key=="page" or key=="tiny":
            profile.Height=rng.randf_range(60.,154.)
        profile.Waist = rng.randf_range(-.65,.83)
        profile.Cheeks = rng.randf_range(-.77,.93)
        if not hero.fit(profile) or not hero.dress(clothes):
            push_error("Invalid combination "+str(i)+" "+str(clothes))
            quit(1)
            return
        var tones := Slots.palette(key)
        for dye in ["hair","fabric"]:
            if rng.randf()<.73:
                tones[dye] = Color.from_hsv(rng.randf(),rng.randf_range(.07,.87),rng.randf_range(.15,.95)).to_html(false)
        if rng.randf()<.42:
            tones.skin=choose(["ffdfc8","eeb08b","965e46","c8805c"])
        hero.set_dyes(tones)
        hero.rotation.y = rng.randf_range(-.51,.51)
        var direction := Vector3(rng.randf_range(-.75,.75),rng.randf(),.68)
        hero.set_key_light(direction)
        sun.look_at(-direction,Vector3.UP)
        sun.light_energy = rng.randf_range(.7,1.61)
        hero.player.play("Idle" if rng.randf()<.73 else "Walk")
        hero.player.pause()
        hero.player.seek(rng.randf()*hero.player.current_animation_length,true)
        var h := Stature.height(profile)/173.3
        camera.position=Vector3(0.,.88,6.13 if clothes.weapon in ["greatsword","saber","hammer"] else 5.54)*h
        var shade := rng.randf_range(.17,1.)
        RenderingServer.set_default_clear_color(Color.from_hsv(rng.randf(),rng.randf_range(0.,.42),shade))
        await RenderingServer.frame_post_draw
        var entry := Vision.features(root.get_texture().get_image())
        if entry.is_empty():
            push_error("Invalid rendered training frame %d"%i)
            quit(1)
            return
        var target := {}
        for slot in TARGETS:
            target[slot] = clothes[slot]
        data.store_line(JSON.stringify([Array(entry.features),target]))
        if i%500==0:
            data.flush()
            print("Generated ",i," / ",N)
    data.close()
    print("DATASET_OK ",N)
    scene.free()
    quit()

extends SceneTree
## Automated QA verification for modular ink characters:
## 1. All 89 Wave-1 fringe x back-hair combinations assemble cleanly (0 errors).
## 2. 9 body presets x 3 outfits cross-test across Idle/Walk/Slash (0 errors).
## 3. 50 random valid recipes -> 10x5 contact sheet (logs/qa/random-50.png).
## 4. 25 named NPCs -> 5x5 90px-scale lineup (logs/qa/npcs-90px.png) + 5x5 full sheet (logs/qa/npcs-full.png).
## 5. 30 simultaneous ink characters FPS benchmark.

const Slots = preload("res://character/slots.gd")
const InkRecipe = preload("res://character/ink_recipe.gd")

const W1_FRINGES := ["re-ngoi","mai-thua","mai-bang","lech-trai","vuot-nguoc","hai-loc-dai","ruoi-tre","khong"]
const W1_BACKS := ["duoi-ngua","xoa-dai","nua-bui","bui-doi","bui-cao-tram","tet-lech","quan-xoa","bui-nho","duoi-ngua-nam","xoa-roi","ngan-ram"]
const W1_BODIES := ["nu-chuan","nu-manh","nu-khoe","nam-chuan","nam-cao-gay","nam-luc-luong","map-lun","gia-cong","thieu-nien"]
const W1_OUTFITS := ["kiem-khach","dao-bao","tong-mon","vo-phuc","dan-lang","ca-sa","ma-giao","suon-xam"]
const W1_PALETTES := ["muc-vang","thanh-moc","huyet-dang","dat-nau","trang-lam","tim-khoi","xam-tro","cam-dat"]
const W1_HAIR_COLS := ["den-muc","nau-sam","nau-do","xam","bac","trang","do-huyet","xanh-reu"]
const W1_SHAPES := ["trai-xoan","v-line","tron","vuong","dai","goc-canh","hop-ma","bau"]

const NAMED_25 := [
    "luc-thanh-ha","lieu-truong-phong","han-nguyet","tran-mac","lam-uyen",
    "chu-binh","ta-vo-hoan","cot-nuong","mac-sat","hong-da",
    "tieu-quy","moc-ba","to-lan","to-van","lao-tan",
    "a-thiet","vo-tran","do-son","tong-khach","bach-quai",
    "dao-thu-bit-mat","sat-thu-ao-xam","xa-thu-ao-xam","huyet-thu","doc-nhan",
]

func _initialize() -> void:
    run.call_deferred()

func _setup_stage() -> Camera3D:
    var env := WorldEnvironment.new()
    env.environment = Environment.new()
    env.environment.background_mode = Environment.BG_COLOR
    env.environment.background_color = Color("faf8ef")
    root.add_child(env)
    var sun := DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-42, -38, 0)
    sun.light_color = Color("fff3e2")
    root.add_child(sun)
    var cam := Camera3D.new()
    root.add_child(cam)
    cam.current = true
    return cam

func _apply_recolor(hero: Node3D, rdata: Dictionary) -> void:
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

func run() -> void:
    var out_dir := ProjectSettings.globalize_path("res://../logs/qa")
    DirAccess.make_dir_recursive_absolute(out_dir)
    var cam := _setup_stage()
    var hero = load("res://character/lyra.tscn").instantiate()
    root.add_child(hero)
    hero.set_process(false)
    await process_frame

    # 1. Verify all 89 Wave-1 fringe x back hair combinations
    var hair_ok := 0
    var hair_fail := 0
    for f in W1_FRINGES:
        for b in W1_BACKS:
            var ok: bool = hero.equip("hair", "ink-hair-" + b) and hero.equip("fringe", "" if f == "khong" else "ink-fringe-" + f)
            if ok: hair_ok += 1
            else:
                hair_fail += 1
                push_error("Hair pair failed: " + f + " + " + b)
    if hero.equip("hair", "ink-hair-troc") and hero.equip("fringe", ""):
        hair_ok += 1
    else:
        hair_fail += 1
    print("QA_HAIR_PAIRS ok=", hair_ok, " fail=", hair_fail)

    # 2. Verify 9 body presets x 3 outfits across Idle, Walk, Slash
    var body_ok := 0
    var body_fail := 0
    for b in W1_BODIES:
        for o in ["dao-bao", "vo-phuc", "ma-giao"]:
            var dummy := {
                "id": "luc-thanh-ha",
                "body": {"preset": b},
                "face": {"shape": "trai-xoan", "nose": "nho", "skin": "nga", "marks": []},
                "hair": {"fringe": "re-ngoi", "back": "duoi-ngua", "color": "den-muc", "ornament": null},
                "outfit": {"robe": o, "palette": "muc-vang", "print": "truc"},
                "props": {"weapon": "", "back": "", "extra": []},
            }
            if InkRecipe.apply(hero, dummy, false):
                for clip in ["Idle", "Walk", "Slash"]:
                    hero.player.play(clip)
                    hero.player.pause()
                    hero.player.seek(0.25, true)
                body_ok += 1
            else:
                body_fail += 1
                push_error("Body x Outfit failed: " + b + " x " + o)
    print("QA_BODY_OUTFIT ok=", body_ok, " fail=", body_fail)

    # 3. Render 25 named NPCs -> full sheet (5x5) and 90px-scale game-distance lineup (5x5)
    var size := root.size
    var sheet_full := Image.create(size.x * 5, size.y * 5, false, Image.FORMAT_RGB8)
    var sheet_90 := Image.create(128 * 5, 128 * 5, false, Image.FORMAT_RGB8)
    var npc_ok := 0
    for i in NAMED_25.size():
        var nid: String = NAMED_25[i]
        var rdata := InkRecipe.load_json("recipes/ink/" + nid + ".json")
        if rdata.is_empty() or not InkRecipe.apply(hero, rdata, rdata.get("props", {}).get("weapon", "") != ""):
            push_error("NPC recipe failed: " + nid)
            continue
        _apply_recolor(hero, rdata)
        hero.player.play("Idle")
        hero.player.pause()
        hero.player.seek(0.17, true)
        hero.rotation.y = deg_to_rad(18.)
        cam.position = Vector3(0, 0.92, 6.2)
        cam.fov = 19.0
        for _f in 2:
            await RenderingServer.frame_post_draw
        var img := root.get_texture().get_image()
        img.convert(Image.FORMAT_RGB8)
        sheet_full.blit_rect(img, Rect2i(Vector2i.ZERO, size), Vector2i((i % 5) * size.x, int(i / 5) * size.y))
        # Downscale to 128x128 where character occupies ~90px height (game camera scale)
        var small := img.duplicate()
        small.resize(128, 128, Image.INTERPOLATE_LANCZOS)
        sheet_90.blit_rect(small, Rect2i(Vector2i.ZERO, Vector2i(128, 128)), Vector2i((i % 5) * 128, int(i / 5) * 128))
        npc_ok += 1
    sheet_full.save_png(out_dir + "/npcs-full.png")
    sheet_90.save_png(out_dir + "/npcs-90px.png")
    print("QA_NPCS_25 ok=", npc_ok, " full=", out_dir + "/npcs-full.png", " px90=", out_dir + "/npcs-90px.png")

    # 4. 50 random valid recipes -> 10x5 contact sheet
    var rng := RandomNumberGenerator.new()
    rng.seed = 20261227
    var sheet_50 := Image.create(128 * 10, 170 * 5, false, Image.FORMAT_RGB8)
    var rand_ok := 0
    for i in 50:
        var b_id: String = W1_BODIES[rng.randi() % W1_BODIES.size()]
        var rdata := {
            "id": "luc-thanh-ha",
            "body": {"preset": b_id},
            "face": {"shape": W1_SHAPES[rng.randi() % W1_SHAPES.size()], "nose": "nho", "skin": "nga", "marks": []},
            "hair": {
                "fringe": W1_FRINGES[rng.randi() % W1_FRINGES.size()],
                "back": W1_BACKS[rng.randi() % W1_BACKS.size()],
                "color": W1_HAIR_COLS[rng.randi() % W1_HAIR_COLS.size()],
                "ornament": null,
            },
            "outfit": {
                "robe": W1_OUTFITS[rng.randi() % W1_OUTFITS.size()],
                "palette": W1_PALETTES[rng.randi() % W1_PALETTES.size()],
                "print": "truc",
            },
            "props": {"weapon": "", "back": "", "extra": []},
        }
        if InkRecipe.apply(hero, rdata, false):
            _apply_recolor(hero, rdata)
            hero.player.play("Idle")
            hero.player.pause()
            hero.player.seek(0.17, true)
            hero.rotation.y = deg_to_rad(15.)
            cam.position = Vector3(0, 0.92, 6.2)
            cam.fov = 19.0
            for _f in 2:
                await RenderingServer.frame_post_draw
            var img := root.get_texture().get_image()
            img.convert(Image.FORMAT_RGB8)
            img.resize(128, 170, Image.INTERPOLATE_LANCZOS)
            sheet_50.blit_rect(img, Rect2i(Vector2i.ZERO, Vector2i(128, 170)), Vector2i((i % 10) * 128, int(i / 10) * 170))
            rand_ok += 1
    sheet_50.save_png(out_dir + "/random-50.png")
    print("QA_RANDOM_50 ok=", rand_ok, " sheet=", out_dir + "/random-50.png")

    # 5. FPS Benchmark with 30 simultaneous exported-style ink characters in view
    hero.free()
    var crowd := Node3D.new()
    root.add_child(crowd)
    var char_dir := "E:/ImmortalCultivation/game/Assets/characters/"
    var loaded := 0
    for i in 30:
        var nid: String = NAMED_25[i % NAMED_25.size()]
        var glb_path := char_dir + nid + ".glb"
        if not FileAccess.file_exists(glb_path):
            continue
        var doc := GLTFDocument.new()
        var st := GLTFState.new()
        if doc.append_from_file(glb_path, st) == OK:
            var sc := doc.generate_scene(st)
            if sc is Node3D:
                sc.position = Vector3((i % 6 - 2.5) * 1.4, 0, -int(i / 6) * 1.6)
                crowd.add_child(sc)
                loaded += 1
    cam.position = Vector3(0, 9.5, 14.0)
    cam.look_at(Vector3(0, 1.0, -3.0))
    cam.fov = 38.0
    # Warm up 10 frames then time 60 frames
    for _w in 10:
        await process_frame
    var t0 := Time.get_ticks_usec()
    for _f in 60:
        await process_frame
    var dt_s := float(Time.get_ticks_usec() - t0) / 1000000.0
    var fps := 60.0 / maxf(dt_s, 0.001)
    print("QA_FPS_30 loaded=", loaded, " frames=60 seconds=", snappedf(dt_s, 0.001), " fps=", snappedf(fps, 0.1))

    var ok_all := (hair_fail == 0 and body_fail == 0 and npc_ok == 25 and rand_ok == 50)
    print("QA_SHEETS_DONE ok=", ok_all)
    quit(0 if ok_all else 1)

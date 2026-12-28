extends SceneTree
## Render a 6x5 visual verification sheet of 6 distinct body shapes across all 5 exported game animations
## (stand, walk, attack, spell, death) directly from the exported E:/ImmortalCultivation/game/Assets/characters/*.glb files.

const CAST := [
    ["luc-thanh-ha", "nu-chuan"],
    ["lieu-truong-phong", "nam-cao-gay"],
    ["a-thiet", "nam-luc-luong"],
    ["moc-ba", "gia-cong"],
    ["lao-tan", "map-lun"],
    ["to-van", "thieu-nien"],
]
const CLIPS := [
    ["stand", 0.25],
    ["walk", 0.35],
    ["attack", 0.45],
    ["spell", 0.45],
    ["death", 0.85],
]
const CHAR_DIR := "E:/ImmortalCultivation/game/Assets/characters/"
const INK_DIR := "E:/ImmortalCultivation/game/Assets/characters/ink/"

func _initialize() -> void:
    run.call_deferred()

func _make_ink_mat(label: String, cid: String) -> ShaderMaterial:
    var clean := label.rstrip("0123456789")
    var layers := {"ink-face": 0, "ink-skin": 1, "ink-hair": 2, "ink-cloth": 3, "ink-prop": 4}
    if clean not in layers:
        return null
    var mat := ShaderMaterial.new()
    mat.shader = preload("res://character/inkwash.gdshader")
    mat.set_shader_parameter("layer", layers[clean])
    if clean == "ink-face":
        for i in 2:
            var p := INK_DIR + cid + ("-open.png" if i == 0 else "-closed.png")
            if FileAccess.file_exists(p):
                var im := Image.load_from_file(p)
                im.generate_mipmaps()
                mat.set_shader_parameter("face_open" if i == 0 else "face_closed", ImageTexture.create_from_image(im))
    elif clean == "ink-cloth":
        mat.set_shader_parameter("mountain", load("res://character/complexion/ink-mountain.res"))
        mat.set_shader_parameter("bamboo", load("res://character/complexion/ink-bamboo.res"))
    elif clean == "ink-prop":
        mat.set_shader_parameter("bamboo", load("res://character/complexion/ink-bamboo.res"))
    var line := ShaderMaterial.new()
    line.shader = preload("res://character/ink-line.gdshader")
    line.set_shader_parameter("thickness", 0.0012)
    mat.next_pass = line
    return mat

func _dress_recursive(node: Node, cid: String) -> void:
    if node is MeshInstance3D and node.mesh != null:
        for s in node.mesh.get_surface_count():
            var m: Material = node.mesh.surface_get_material(s)
            if m != null:
                var imat := _make_ink_mat(m.resource_name, cid)
                if imat != null:
                    node.set_surface_override_material(s, imat)
    for c in node.get_children():
        _dress_recursive(c, cid)

func run() -> void:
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
    cam.position = Vector3(0, 1.05, 5.4)
    cam.fov = 25.0

    var size := root.size
    var sheet := Image.create(size.x * 5, size.y * 6, false, Image.FORMAT_RGB8)
    var ok := 0
    for r in CAST.size():
        var cid: String = CAST[r][0]
        var doc := GLTFDocument.new()
        var st := GLTFState.new()
        if doc.append_from_file(CHAR_DIR + cid + ".glb", st) != OK:
            push_error("Failed to load " + cid)
            quit(1)
            return
        var scene := doc.generate_scene(st) as Node3D
        root.add_child(scene)
        _dress_recursive(scene, cid)
        scene.rotation.y = deg_to_rad(28.0)
        var players := scene.find_children("*", "AnimationPlayer", true, false)
        var ap := players[0] as AnimationPlayer if players.size() > 0 else null
        if ap == null:
            push_error("Missing Motion player on " + cid)
            quit(1)
            return
        for c in CLIPS.size():
            var clip_name: String = CLIPS[c][0]
            var frac: float = CLIPS[c][1]
            if not ap.has_animation(clip_name):
                push_error("Missing clip " + clip_name + " on " + cid)
                quit(1)
                return
            ap.play(clip_name)
            ap.pause()
            ap.seek(ap.current_animation_length * frac, true)
            for _f in 2:
                await RenderingServer.frame_post_draw
            var img := root.get_texture().get_image()
            img.convert(Image.FORMAT_RGB8)
            sheet.blit_rect(img, Rect2i(Vector2i.ZERO, size), Vector2i(c * size.x, r * size.y))
            ok += 1
        scene.free()

    var out := ProjectSettings.globalize_path("res://../logs/qa/motion-6x5.png")
    sheet.save_png(out)
    print("MOTION_6X5_OK frames=", ok, " file=", out)
    quit(0)

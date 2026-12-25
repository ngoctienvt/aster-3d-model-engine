extends SceneTree
# Before and after pictures of a baked wardrobe piece, on the real character with real animation:
#   godot --path godot --script res://tools/piece.gd -- cuirass
# The delivered piece and shader stay as they are. The picture-reading shader is a patched copy that lives only in this run.
const Slots = preload("res://character/slots.gd")
const Detail = preload("res://tools/detail.gd")
const Stage = preload("res://studio/stage.gd")
const MAPPED := ["cloth","steel","gold"]
const PATCHES := [
    ["uniform int layer = 0;", "uniform int layer = 0;
uniform sampler2D map_color : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D map_normal : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D map_orm : filter_linear_mipmap_anisotropic, repeat_disable;"],
    ["void fragment() {", "void fragment() {
    vec3 px = dFdx(VERTEX), py = dFdy(VERTEX);
    vec2 ux = dFdx(UV), uy = dFdy(UV);
    vec3 cx = cross(py,NORMAL), cy = cross(NORMAL,px);
    float side = sign(dot(NORMAL,cross(px,py)));
    vec3 tx = (cx*ux.x+cy*uy.x)*side, ty = (cx*ux.y+cy*uy.y)*side;
    float big = sqrt(max(max(dot(tx,tx),dot(ty,ty)),1e-20));
    vec3 bump = texture(map_normal,UV).xyz*2.-1.;
    NORMAL = normalize(tx/big*bump.x+ty/big*bump.y+NORMAL*bump.z);
    float contact = mix(.55,1.,texture(map_orm,UV).r);"],
    ["vec3 color = COLOR.rgb;", "vec3 color = texture(map_color,UV).rgb;"],
    ["EMISSION=fill;", "EMISSION=fill*contact;"],
]
const VIEWS := {
    "full": [0.,"Idle",.17,Vector3(0,.89,5.11),21.45], "chest": [8.,"Idle",.17,Vector3(0,1.24,2.2),17.],
    "close": [30.,"Idle",.17,Vector3(0,1.27,1.35),14.], "side": [85.,"Idle",.17,Vector3(0,1.24,2.2),17.],
    "back": [180.,"Idle",.17,Vector3(0,1.24,2.2),17.], "walk": [38.,"Walk",.3,Vector3(0,1.2,2.6),19.],
    "salute": [20.,"Salute",.42,Vector3(0,1.24,2.6),19.],
}

func _initialize() -> void:
    run.call_deferred()

func fail(why: String) -> void:
    push_error(why)
    quit(1)

func light_mesh(piece: String, folder: String) -> ArrayMesh:
    var doc := GLTFDocument.new()
    var state := GLTFState.new()
    if doc.append_from_file(folder+piece+".glb",state)!=OK:
        return null
    var scene := doc.generate_scene(state)
    var items := scene.find_children("*","MeshInstance3D",true,false)
    var mesh := items[0].mesh as ArrayMesh if items.size()==1 else null
    if mesh:
        for i in mesh.get_surface_count():
            mesh.surface_set_name(i,mesh.surface_get_material(i).resource_name)
            mesh.surface_set_material(i,null)
        mesh = Detail.generate(mesh,piece)
    scene.free()
    return mesh

func picture(path: String, is_normal: bool) -> ImageTexture:
    var img := Image.load_from_file(path)
    if img==null:
        return null
    img.generate_mipmaps(is_normal)
    return ImageTexture.create_from_image(img)

func painted(shader: Shader, base: ShaderMaterial, maps: Dictionary) -> ShaderMaterial:
    var mat: ShaderMaterial = base.duplicate()
    mat.shader = shader
    for key: String in maps:
        mat.set_shader_parameter("map_"+key,maps[key])
    return mat

func run() -> void:
    var args := OS.get_cmdline_user_args()
    if args.is_empty():
        fail("Name a piece")
        return
    var piece := args[0]
    var slot := ""
    for key: String in Slots.OPTIONS:
        if piece in Slots.OPTIONS[key]:
            slot = key
    var folder := ProjectSettings.globalize_path("res://../props/out/pieces/"+piece+"/")
    var mesh := light_mesh(piece,folder)
    var maps := {}
    for key in ["color","normal","orm"]:
        maps[key] = picture(folder+piece+"_"+key+".png",key=="normal")
    var code: String = load("res://character/toon.gdshader").code
    for patch: Array in PATCHES:
        if code.count(patch[0])!=1:
            fail("The shader changed; cannot place: "+patch[0])
            return
        code = code.replace(patch[0],patch[1])
    if slot=="" or mesh==null or null in maps.values():
        fail("Bake the piece first: python props/finish/piece.py "+piece)
        return
    var shader := Shader.new()
    shader.code = code
    root.size = Vector2i(900,1100)
    var hero = load("res://character/lyra.tscn").instantiate()
    root.add_child(hero)
    var stage = Stage.new()
    root.add_child(stage)
    stage.setup(hero)
    stage.set_process(false)                  # It would move the camera back to its own view.
    hero.set_process(false)
    var preset := "tide"
    for key: String in Slots.PRESETS:
        if Slots.outfit(key).get(slot)==piece:
            preset = key
            break                                 # The first one is a grown-up; the camera views are made for that size.
    var out := folder+"shots/"
    DirAccess.make_dir_recursive_absolute(out)
    for body: String in ["plain","broad"]:
        var shape: Dictionary = Slots.profile(preset) if body=="plain" else {"Build":1.,"Frame":.82}
        if not hero.fit(shape) or not hero.dress(Slots.outfit(preset)) or not hero.equip(slot,piece):
            fail("Could not wear "+piece)
            return
        hero.set_dyes(Slots.palette(preset))
        # Views are written for a neck joint 1.51 m above the floor.
        var tall: float = (hero.rig.global_transform*hero.rig.get_bone_global_pose(hero.rig.find_bone("Head"))).origin.y/1.51
        var item: MeshInstance3D = hero.worn[slot]
        var delivered := item.mesh
        for state: String in ["before","after"]:
            item.mesh = delivered if state=="before" else mesh
            for i in item.mesh.get_surface_count():
                var label: String = item.mesh.surface_get_name(i)
                var base: ShaderMaterial = hero.material_for(label)
                item.set_surface_override_material(i,painted(shader,base,maps) if state=="after" and label in MAPPED else base)
            hero.fit_piece(item)
            for view: String in VIEWS:
                if body=="broad" and view not in ["chest","walk"]:
                    continue
                var v: Array = VIEWS[view]
                hero.rotation.y = deg_to_rad(v[0])
                stage.camera.position = v[3]+(Vector3(0,-.62,.5) if slot=="skirt" and view!="full" else Vector3.ZERO)
                stage.camera.position.y *= tall
                stage.camera.rotation = Vector3.ZERO
                stage.camera.fov = v[4]
                hero.player.play(v[1])
                hero.player.pause()
                hero.player.seek(hero.player.current_animation_length*v[2],true)
                for frame in 4:
                    await RenderingServer.frame_post_draw
                if root.get_texture().get_image().save_png(out+body+"-"+view+"-"+state+".png")!=OK:
                    fail("Could not save pictures")
                    return
    print("PIECE_SHOTS ",piece," on ",preset)
    quit()

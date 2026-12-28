extends SceneTree
# One-time import. Runtime and exported builds only depend on res://character.
const Wardrobe = preload("res://character/wardrobe.gd")
const Slots = preload("res://character/slots.gd")
const Motion = preload("res://tools/motion.gd")
const DEST = "res://character/parts/"
var rig: Skeleton3D
var skin: Skin
var parts := 0
var source_dir := "res://../models/"
var destination := DEST

func _initialize() -> void:
    bake.call_deferred()

func matches(other: Skeleton3D, bind: Skin) -> bool:
    if other.get_bone_count()!=rig.get_bone_count() or bind.get_bind_count()!=skin.get_bind_count():
        return false
    for i in rig.get_bone_count():
        if other.get_bone_name(i)!=rig.get_bone_name(i) or other.get_bone_parent(i)!=rig.get_bone_parent(i):
            return false
        if not other.get_bone_rest(i).is_equal_approx(rig.get_bone_rest(i)):
            return false
    for i in bind.get_bind_count():
        if bind.get_bind_name(i)!=skin.get_bind_name(i) or bind.get_bind_bone(i)!=skin.get_bind_bone(i):
            return false
        if not bind.get_bind_pose(i).is_equal_approx(skin.get_bind_pose(i)):
            return false
    return true

func data_map(label: String, size: Vector2i, format: int) -> Texture2D:
    var input := ProjectSettings.globalize_path(source_dir+label+".png").simplify_path()
    var image := Image.load_from_file(input)
    if not image or image.get_size()!=size or image.get_format()!=format:
        push_error("Missing or invalid Anime map "+label)
        return null
    return ImageTexture.create_from_image(image)

func convert_piece(piece: String) -> bool:
    var doc := GLTFDocument.new()
    var state := GLTFState.new()
    var input := ProjectSettings.globalize_path(source_dir+piece+".glb").simplify_path()
    if doc.append_from_file(input,state)!=OK:
        return false
    var scene := doc.generate_scene(state)
    var bones := scene.find_children("*","Skeleton3D",true,false)
    var items := scene.find_children("*","MeshInstance3D",true,false)
    if bones.size()!=1 or items.size()!=1:
        scene.free()
        return false
    var item: MeshInstance3D = items[0]
    var mesh := item.mesh as ArrayMesh
    if not rig:
        skin = item.skin
        rig = bones[0].duplicate()
        for child in rig.get_children():
            child.free()
        rig.name = "Rig"
        rig.owner = null
    if not matches(bones[0],item.skin):
        scene.free()
        return false
    scene.free()
    for surface in mesh.get_surface_count():
        var mat := mesh.surface_get_material(surface)
        if mat.resource_name not in Slots.MATERIALS:
            push_error("Unknown surface "+mat.resource_name)
            return false
        mesh.surface_set_name(surface,mat.resource_name)
        mesh.surface_set_material(surface,null)
    var targets := []
    for idx in mesh.get_blend_shape_count():
        targets.append(String(mesh.get_blend_shape_name(idx)))
    var expected := []
    if piece in Slots.OPTIONS.head:
        expected = ["Cheeks","Eyes","Jaw","Blink","BlinkEyes"]+Wardrobe.Stature.FACE_FIELDS
        if piece=="anime":
            expected += Slots.ANIME_KEYS
    elif piece=="body" or piece in Slots.OPTIONS.arms:
        expected = ["Frame","Build","Waist","Junior","GripL","GripR","GripFan","GripPole"]
        if piece=="body":
            expected.append("NeckWidth")
    if not expected.is_empty() and targets!=expected:
        push_error("Unexpected targets on "+piece+": "+str(targets))
        return false
    if mesh.get_blend_shape_count()>0 and mesh.blend_shape_mode!=Mesh.BLEND_SHAPE_MODE_NORMALIZED:
        push_error("Unexpected GLTF target representation for "+piece)
        return false
    mesh = preload("res://tools/detail.gd").generate(mesh,piece)
    if piece.begins_with("anime-") and piece in Slots.OPTIONS.hair:
        var mask := data_map(piece+"-shadow",Vector2i(768,768),Image.FORMAT_L8)
        if not mask:
            return false
        # Use an external texture so PackedScene does not duplicate raw image bytes per actor.
        var path := "res://character/complexion/"+piece+"-shadow.res"
        if destination!=DEST:
            path=destination+piece+"-shadow.res"
        if ResourceSaver.save(mask,path,ResourceSaver.FLAG_COMPRESS)!=OK:
            return false
        var stored := ResourceLoader.load(path,"Texture2D",ResourceLoader.CACHE_MODE_REPLACE) as Texture2D
        if not stored:
            return false
        mesh.set_meta("bang_sdf",stored)
    if piece=="anime":
        var maps := {"anime-sdf":data_map("anime-sdf",Vector2i(512,512),Image.FORMAT_RGBA8),
            "anime-ramp":data_map("anime-ramp",Vector2i(512,16),Image.FORMAT_L8)}
        for label: String in maps:
            if not maps[label] or ResourceSaver.save(maps[label],"res://character/complexion/"+label+".res",ResourceSaver.FLAG_COMPRESS)!=OK:
                return false
    if piece=="tide-silk":
        var pattern := data_map("tide-brocade",Vector2i(768,768),Image.FORMAT_RGB8)
        if not pattern:
            return false
        var image := pattern.get_image()
        if image.generate_mipmaps()!=OK:
            return false
        var woven := ImageTexture.create_from_image(image)
        if ResourceSaver.save(woven,"res://character/complexion/tide-brocade.res",ResourceSaver.FLAG_COMPRESS)!=OK:
            return false
    if piece=="tide-veil":
        mesh.set_meta("hood",true)
    mesh.resource_name = piece
    parts += 1
    return ResourceSaver.save(mesh,destination+piece+".res",ResourceSaver.FLAG_COMPRESS)==OK

func personal(record: String) -> bool:
    var fields:=record.split(":")
    if fields.size()!=2 or fields[0].length()!=24 or RegEx.create_from_string("^[0-9a-f]{24}$").search(fields[0])==null:
        return false
    var piece:=fields[1]
    var allowed: Array=Wardrobe.Design.MAPS.values()
    for group in Wardrobe.Design.PARTS.values():
        allowed.append_array(group)
    if piece not in allowed:
        return false
    source_dir="res://../.build/designs/"+fields[0]+"/"
    destination=Wardrobe.Design.ROOT+fields[0]+"/"
    if DirAccess.make_dir_recursive_absolute(destination)!=OK:
        return false
    if piece in Wardrobe.Design.MAPS.values():
        var texture:=data_map(piece,Vector2i(512,512),Image.FORMAT_RGBA8) if piece=="anime-sdf" else data_map(piece,Vector2i(768,768),Image.FORMAT_RGB8)
        if not texture:
            return false
        if piece=="brocade":
            var image:=texture.get_image()
            if image.generate_mipmaps()!=OK:
                return false
            texture=ImageTexture.create_from_image(image)
        return ResourceSaver.save(texture,destination+piece+".res",ResourceSaver.FLAG_COMPRESS)==OK
    return convert_piece(piece)

func bake() -> void:
    if not DirAccess.dir_exists_absolute(DEST):
        if DirAccess.make_dir_recursive_absolute(DEST)!=OK:
            quit(1)
            return
    var args := OS.get_cmdline_user_args()
    if args.size()>1 and args[0]=="--design":
        var base: Node=load("res://character/lyra.tscn").instantiate()
        rig=base.get_node("Rig")
        skin=load(DEST+"bind.res")
        for record in args.slice(1):
            if not personal(record):
                push_error("Invalid personal piece or map "+record)
                base.free()
                quit(1)
                return
        base.free()
        print("DESIGN_BAKE_OK ",args.size()-1)
        quit()
        return
    if args.size()>0 and args[0]=="--only":
        var selection:=args.slice(1)
        var valid:=not selection.is_empty()
        for piece in selection:
            var known:=false
            for variants in Slots.OPTIONS.values():
                known=known or (piece!="" and piece in variants)
            valid=valid and known
        if not valid:
            push_error("Expected catalog part names after --only")
            quit(2)
            return
        var base: Node=load("res://character/lyra.tscn").instantiate()
        rig=base.get_node("Rig")
        skin=load(DEST+"bind.res")
        for piece in selection:
            if not convert_piece(piece):
                push_error("Invalid part "+piece)
                valid=false
                break
        base.free()
        print("SELECTIVE_BAKE parts=",parts," valid=",valid)
        quit(0 if valid else 1)
        return
    if not args.is_empty() and args!=PackedStringArray(["--anime"]) and args!=PackedStringArray(["--tide"]):
        push_error("Unknown bake mode")
        quit(2)
        return
    if args==PackedStringArray(["--anime"]) or args==PackedStringArray(["--tide"]):
        var ok := convert_piece("body") if args[0]=="--anime" else true
        for variants in Slots.OPTIONS.values():
            for key: String in variants:
                var anime := key=="anime" or key.begins_with("anime-")
                var tide := key=="anime-mist" or key.begins_with("tide-")
                if (anime if args[0]=="--anime" else tide) and not convert_piece(key):
                    push_error("Invalid part "+key)
                    ok = false
        if rig:
            rig.free()
        if ok:
            print("BAKE_ANIME_OK ",parts," parts")
        else:
            push_error("Anime bake failed")
        quit(0 if ok else 1)
        return
    for variants in Slots.OPTIONS.values():
        for key: String in variants:
            if not key.is_empty() and not convert_piece(key):
                push_error("Part did not pass rig validation: "+key)
                quit(1)
                return
    if ResourceSaver.save(skin,DEST+"bind.res")!=OK:
        quit(1)
        return
    var actor := Wardrobe.new()
    actor.name = "Lyra"
    actor.add_child(rig)
    rig.owner = actor
    var player := AnimationPlayer.new()
    player.name = "Motion"
    actor.add_child(player)
    player.owner = actor
    var lib := Motion.library()
    if not lib.has_animation("Thrust") or ResourceSaver.save(lib,DEST+"motion.res",ResourceSaver.FLAG_COMPRESS)!=OK:
        quit(1)
        return
    player.add_animation_library("",load(DEST+"motion.res"))
    player.autoplay = "Idle"
    root.add_child(actor)
    if not actor.dress(Slots.outfit("tide")):
        quit(1)
        return
    var packed := PackedScene.new()
    if packed.pack(actor)!=OK or ResourceSaver.save(packed,"res://character/lyra.tscn")!=OK:
        quit(1)
        return
    print("BAKE_OK ",parts," independent pieces / ",rig.get_bone_count()," bones / ",lib.get_animation_list())
    actor.free()
    quit()

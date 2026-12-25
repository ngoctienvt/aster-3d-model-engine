extends SceneTree
# One-time import. Runtime and exported builds only depend on res://character.
const Wardrobe = preload("res://character/wardrobe.gd")
const Slots = preload("res://character/slots.gd")
const Motion = preload("res://tools/motion.gd")
const DEST = "res://character/parts/"
var rig: Skeleton3D
var skin: Skin
var parts := 0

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

func convert_piece(piece: String) -> bool:
    var doc := GLTFDocument.new()
    var state := GLTFState.new()
    var input := ProjectSettings.globalize_path("res://../models/"+piece+".glb")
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
    elif piece=="body" or piece in Slots.OPTIONS.arms:
        expected = ["Frame","Build","Waist","Junior","GripL","GripR","GripFan","GripPole"]
    if not expected.is_empty() and targets!=expected:
        push_error("Unexpected targets on "+piece+": "+str(targets))
        return false
    if mesh.get_blend_shape_count()>0 and mesh.blend_shape_mode!=Mesh.BLEND_SHAPE_MODE_NORMALIZED:
        push_error("Unexpected GLTF target representation for "+piece)
        return false
    mesh = preload("res://tools/detail.gd").generate(mesh,piece)
    mesh.resource_name = piece
    parts += 1
    return ResourceSaver.save(mesh,DEST+piece+".res",ResourceSaver.FLAG_COMPRESS)==OK

func bake() -> void:
    if not DirAccess.dir_exists_absolute(DEST):
        if DirAccess.make_dir_recursive_absolute(DEST)!=OK:
            quit(1)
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
    if ResourceSaver.save(lib,DEST+"motion.res",ResourceSaver.FLAG_COMPRESS)!=OK:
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

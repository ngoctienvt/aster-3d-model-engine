extends RefCounted
const Slots = preload("res://character/slots.gd")
const Hero = preload("res://character/lyra.tscn")

static func check(actor, spec: Dictionary) -> bool:
    if not actor.rig or actor.rig.find_bone("Head")<0 or actor.equipment()!=spec:
        return false
    if ("tail" in actor.worn and actor.rig.find_bone("Brush8")<0) or ("neck" in actor.worn and actor.rig.find_bone("Silk6")<0):
        return false
    for key in actor.worn:
        var part: MeshInstance3D = actor.worn[key]
        if part.get_node_or_null(part.skeleton)!=actor.rig or not part.skin or part.skin.get_bind_count()!=actor.rig.get_bone_count():
            return false
        if part.mesh==null or part.mesh.get_surface_count()==0:
            return false
        for i in part.mesh.get_surface_count():
            if not part.get_surface_override_material(i) is ShaderMaterial:
                return false
    for name in ["Idle","Walk","Salute"]:
        if not actor.player.has_animation(name):
            return false
    return true

static func save_scene(actor, file: String) -> bool:
    var root: Node = actor.get_tree().root
    var twin = Hero.instantiate()
    twin.name = "Character"
    root.add_child(twin)
    twin.player.stop()
    twin.rig.reset_bone_poses()
    twin.set_process(false)
    var outfit: Dictionary = actor.equipment()
    twin.set_dyes(actor.dyes)
    twin.fit(actor.proportions)
    if not twin.dress(outfit) or not twin.Design.install(twin,actor.design) or not check(twin,outfit):
        twin.free()
        return false
    twin.set_meta("dyes",actor.dyes)
    twin.set_meta("proportions",actor.proportions)
    if not actor.design.is_empty():
        twin.set_meta("design",actor.design)
    twin.scene_file_path = ""
    var packed := PackedScene.new()
    var success := packed.pack(twin)==OK and ResourceSaver.save(packed,file)==OK
    twin.free()
    if not success:
        return false
    var loaded := ResourceLoader.load(file,"PackedScene",ResourceLoader.CACHE_MODE_IGNORE) as PackedScene
    if not loaded:
        return false
    var result = loaded.instantiate()
    root.add_child(result)
    var valid: bool = check(result,outfit) and result.dyes==actor.dyes and result.proportions==actor.proportions
    valid=valid and result.design==actor.design
    for slot in actor.worn:
        valid=valid and result.worn[slot].mesh.resource_path==actor.worn[slot].mesh.resource_path
    valid = valid and result.rig.transform.is_equal_approx(actor.rig.transform)
    for joint in ["Head","ThighL","ArmR","WristR","FootL"]:
        var idx: int = result.rig.find_bone(joint)
        valid = valid and result.rig.get_bone_pose_scale(idx).is_equal_approx(actor.rig.get_bone_pose_scale(idx))
    result.free()
    return valid

static func save_recipe(actor, file: String, recipe: Dictionary) -> bool:
    var output := FileAccess.open(file,FileAccess.WRITE)
    if output == null:
        return false
    var summary := recipe.duplicate(true)
    summary.erase("height_edited")
    summary.outfit = actor.equipment()
    summary.dyes = actor.dyes
    summary.proportions = actor.proportions
    if not actor.design.is_empty():
        summary.design=actor.design
    summary.age_group = actor.Stature.age(actor.proportions)
    summary.height_cm = actor.Stature.height(actor.proportions)
    summary.bones = actor.rig.get_bone_count()
    # save_scene instantiates the base hero, without studio-only preview libraries.
    summary.animations = actor.player.get_animation_library("").get_animation_list()
    var triangles := 0
    var distant := 0
    for item in actor.worn.values():
        var mesh: ArrayMesh = item.mesh
        distant += int(mesh.get_meta("far_triangles",0))
        for i in mesh.get_surface_count():
            triangles += int(mesh.surface_get_array_index_len(i)/3.)
    summary.triangles = triangles
    summary.far_triangles = distant
    summary.engine = Engine.get_version_info().string
    output.store_line(JSON.stringify(summary,"  "))
    var ok := output.get_error()==OK
    output.close()
    return ok

static func save(actor, folder: String, recipe: Dictionary) -> bool:
    if DirAccess.make_dir_recursive_absolute(folder)!=OK:
        return false
    var scene := folder.path_join("character.tscn")
    if not save_scene(actor,scene):
        push_error("Could not validate the reloaded scene")
        return false
    if not save_recipe(actor,folder.path_join("recipe.json"),recipe):
        return false
    print("SCENE_OK ",scene)
    return true

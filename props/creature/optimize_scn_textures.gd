extends SceneTree

const BASE = "res://assets/cultivation-together/creatures"
var failed := false
var known := {}
var mode := "audit"

func _initialize():
    var args = OS.get_cmdline_user_args()
    if args.size() == 1:
        mode = args[0]
    if mode not in ["audit", "extract", "pack", "verify"]:
        quit(1)
        return
    scan(BASE)
    quit(1 if failed else 0)

func scan(folder):
    for sub in DirAccess.get_directories_at(folder):
        scan(folder.path_join(sub))
    for file in DirAccess.get_files_at(folder):
        if file.ends_with(".scn"):
            inspect(folder.path_join(file))

func reject(message):
    failed = true
    push_error(message)

func inspect(path):
    var packed = ResourceLoader.load(path, "PackedScene", ResourceLoader.CACHE_MODE_IGNORE)
    if not packed:
        reject(path)
        return
    var actor = packed.instantiate()
    var rig = actor.get_node_or_null("Skeleton3D")
    var player = actor.get_node_or_null("AnimationPlayer")
    if not rig:
        rig = actor.find_children("*", "Skeleton3D", true, false).pop_front()
    if not player:
        player = actor.find_children("*", "AnimationPlayer", true, false).pop_front()
    if not rig or not player or not player.get_animation_list().size():
        actor.print_tree_pretty()
        reject(path)
        actor.free()
        return
    var signature = []
    for node in actor.find_children("*", "", true, false):
        signature.append(str(actor.get_path_to(node)))
    for index in rig.get_bone_count():
        signature.append(rig.get_bone_name(index))
    for clip in player.get_animation_list():
        var animation = player.get_animation(clip)
        signature.append([clip, animation.length, animation.get_track_count()])
        for marker in animation.get_marker_names():
            signature.append([marker, animation.get_marker_time(marker)])
    var changed = false
    var maps = []
    var slots = {}
    var meshes = []
    var shaders = []
    for node in actor.find_children("*", "MeshInstance3D", true, false):
        if node.mesh:
            meshes.append(node.mesh.get_surface_count())
        var materials = []
        for surface in node.mesh.get_surface_count() if node.mesh else 0:
            var active = node.get_active_material(surface)
            if active and not materials.has(active):
                materials.append(active)
        while not materials.is_empty():
            var material = materials.pop_front()
            if material is ShaderMaterial and material.shader:
                shaders.append(material.shader.code.md5_text())
                for prop in material.get_property_list():
                    if not prop.name.begins_with("shader_parameter/"):
                        continue
                    var key = prop.name.get_file()
                    var texture = material.get_shader_parameter(key)
                    if not texture is Texture2D:
                        continue
                    var image = texture.get_image()
                    if not image:
                        reject(path + " missing image " + key)
                        continue
                    var digest = hash(image.get_data())
                    maps.append([key, texture.get_width(), texture.get_height(), image.has_mipmaps(), digest, texture.get_class()])
                    if texture is ImageTexture:
                        changed = true
                        slots[key] = slots.get(key, 0) + 1
                        externalize(path, material, key, image, digest, slots[key])
                    elif key == "hide_map" and (texture.get_width() < 1 or not image.has_mipmaps()):
                        reject(path + " invalid hide_map")
            if material.next_pass:
                materials.append(material.next_pass)
    if mode == "verify" and not maps.any(func(entry): return entry[0] == "hide_map"):
        reject(path + " missing hide_map")
    print("CHECK ",path.trim_prefix(BASE)," ",hash(signature)," ",player.get_animation_list().size()," ",meshes," ",hash(shaders)," ",maps)
    if changed and mode == "pack" and not failed:
        if ResourceSaver.save(packed, path, ResourceSaver.FLAG_COMPRESS) != OK:
            reject(path)
    actor.free()

func externalize(path, material, key, image, digest, slot):
    if mode == "audit":
        return
    if mode == "verify":
        reject(path + " still embedded")
        return
    var stem = path.get_basename().trim_suffix("near").trim_suffix("far")
    var base = stem + ("hide" if key == "hide_map" else key.validate_filename())
    if slot > 1:
        base += "_" + str(slot)
    var target = base + ".png"
    if known.has(base) and known[base] != digest:
        target = base + "_" + path.get_file().get_basename() + ".png"
    else:
        known[base] = digest
    if mode == "extract":
        if FileAccess.file_exists(target):
            var existing = Image.load_from_file(ProjectSettings.globalize_path(target))
            if not existing or existing.get_data() != image.get_data().slice(0, image.get_mipmap_offset(1) if image.has_mipmaps() else image.get_data().size()):
                reject(target + " conflict")
            return
        if image.save_png(target) != OK:
            reject(target)
            return
        var config = ConfigFile.new()
        config.set_value("remap", "importer", "texture")
        config.set_value("params", "compress/mode", 0)
        config.set_value("params", "mipmaps/generate", true)
        config.set_value("params", "process/fix_alpha_border", false)
        config.set_value("params", "detect_3d/compress_to", 0)
        if config.save(target + ".import") != OK:
            reject(target)
        return
    if not image.has_mipmaps():
        image.generate_mipmaps()
    var imported = ResourceLoader.load(target) as Texture2D
    if not imported or not imported.get_image() or imported.get_image().get_data() != image.get_data():
        reject(target + " import differs")
        return
    material.set_shader_parameter(key, imported)

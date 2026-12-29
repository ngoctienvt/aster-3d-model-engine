extends SceneTree

const ROOT := "res://assets/cultivation-together/characters/"
const SHARED := ROOT + "shared/"
var shaders := {}
var textures := {}
var disciple_shader: Shader

func _initialize() -> void:
    package.call_deferred()

func save_resource(resource: Resource, path: String) -> void:
    resource.take_over_path(path)
    if ResourceSaver.save(resource, path) != OK:
        push_error(path)
        quit(1)

func expand_shader(path: String) -> String:
    var lines := FileAccess.get_file_as_string(path).split("\n")
    for index in lines.size():
        if lines[index].strip_edges().begins_with("#include"):
            var include := lines[index].get_slice('"', 1)
            lines[index] = expand_shader(include if include.begins_with("res://") else path.get_base_dir().path_join(include))
    return "\n".join(lines)

func relocate(material: Material) -> void:
    if not material:
        return
    material.resource_local_to_scene = true
    if material is ShaderMaterial:
        var source: Shader = material.shader
        if disciple_shader and source == disciple_shader:
            return
        if not shaders.has(source):
            var shader := Shader.new()
            shader.code = expand_shader(source.resource_path)
            save_resource(shader, SHARED + source.resource_path.get_file())
            shaders[source] = shader
        for uniform in source.get_shader_uniform_list():
            var texture = material.get_shader_parameter(uniform.name)
            if texture is Texture2D and not texture.resource_path.begins_with(SHARED):
                var key: String = texture.resource_path.get_file()
                if key.is_empty() or key.contains("::"):
                    key = material.resource_name + "-" + str(uniform.name) + ".res"
                if not textures.has(key):
                    var image: Image = texture.get_image()
                    var ratio := minf(1., (768. if uniform.name == &"mountain" else 512.) / maxi(image.get_width(), image.get_height()))
                    image.resize(roundi(image.get_width()*ratio), roundi(image.get_height()*ratio), Image.INTERPOLATE_LANCZOS)
                    image.generate_mipmaps()
                    var copy := ImageTexture.create_from_image(image)
                    save_resource(copy, SHARED + key)
                    textures[key] = copy
                material.set_shader_parameter(uniform.name, textures[key])
        if disciple_shader and source.resource_path.ends_with("inkwash.gdshader"):
            material.shader = disciple_shader
            material.set_shader_parameter("disciple_rim", 1.)
        else:
            material.shader = shaders[source]
        if disciple_shader and source.resource_path.ends_with("ink-line.gdshader"):
            material.set_shader_parameter("min_pixels",.84)
    relocate(material.next_pass)

func package() -> void:
    var args := OS.get_cmdline_user_args()
    if args.size() != 2 or not args[1].is_valid_identifier():
        push_error("Expected source folder and character id")
        quit(1)
        return
    var folder := ROOT + args[1] + "/"
    if args[1] in preload("res://character/disciple_finish.gd").JOBS:
        disciple_shader = Shader.new()
        disciple_shader.code = expand_shader("res://character/inkwash.gdshader")
    for directory in [SHARED, folder]:
        if DirAccess.make_dir_recursive_absolute(directory) != OK:
            quit(1)
            return
    var runtime := SHARED + "character.gd"
    if DirAccess.copy_absolute("res://tools/cultivation-runtime.gd", runtime) != OK:
        quit(1)
        return
    var skeleton := PackedScene.new()
    var library := AnimationLibrary.new()
    var skin: Skin
    for level in ["near", "far"]:
        var source = load(args[0].path_join(level + ".scn")).instantiate()
        var actor := Node3D.new()
        actor.name = args[1]
        actor.set_script(load(runtime))
        actor.set("lod", level)
        actor.set("phong_color", Color(source.get_meta("dyes").fabric))
        var rig: Skeleton3D = source.get_node("Rig")
        var motion: AnimationPlayer = source.get_node("Motion")
        if level == "near":
            var bare := rig.duplicate()
            for child in bare.get_children():
                child.free()
            if skeleton.pack(bare) != OK:
                quit(1)
                return
            bare.free()
            save_resource(skeleton, SHARED + "rig.scn")
            library = motion.get_animation_library("").duplicate_deep(Resource.DEEP_DUPLICATE_ALL)
            save_resource(library, SHARED + "motion.res")
            skin = rig.get_child(0).skin.duplicate()
            save_resource(skin, SHARED + "bind.res")
        var instance := skeleton.instantiate() as Skeleton3D
        actor.add_child(instance)
        instance.owner = actor
        for part in rig.get_children():
            part.owner = null
            rig.remove_child(part)
            instance.add_child(part)
            part.owner = actor
            part.skin = skin
            for surface in part.mesh.get_surface_count():
                relocate(part.get_surface_override_material(surface))
        if source.has_meta("trade_palette"):
            actor.set_meta("trade_palette",source.get_meta("trade_palette"))
        if source.has_meta("field_style"):
            actor.set_meta("field_style",true)
        preload("res://tools/cultivation-insignia.gd").new().equip(actor, instance, skin, args[1], level)
        var player := AnimationPlayer.new()
        player.name = "Motion"
        actor.add_child(player)
        player.owner = actor
        player.add_animation_library("", library)
        var scene := PackedScene.new()
        if scene.pack(actor) != OK:
            quit(1)
            return
        save_resource(scene, folder + level + ".scn")
        print(level, " ", ResourceLoader.get_dependencies(folder + level + ".scn"))
        actor.free()
        source.free()
    quit()

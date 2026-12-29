extends SceneTree

const Hero = preload("res://character/lyra.tscn")
const Recipe = preload("res://agent/recipe.gd")
const Meter = preload("res://agent/pose-meter.gd")

func _initialize() -> void:
    run.call_deferred()

func capture() -> Image:
    await RenderingServer.frame_post_draw
    await RenderingServer.frame_post_draw
    return root.get_texture().get_image()

func run() -> void:
    var args := OS.get_cmdline_user_args()
    if args.size() != 2:
        push_error("Expected recipe path and existing proof directory")
        quit(2)
        return
    var actor = Hero.instantiate()
    root.add_child(actor)
    var spec = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
    if not spec is Dictionary or not Recipe.apply(actor,spec):
        quit(2)
        return
    var meter := Meter.new()
    meter.actor = actor
    var head := meter.points("head")
    var bottom := INF
    var top := -INF
    for point in head:
        bottom = minf(bottom,point.y)
        top = maxf(top,point.y)
    var height: float = (top-bottom)*actor.rig.scale.y*actor.rig.get_bone_pose_scale(actor.rig.find_bone("Head")).y
    print("HEAD cm=",height*100.," ratio=",spec.proportions.Height/(100.*height))
    actor.set_process(false)
    actor.player.stop()
    var camera := Camera3D.new()
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.keep_aspect = Camera3D.KEEP_WIDTH
    camera.environment = Environment.new()
    camera.environment.background_mode = Environment.BG_COLOR
    camera.environment.background_color = Color("d4bc8b")
    root.add_child(camera)
    var sun := DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-48,-35,0)
    sun.light_energy = 1.4
    root.add_child(sun)
    var dyes: Dictionary = spec.dyes.duplicate()
    var failed := false
    for view in ["front","back","iso","play"]:
        camera.size = root.size.x/40.0 if view=="play" else 2.15
        camera.rotation_degrees = Vector3(-45,45,0) if view in ["iso","play"] else Vector3(0,180 if view=="back" else 0,0)
        camera.position = Vector3.UP*.89+camera.basis.z*48.
        var original: Image
        var previous: Image
        for dye in ["","277568","426593","ae562e",""]:
            if dye.is_empty():
                dyes.erase("fabric")
            else:
                dyes.fabric = dye
            if not actor.set_dyes(dyes):
                quit(2)
                return
            var image := await capture()
            if not original:
                original = image
            elif dye.is_empty():
                if original.get_data()!=image.get_data():
                    push_error("Reset changed "+view)
                    failed = true
                continue
            elif image.get_data()==previous.get_data():
                push_error("Fabric unchanged: "+view+" "+dye)
                failed = true
            previous = image
            var path := args[1].path_join(view+"-"+("undyed" if dye.is_empty() else dye)+".png")
            if image.save_png(path)!=OK:
                quit(2)
                return
    print("INK_FABRIC failed=",failed)
    quit(1 if failed else 0)

extends SceneTree
# Process only local character ids. Paths never come from the image or a recipe.
const Hero=preload("res://character/lyra.tscn")
const Recipe=preload("res://agent/recipe.gd")
const Exporter=preload("res://agent/exporter.gd")
const Meter=preload("res://agent/pose-meter.gd")
const Compare=preload("res://agent/compare.gd")
const Capture=preload("res://agent/design-capture.gd")
var camera: Camera3D
var source: String
var target: String

func _initialize() -> void:
    run.call_deferred()

func check(label: String) -> bool:
    var input:=source.path_join(label)
    var dest:=target.path_join(label)
    var spec:=Recipe.resolve("--recipe",input.path_join("recipe.json"))
    if spec.is_empty() or spec.outfit.head!="anime" or DirAccess.make_dir_recursive_absolute(dest)!=OK:
        push_error("Invalid recipe or missing design "+label)
        return false
    var actor=Hero.instantiate()
    root.add_child(actor)
    actor.set_process(false)
    var draft:=label.begins_with("try")
    if not Recipe.apply(actor,spec) or not Exporter.check(actor,spec.outfit):
        actor.free()
        push_error("Cannot equip "+label)
        return false
    var meter:=Meter.new()
    var metrics:=meter.measure(actor)
    var report:={"engine":Engine.get_version_info().string,"input":spec,"metrics":metrics,
        "issues":metrics.issues,"images":[],"art_approval":"pending","identity_approval":"pending"}
    var ok: bool=metrics.issues.is_empty()
    var headless:=DisplayServer.get_name()=="headless"
    if ok and headless and not draft:
        ok=Exporter.save(actor,dest,spec)
        if not ok:
            report.issues.append("scene reload")
    if ok and not headless:
        var capture:=Capture.new()
        capture.setup(actor,root,camera,dest)
        var ref:=Compare.read_index(source.path_join("view.json"))
        await capture.gallery(ref,draft)
        await capture.masks()
        report.images=capture.images
        report.gpu=RenderingServer.get_video_adapter_name()
        report.issues.append_array(capture.errors)
        ok=capture.errors.is_empty()
        if label!="try0":
            var first:=target.path_join("try0/face0.png")
            if FileAccess.file_exists(first):
                report.difference=Compare.difference(Image.load_from_file(first),Image.load_from_file(dest.path_join("face0.png")),
                    dest.path_join("difference.png"))
    var triangles:=0
    for part in actor.worn.values():
        triangles+=int(part.mesh.get_meta("near_triangles",0))
    report.summary={"case":label,"status":"measured" if ok else "failed","images":report.images.size(),
        "samples":metrics.frames,"foot_mm":metrics.worst_foot_mm,"triangles":triangles,"bones":actor.rig.get_bone_count()}
    print("DESIGN_REPORT ",JSON.stringify(report.summary))
    actor.free()
    return Compare.write(dest.path_join("headless.json" if headless else "report.json"),report) and ok

func run() -> void:
    var args:=OS.get_cmdline_user_args()
    if args.size()<2 or args.size()>16:
        quit(2)
        return
    for label in args:
        if not Recipe.safe_label(label):
            quit(2)
            return
    source=ProjectSettings.globalize_path("res://../characters/"+args[0]).simplify_path()
    target=ProjectSettings.globalize_path("res://../results/"+args[0]).simplify_path()
    if DisplayServer.get_name()!="headless":
        camera=Camera3D.new()
        root.add_child(camera)
        var env:=Environment.new()
        env.background_mode=Environment.BG_COLOR
        env.background_color=Color("192338")
        camera.environment=env
        camera.current=true
        var sun:=DirectionalLight3D.new()
        root.add_child(sun)
        sun.look_at(-Capture.DEFAULT)
        sun.light_energy=1.24
        sun.light_color=Color("e5edff")
    var success:=true
    for label in args.slice(1):
        if await check(label)!=true:
            success=false
    print("DESIGN_REVIEW_OK" if success else "DESIGN_REVIEW_FAILED")
    quit(0 if success else 1)

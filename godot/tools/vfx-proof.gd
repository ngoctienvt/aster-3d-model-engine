extends SceneTree

const BASE = "res://assets/cultivation-together/vfx/"
const TIMES = {"breakthrough":.62,"slash":.4,"dart":.7,"storm":.8,"guard":.3,"pull":.3,"quake":.8,"mend":.3,"ward":.3,"vow":.3}
var completed := 0

func _initialize():
    call_deferred("run")

func run():
    if DisplayServer.get_name() == "headless":
        var total := 0
        for folder in DirAccess.get_directories_at(BASE):
            for file in DirAccess.get_files_at(BASE+folder):
                if not file.ends_with(".tscn"): continue
                var effect = load(BASE+folder+"/"+file).instantiate()
                root.add_child(effect)
                total += 1
                effect.finished.connect(func(): completed += 1)
                effect.play({"speed":4.})
                for step in 180:
                    if effect.is_queued_for_deletion(): break
                    effect._process(1./60.)
                if completed != total:
                    push_error(file)
                    quit(1)
                    return
        print("finished ",completed,"/",total)
        quit(0 if total>0 else 1)
        return
    root.get_node("Simulation").call("StartOffline",72,128)
    var world = load("res://main.tscn").instantiate()
    root.add_child(world)
    current_scene = world
    for frame in 6: await process_frame
    world.process_mode = Node.PROCESS_MODE_DISABLED
    for layer in world.find_children("*","CanvasLayer",true,false): layer.visible = false
    for control in world.find_children("*","Control",true,false): control.hide()
    var pivot = world.get_node("CameraPivot")
    var camera = pivot.get_node("Camera3D")
    camera.size = 32.
    var origin: Vector3 = pivot.position + Vector3(9,0,9)
    print("pivot ",pivot.position," seed 72 "," size ",camera.size)
    for key in TIMES:
        var folder := "cultivation" if key == "breakthrough" else "skills"
        var effect = load(BASE+folder+"/"+key+".tscn").instantiate()
        world.add_child(effect)
        var target := Vector3(4.8,0,-3.6)
        var focus := origin+Vector3(-1.6,0,1.6)
        if key in ["storm","mend","dart"]: focus -= target if key!="dart" else target*.82
        if key=="slash": focus -= target*.4
        effect.position = focus
        pivot.position = focus + (target if key in ["storm","mend"] else target*.5 if key=="dart" else target*.25 if key=="slash" else Vector3.ZERO)
        effect.play({"target":target,"paused":true,"radius_cells":3.})
        effect.draw_at(TIMES[key])
        for frame in 3: await RenderingServer.frame_post_draw
        var image := root.get_texture().get_image()
        if image.save_png(OS.get_cmdline_user_args()[0]+"/"+key+".png") != OK: quit(1); return
        effect.free()
    quit()

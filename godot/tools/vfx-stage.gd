extends SceneTree

const BASE = "res://assets/cultivation-together/"
var report := {"issues": [], "scenes": {}}
var camera: Camera3D
var focus: Vector3
var folder := OS.get_cmdline_user_args()[0]

func _initialize():
    run.call_deferred()

func snap(label: String):
    await RenderingServer.frame_post_draw
    await RenderingServer.frame_post_draw
    var image := root.get_texture().get_image()
    if image.save_png(folder + "/" + label + ".png") != OK: report.issues.append(label)

func seek(effect, fraction):
    if effect.has_method("paint"):
        effect.age = fraction * effect.duration
        effect.paint()
    else:
        effect.draw_at(fraction if effect.get("geo") != null else fraction * effect.duration)

func run():
    change_scene_to_file("res://main.tscn")
    for tick in 30: await process_frame
    var actors = current_scene.find_children("Actor*", "Node3D", true, false).filter(func(node): return node.has_node("Rig"))
    camera = root.get_camera_3d()
    if actors.size() < 3 or not camera:
        quit(2)
        return
    current_scene.process_mode = Node.PROCESS_MODE_DISABLED
    focus = actors[0].global_position
    camera.keep_aspect = Camera3D.KEEP_WIDTH
    camera.global_rotation_degrees = Vector3(-45,45,0)
    camera.size = 48.
    camera.global_position = focus + camera.global_basis.z * 48.
    var stage := Node3D.new()
    current_scene.add_child(stage)
    stage.global_position = focus
    var names = ["ct_well", "ct_stove", "ct_store"]
    for index in 3:
        var house = load(BASE + names[index] + ".glb").instantiate()
        stage.add_child(house)
        house.position = Vector3(-9 + index*5,0,-8-index*3)
    for tick in 5: await RenderingServer.frame_post_draw
    await snap("stage")
    for group in ["skills","boss","combat","telegraph","cultivation","world","acs_boss","acs_fabao"]:
        for file in DirAccess.get_files_at(BASE+"vfx/"+group):
            if not file.ends_with(".tscn"): continue
            var key = group+"-"+file.get_basename()
            var scene = load(BASE+"vfx/"+group+"/"+file)
            var effect = scene.instantiate()
            stage.add_child(effect)
            effect.play({"target":Vector3(2.8,1.4,-2.8),"quality":2})
            effect.set_process(false)
            var counts = []
            var times = [.18,.52,.82]
            if effect.get("tail") != null and effect.tail > 0.: times = [.24,.86,1.+.4*effect.tail/effect.duration]
            for index in 3:
                seek(effect,times[index])
                var total = 0
                var parts = effect.find_children("*","MeshInstance3D",true,false)
                if effect is MeshInstance3D: parts.append(effect)
                for part in parts:
                    for surface in part.mesh.get_surface_count():
                        var arrays = part.mesh.surface_get_arrays(surface)
                        total += (arrays[Mesh.ARRAY_INDEX].size() if arrays[Mesh.ARRAY_INDEX] != null else arrays[Mesh.ARRAY_VERTEX].size())/3
                counts.append(total)
                if total == 0: report.issues.append(key)
                await snap(key+str(index))
            report.scenes[key] = [counts,effect.duration,times]
            effect.free()
            var finished_count = [0]
            for cycle in 100:
                var sample = scene.instantiate()
                stage.add_child(sample)
                sample.finished.connect(func(): finished_count[0]+=1)
                sample.play({"speed":[1.,2.,4.][cycle%3],"quality":cycle%3,"reduced_motion":cycle%2==0})
                sample._process(200.)
                if not sample.is_queued_for_deletion(): report.issues.append(key+" cleanup")
            await process_frame
            if finished_count[0]!=100 or stage.get_child_count()!=3: report.issues.append(key+" finished")
        print("GROUP ",group," count=",report.scenes.size()," issues=",report.issues.size())
    FileAccess.open(folder+"/report.json",FileAccess.WRITE).store_string(JSON.stringify(report))
    quit()

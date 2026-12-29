extends SceneTree

const Recipe = preload("res://agent/recipe.gd")
const Exporter = preload("res://agent/exporter.gd")
var camera := Camera3D.new()
var directory: String
var failed := false

func _initialize() -> void:
    run.call_deferred()

func check(valid: bool, message: String) -> void:
    if not valid:
        push_error(message)
        failed = true

func capture(label: String, angle: Vector3, size: float) -> Image:
    camera.size = size
    camera.rotation_degrees = angle
    camera.position = Vector3.UP*.86+camera.basis.z*48.
    await RenderingServer.frame_post_draw
    await RenderingServer.frame_post_draw
    var image := root.get_texture().get_image()
    check(image.save_png(directory.path_join(label+".png"))==OK,label)
    return image

func measure(actor, label: String) -> void:
    var total := 0
    var error := 0.
    for part in actor.find_children("*","MeshInstance3D",true,false):
        for surface in part.mesh.get_surface_count():
            var arrays: Array = part.mesh.surface_get_arrays(surface)
            total += arrays[Mesh.ARRAY_INDEX].size()/3
            var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
            var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
            check(weights.size()==4*arrays[Mesh.ARRAY_VERTEX].size(),"weights")
            for index in range(0,weights.size(),4):
                var amount := 0.
                for offset in 4:
                    check(bones[index+offset]>=0 and bones[index+offset]<part.skin.get_bind_count() and weights[index+offset]>=0.,"bind")
                    amount += weights[index+offset]
                error = maxf(error,absf(amount-1.))
    print(label," triangles=",total," bones=",actor.rig.get_bone_count()," weight_error=",error)
    var limits: Array = {"full":[124426,124426],"near":[4000,8000],"far":[1000,2000]}[label]
    check(total>=limits[0] and total<=limits[1] and error<.001 and actor.rig.get_bone_count()==80,label)

func run() -> void:
    var args := OS.get_cmdline_user_args()
    directory = args[1]
    var spec = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.keep_aspect = Camera3D.KEEP_WIDTH
    camera.environment = Environment.new()
    camera.environment.background_mode = Environment.BG_COLOR
    camera.environment.background_color = Color("d4bc8b")
    camera.environment.tonemap_exposure = .62
    camera.environment.tonemap_mode = Environment.TONE_MAPPER_REINHARDT
    camera.environment.tonemap_white = 2.0
    root.add_child(camera)
    var sun := DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-48,-35,0)
    sun.light_energy = 1.4
    root.add_child(sun)
    for label in ["full","near","far"]:
        var path: String = "res://character/lyra.tscn" if label=="full" else directory.path_join(label+".scn")
        var actor = load(path).instantiate()
        root.add_child(actor)
        if label=="full":
            check(Recipe.apply(actor,spec),"recipe")
        actor.set_process(false)
        check(Exporter.check(actor,spec.outfit),"rig/slots")
        measure(actor,label)
        for clip in ["Idle","Walk","Slash"]:
            check(actor.player.has_animation(clip),clip)
            actor.player.play(clip,0.)
            actor.player.pause()
            actor.player.seek(0.,true)
            var poses := []
            for bone in actor.rig.get_bone_count():
                poses.append(actor.rig.get_bone_pose(bone))
            var delta := 0.
            for step in range(1,13):
                actor.player.seek(actor.player.current_animation_length*step/13.,true)
                for bone in poses.size():
                    var pose: Transform3D = actor.rig.get_bone_pose(bone)
                    delta = maxf(delta,pose.basis.orthonormalized().get_rotation_quaternion().angle_to(poses[bone].basis.orthonormalized().get_rotation_quaternion()))
            check(delta>.001,clip+" static")
            print(label," ",clip," max_rad=",delta)
            actor.player.seek(actor.player.current_animation_length*(.24 if clip=="Walk" else .4),true)
            await capture(label+clip,Vector3(0,25,0) if clip!="Idle" else Vector3.ZERO,2.25)
            if clip=="Idle":
                await capture(label+"iso",Vector3(-45,45,0),2.25)
                await capture(label+"play",Vector3(-45,45,0),root.size.x/40.)
            if clip=="Slash":
                await capture(label+"back",Vector3(0,150,0),2.25)
        actor.player.play("Idle",0.)
        actor.player.pause()
        actor.player.seek(.2,true)
        var previous: Image
        for dye in ["277568","426593","ae562e"]:
            var dyes: Dictionary = spec.dyes.duplicate()
            dyes.fabric = dye
            check(actor.set_dyes(dyes),dye)
            var image := await capture(label+dye,Vector3.ZERO,2.25)
            if previous:
                check(image.get_data()!=previous.get_data(),"unchanged "+dye)
            previous = image
        actor.free()
    quit(1 if failed else 0)

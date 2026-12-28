extends SceneTree
# Use a 3D head-relative camera. The reference picture never enters the game viewport.
const Hero = preload("res://character/lyra.tscn")
const Recipe = preload("res://agent/recipe.gd")
const BASE := "res://../results/shorekeeper-review"
var actor = Hero.instantiate()
var camera := Camera3D.new()
var key := DirectionalLight3D.new()
var out := ProjectSettings.globalize_path(BASE).simplify_path()
var files := {}
var failures := 0

func _initialize() -> void:
    run.call_deferred()

func shot(label: String, angle: float, framing: String) -> void:
    actor.rotation.y = angle
    var rig: Skeleton3D=actor.rig
    rig.force_update_all_bone_transforms()
    camera.projection=Camera3D.PROJECTION_ORTHOGONAL
    var aim:= Vector3(0.,.85,0.)
    if framing=="face":
        var joint:=rig.find_bone("Head")
        var frame:=rig.global_transform*rig.get_bone_global_pose(joint)*rig.get_bone_global_rest(joint).affine_inverse()
        # Match the approximate eye line and head scale of the supplied crop.
        var scale_y:=frame.basis.y.length()
        camera.size=496./1550.*scale_y
        aim=frame*Vector3(0.,1.5957+12./1550.,.064)
        aim.x-=19./1550.*scale_y
    elif framing=="upper":
        camera.size=.79
        aim.y=1.354
    else:
        camera.size=1.96
    camera.position=aim+Vector3(0,0,3.)
    camera.look_at(aim)
    for frame in 4:
        await RenderingServer.frame_post_draw
    var img:=root.get_texture().get_image()
    if not img or img.is_empty() or img.save_png(out.path_join(label+".png"))!=OK:
        push_error("Cannot capture "+label)
        failures+=1
    else:
        files[label]=str(img.get_size())

func run() -> void:
    var args:=OS.get_cmdline_user_args()
    if DisplayServer.get_name()=="headless" or args.size()!=1 or args[0] not in ["before","work","final"]:
        quit(2)
        return
    var spec := Recipe.resolve("--recipe",out.path_join("before.json")) if args[0]=="before" else Recipe.resolve("--preset","shorekeeper")
    out=out.path_join(args[0])
    if DirAccess.make_dir_recursive_absolute(out)!=OK:
        quit(1)
        return
    root.add_child(actor)
    root.add_child(camera)
    root.add_child(key)
    camera.current=true
    var env:=Environment.new()
    env.background_mode=Environment.BG_COLOR
    env.background_color=Color("05070c")
    camera.environment=env
    root.mesh_lod_threshold=.1
    key.light_color=Color("e5edff")
    key.light_energy=1.24
    key.look_at(Vector3(.34,-.55,-.86),Vector3.UP)
    actor.player.stop()
    actor.rig.reset_bone_poses()
    actor.set_process(false)
    if not Recipe.apply(actor,spec) or not actor.mix_expression({}):
        push_error("Missing Shorekeeper wardrobe")
        quit(1)
        return
    await shot("portrait",0.,"face")
    await shot("quarter",.58,"upper")
    await shot("side",-1.26,"upper")
    await shot("back",2.92,"full")
    await shot("front",.04,"full")
    if args[0]=="final":
        for i in 4:
            var poses := [{"BlinkLeft":1.,"Smile":.55},{"Surprised":.73},{"JoyfulEyes":1.,"Smile":.71},{"Sad":.64}]
            if not actor.mix_expression(poses[i],Vector2(.23,.08)):
                failures+=1
            await shot("pose"+str(i),0.,"face")
        actor.mix_expression({})
        var clips := ["Idle","Walk","Salute","Run","Cast"]
        for i in clips.size():
            actor.player.play(clips[i])
            actor.player.pause()
            actor.player.seek(actor.player.current_animation_length*.28,true)
            await shot("motion"+str(i),[-.21,.64,.14,-.87,.38][i],"full")
    var report:=FileAccess.open(out.path_join("report.json"),FileAccess.WRITE)
    if not report:
        quit(1)
        return
    report.store_string(JSON.stringify({"gpu":RenderingServer.get_video_adapter_name(),"engine":Engine.get_version_info().string,
        "files":files,"failures":failures,"spec":spec},"  "))
    report.close()
    print("PORTRAIT views=",files.size()," failed=",failures)
    actor.free()
    key.free()
    camera.free()
    quit(1 if failures else 0)

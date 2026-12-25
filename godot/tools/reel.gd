extends RefCounted
# Render fixed-time frames from the live Godot rig. No image warping or generated in-betweens.
const Recipe=preload("res://agent/recipe.gd")
const FPS:=30
const COUNT:=300

static func render(room: Node3D, args: PackedStringArray) -> int:
    if not OS.has_feature("editor") or DisplayServer.get_name()=="headless" or args.size()!=4:
        push_error("Use --capture reel --preset wolf or --capture reel --recipe <path> with a GPU")
        return 2
    var spec:=Recipe.resolve(args[2],args[3])
    var actor=room.actor
    if spec.is_empty() or not Recipe.apply(actor,spec):
        return 2
    var dir:=ProjectSettings.globalize_path("res://../.build/reel/").simplify_path()
    if DirAccess.make_dir_recursive_absolute(dir)!=OK:
        return 1
    room.get_viewport().mesh_lod_threshold=.18
    room.get_viewport().msaa_3d=Viewport.MSAA_4X
    actor.set_process(false)
    actor.player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    actor.player.play("Idle")
    actor.player.seek(.1,true)
    room.stage.pivot=.5
    room.stage.pitch=.025
    var dt:=1./FPS
    for i in range(-12,COUNT):
        var sec:=maxf(0.,i*dt)
        if i==72:
            actor.player.play("Walk",.36)
        if i==237:
            actor.player.play("Idle",.38)
        # Portrait, full stride from both sides and the rear, then a settled full view.
        actor.rotation.y=-.37+.72*smoothstep(0.,2.24,sec)+TAU*smoothstep(2.4,8.26,sec)
        room.stage.zoom=.88*(1.-smoothstep(1.02,2.59,sec))
        room.stage.target_zoom=room.stage.zoom
        actor.player.advance(dt)
        actor._process(dt)
        room.stage._process(dt)
        await RenderingServer.frame_post_draw
        if i<0:
            continue
        var image: Image=room.get_viewport().get_texture().get_image()
        if image==null or image.is_empty() or image.save_png(dir.path_join("%04d.png"%i))!=OK:
            push_error("Could not save frame "+str(i))
            return 1
        if i%60==0:
            print("REEL_FRAME ",i," ",image.get_size())
    print("REEL_OK ",COUNT," @ ",FPS," ",dir)
    return 0

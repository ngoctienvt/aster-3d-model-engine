extends RefCounted
const Recipe=preload("res://agent/recipe.gd")
const COMMON:=["Idle","Walk","Jog","Run","TurnLeft","TurnRight","Guard","Slash","Thrust","Combo","Block","Dodge","Hit","Charge","Cast","StaffGuard"]
static func render(room,args: PackedStringArray) -> int:
    if args.size()!=4 or DisplayServer.get_name()=="headless":
        return 2
    var a=room.actor
    if not Recipe.apply(a,Recipe.resolve(args[2],args[3])):
        return 2
    var dir:=ProjectSettings.globalize_path("res://../.build/"+args[1]).simplify_path()
    if DirAccess.make_dir_recursive_absolute(dir)!=OK:
        return 1
    a.set_process(false)
    var player: AnimationPlayer=a.player
    player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    room.stage.pivot=.5
    room.stage.pitch=.045
    var all:=args[1]=="library"
    var clips:=Array(player.get_animation_list()) if all else COMMON+["CupSequence"]
    if not a.equip("offhand",""):
        return 1
    var frame:=0
    var index:={}
    for key in clips:
        var cup: bool=key=="CupSequence"
        var demo
        var weapon := "staff" if key=="StaffGuard" else "dagger"
        if cup or key in ["Drink","PickUp","SetDown","Melee_Hook","Punch_Jab","Punch_Cross"]:
            weapon=""
        if not a.equip("weapon",weapon):
            return 1
        a.rotation.y=-.67 if cup else .6
        if cup:
            player.play("Idle")
            player.advance(.1)
            demo=preload("res://studio/cup-demo.gd").new()
            demo.setup(a)
            if not demo.play():
                return 1
        elif all:
            player.play(key)
            player.pause()
        else:
            a.play_clip(key)
        var count:=3 if all else 99 if cup else ceili(player.current_animation_length*30.)
        index[key]=[frame,count]
        for j in count:
            if all:
                a.rotation.y=[.56,-.85,1.55][j]
                player.seek(player.current_animation_length*[.18,.46,.72][j],true)
            else:
                player.advance(1./30.)
                a._process(1./30.)
            room.stage._process(1./30.)
            if cup:
                var h: float=a.rig.scale.y
                room.camera.position=Vector3(-.78,1.49,3.32)*h
                room.camera.look_at(Vector3(.01,1.29,.17)*h)
            await RenderingServer.frame_post_draw
            var image: Image=room.get_viewport().get_texture().get_image()
            if all:
                image.resize(288,180,Image.INTERPOLATE_LANCZOS)
            if image.save_jpg(dir.path_join("%04d.jpg"%frame),.96)!=OK:
                return 1
            frame+=1
        print("REVIEW ",key," ",frame)
        if cup:
            if demo.playing or not a.prop.last_error.is_empty():
                return 1
            demo.stop()
    var file:=FileAccess.open(dir.path_join("index.json"),FileAccess.WRITE)
    if not file:
        return 1
    file.store_line(JSON.stringify(index))
    print("REVIEW_OK ",frame)
    return 0

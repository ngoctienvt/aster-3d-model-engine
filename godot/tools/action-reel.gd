extends RefCounted
const Recipe=preload("res://agent/recipe.gd")
const SHOTS := ["Idle","Run","Guard","Slash","Thrust","Combo","Block","Dodge","Charge","Cast","WalkGuard","StaffGuard","Drink","PickUp","TurnLeft","Draw"]
static func render(room: Node3D,args: PackedStringArray) -> int:
    var hero=room.actor
    if args.size()!=4 or not Recipe.apply(hero,Recipe.resolve(args[2],args[3])):
        return 2
    var sheet := args[1]=="poses"
    var dir := ProjectSettings.globalize_path("res://../.build/"+args[1]).simplify_path()
    if DirAccess.make_dir_recursive_absolute(dir)!=OK:
        return 1
    room.stage.pivot=.5
    room.stage.pitch=.035
    hero.set_process(false)
    hero.player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    var frame := 0
    for key in SHOTS if sheet else ["WalkGuard","Guard","Slash","Thrust","Combo","Block","Focus","Charge","Cast","Release","StaffGuard"]:
        if key=="StaffGuard":
            hero.equip("weapon","staff")
        if key=="Drink":
            hero.equip("weapon","")
        hero.rotation.y=.52 if sheet else .63
        if not sheet and key=="StaffGuard":
            room.stage.zoom=0.
        if sheet:
            hero.player.play(key)
        else:
            hero.play_clip(key)
        var count := 3 if sheet else ceili(hero.player.current_animation_length*30.)
        for j in count:
            if sheet:
                hero.player.seek(hero.player.current_animation_length*[.17,.46,.73][j],true)
            else:
                hero.player.advance(1./30.)
                hero._process(1./30.)
            room.stage._process(1./30.)
            await RenderingServer.frame_post_draw
            var image: Image=room.get_viewport().get_texture().get_image()
            if sheet:
                image.resize(288,180,Image.INTERPOLATE_LANCZOS)
            if image.save_png(dir.path_join("%04d.png"%frame))!=OK:
                return 1
            frame+=1
        print("RENDER ",key," ",frame)
    return 0

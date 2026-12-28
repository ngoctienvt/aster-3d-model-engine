extends RefCounted
# Reproducible GPU samples. Both lighting and time are controlled by the caller.
const Slots = preload("res://character/slots.gd")
const YAW := [0,34,86,132,180,223,278,331]

static func shoot(room: Node3D, args: PackedStringArray) -> void:
    var hero = room.actor
    var tree := room.get_tree()
    var camera: Camera3D = room.camera
    if args.size()>=2 and args[1] in ["everyday","library"]:
        tree.quit(await preload("res://tools/motion-review.gd").render(room,args))
        return
    if args.size()>=2 and args[1] in ["poses","actions"]:
        tree.quit(await preload("res://tools/action-reel.gd").render(room,args))
        return
    if "reel" in args:
        var code: int=await preload("res://tools/reel.gd").render(room,args)
        tree.quit(code)
        return
    var prefix := ProjectSettings.globalize_path("res://../shots/")
    if DirAccess.make_dir_recursive_absolute(prefix)!=OK:
        tree.quit(2)
        return
    if "mounts" in args:
        await mounts(room,prefix)
        return
    if "grips" in args:
        await grips(room,prefix)
        return
    if "lineup" in args:
        await preload("res://tools/lineup.gd").render(room,prefix)
        return
    if "gallery" in args:
        await gallery(room,prefix,args)
        return
    for preset in Slots.PRESETS:
        if preset in args:
            hero.fit(Slots.profile(preset))
            hero.dress(Slots.outfit(preset))
            hero.set_dyes(Slots.palette(preset))
    var clip := "Walk" if "walk" in args else ("Salute" if "salute" in args else "Idle")
    if "from-image" in args:
        var packed = ResourceLoader.load(ProjectSettings.globalize_path("res://../results/ngoc-lan/character.tscn"))
        if packed==null:
            tree.quit(1)
            return
        hero.free()
        hero = packed.instantiate()
        room.add_child(hero)
    hero.set_process(false)
    hero.player.play(clip)
    hero.player.pause()
    camera.fov = 21.45
    camera.position = Vector3(0,.89,5.11)
    camera.rotation = Vector3.ZERO
    if "half" in args:
        camera.position = Vector3(0,1.36,2.5)
    elif "head" in args:
        camera.position = Vector3(0,1.596,1.52)
        camera.fov = 14.
    var count := 8 if "angles" in args or "walk" in args or "test" in args else 4
    for i in count:
        var at := float(i)/count if "walk" in args else (.42 if "salute" in args else .17)
        var angle: float = YAW[i] if "angles" in args else [0,38,84,168][i%4]
        if "walk" in args:
            angle = 21.0 if i<4 else 83.0
        if "test" in args:
            hero.dress(Slots.outfit("tide" if i%2==0 else "dawn"))
            angle = [0,0,45,45,105,105,180,180][i]
            at = 0.35 if i%2==1 else 0.63
        if "lights" in args:
            angle = 12 if i!=3 else 177
            room.stage.lighting(i%3)
        if "shape" in args:
            angle = 5.0
            var level := [-.8,0.,.96,0.][i] as float
            hero.fit({"Frame":level,"Cheeks":level})
            if i==3:
                hero.dress(Slots.outfit("base"))
        hero.rotation.y = deg_to_rad(angle)
        hero.blink(1. if "blink" in args else 0.)
        hero.player.seek(hero.player.current_animation_length*at,true)
        for frame in 4:
            await RenderingServer.frame_post_draw
        var img := room.get_viewport().get_texture().get_image()
        var filename := prefix+"frame-%02d.png"%i
        if img.save_png(filename)!=OK:
            tree.quit(1)
            return
    print("CAPTURE_OK ",count," ",clip)
    tree.quit()

static func gallery(room: Node3D, prefix: String, args: PackedStringArray) -> void:
    var hero = room.actor
    var recipe = preload("res://agent/recipe.gd")
    hero.set_process(false)
    hero.player.play("Walk" if "walk" in args else "Idle")
    hero.player.pause()
    for key in Slots.PRESETS:
        if not recipe.apply(hero,recipe.resolve("--preset",key)):
            push_error("Invalid preset "+key)
            room.get_tree().quit(1)
            return
        for mode in ["full","head","side","back"]:
            if "quick" in args and mode in ["side","back"]:
                continue
            hero.rotation.y = {"full":.08,"head":.24,"side":1.49,"back":3.04}[mode]
            hero.player.seek(.14 if "walk" in args else .77,true)
            hero.blink(1. if "blink" in args else 0.)
            room.stage.zoom = .97 if mode=="head" else 0.
            room.stage.update_view()
            for frame in 4:
                await RenderingServer.frame_post_draw
            var img := room.get_viewport().get_texture().get_image()
            if img.save_png(prefix+key+"-"+mode+("-blink" if "blink" in args else "")+".png")!=OK:
                room.get_tree().quit(1)
                return
    print("GALLERY_OK ",Slots.PRESETS.size())
    room.get_tree().quit()

static func grips(room: Node3D, prefix: String) -> void:
    var hero = room.actor
    var cam: Camera3D = room.camera
    var rig: Skeleton3D = hero.rig
    hero.rotation.y = 0.
    hero.set_process(false)
    hero.player.play("Idle")
    hero.player.pause()
    hero.player.seek(.77,true)
    hero.equip("arms","bracers")
    for slot in ["weapon","offhand"]:
        var side := -1. if slot=="weapon" else 1.
        for weapon in Slots.OPTIONS[slot]:
            if weapon=="":
                continue
            hero.equip(slot,weapon)
            var wrist := rig.get_bone_global_pose(rig.find_bone("WristR" if side<0. else "WristL"))
            var at := wrist*Vector3(-side*.02,-.072,.02)
            cam.position = at+Vector3(side*.38,-.24,.59)
            cam.look_at(at)
            for i in 3:
                await RenderingServer.frame_post_draw
            if room.get_viewport().get_texture().get_image().save_png(prefix+"grip-"+weapon+".png")!=OK:
                room.get_tree().quit(1)
                return
    print("GRIPS_OK")
    room.get_tree().quit()

static func mounts(room: Node3D, prefix: String) -> void:
    var hero=room.actor
    var cam: Camera3D = room.camera
    hero.set_process(false)
    for slot in ["wings","quiver"]:
        for hair in ["cascade","ponytail"]:
            hero.equip("hair",hair)
            hero.equip("back",slot)
            hero.equip("train","")
            hero.player.play("Walk")
            hero.player.pause()
            cam.position=Vector3(0,1.29,3.4)
            cam.rotation=Vector3.ZERO
            for i in 3:
                hero.rotation.y=[1.49,2.45,3.11][i]
                hero.player.seek(.17+i*.25,true)
                for j in 3:
                    await RenderingServer.frame_post_draw
                var img:=room.get_viewport().get_texture().get_image()
                if img.save_png(prefix+slot+"-"+hair+"-"+str(i)+".png")!=OK:
                    room.get_tree().quit(1)
                    return
    print("MOUNTS_OK")
    room.get_tree().quit()

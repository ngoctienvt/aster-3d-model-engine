extends SceneTree
const Recipe = preload("res://agent/recipe.gd")
const Hero = preload("res://character/lyra.tscn")
var failed := 0
func _initialize() -> void:
    run.call_deferred()

func check(ok: bool, detail: String) -> void:
    if not ok:
        failed += 1
        push_error(detail)

func run() -> void:
    var actor = Hero.instantiate()
    root.add_child(actor)
    var player: AnimationPlayer=actor.player
    var rig: Skeleton3D=actor.rig
    var clips := player.get_animation_list()
    print("AVAILABLE ",clips.size())
    check(clips.size()>=101,"Incomplete bake")
    for key in ["Run","Guard","Slash","Thrust","Cast","Dodge","Hit","Combo","Carry","Drink"]:
        check(actor.player.has_animation(key),"Missing "+key)
    var result := {}
    for preset in ["wolf","warden","tiny","sage"]:
        player.stop()
        rig.reset_bone_poses()
        check(Recipe.apply(actor,Recipe.resolve("--preset",preset)),preset)
        check(actor.equip("offhand","") and actor.equip("weapon","staff"),"equip")
        var walk_drift := 0.
        player.play("Walk")
        player.pause()
        var start := Vector3.ZERO
        for side in ["L","R"]:
            for i in 49:
                var phase := i/96.+(.5 if side=="R" else 0.)
                player.seek(player.current_animation_length*phase,true)
                var sole := rig.transform*rig.get_bone_global_pose(rig.find_bone("Foot"+side)).origin
                sole.z+=actor.walk_speed()*player.current_animation_length*i/96.
                if i==0:
                    start=sole
                walk_drift=maxf(walk_drift,1000.*Vector2(sole.x-start.x,sole.z-start.z).length())
        print("WALK_SUPPORT ",preset," ",walk_drift)
        check(walk_drift<20.,preset+" walk slide")
        var floor_mm := 0.
        var grip_mm := 0.
        var slide_mm := 0.
        var frames := 0
        var worst := ""
        for key in clips:
            var planted: bool = key in actor.Actions.PLANTED
            var samples := ceili(player.get_animation(key).length*60.) if planted else 21
            player.play(key)
            player.pause()
            var first := {}
            for j in samples+1:
                player.seek(player.current_animation_length*j/samples,true)
                frames+=1
                for i in rig.get_bone_count():
                    check(rig.get_bone_global_pose(i).is_finite(),key+" nonfinite")
                if planted:
                    for side in ["L","R"]:
                        var p := rig.transform*rig.get_bone_global_pose(rig.find_bone("Foot"+side)).origin
                        if j==0:
                            first[side]=p
                        slide_mm=maxf(slide_mm,1000.*Vector2(p.x-first[side].x,p.z-first[side].z).length())
                if key=="Dodge" and preset=="wolf":
                    for tip in ["Brush8","Silk6"]:
                        var h := rig.transform*rig.get_bone_global_pose(rig.find_bone(tip)).origin
                        check(h.y>=0.,"floor "+tip)
                if key=="StaffGuard":
                    var a := rig.get_bone_global_pose(rig.find_bone("WristR"))
                    var b := rig.get_bone_global_pose(rig.find_bone("WristL"))
                    var expected: Vector3=a*(actor.contacts.RIGHT+.38*actor.contacts.SHAFT.normalized())
                    grip_mm=maxf(grip_mm,expected.distance_to(b*actor.contacts.LEFT)*rig.scale.y*1000.)
                if key not in actor.Actions.FREE and key not in ["Walk","Idle","Salute","Run","Jog","Jump_Start","Jump_Land","NinjaJump_Start","NinjaJump_Land"]:
                    var y: float=actor.contacts.floor_height(rig,actor.worn)*rig.scale.y+rig.position.y
                    if absf(y)*1000.>floor_mm:
                        floor_mm=absf(y)*1000.
                        worst=key
        result[preset]={"frames":frames,"grounded_mm":floor_mm,"planted_drift_mm":slide_mm,"staff_mm":grip_mm,"walk_mm":walk_drift}
        print("MOTION ",preset," ",result[preset]," ",worst)
        check(grip_mm<10. and floor_mm<2. and slide_mm<20.,preset+" contact")
        for weapon in actor.contacts.LENGTH:
            check(actor.equip("weapon",weapon),"weapon "+weapon)
            for key in ["Guard","Slash","Thrust","Combo","HeavyCombo"]:
                player.play(key)
                player.pause()
                for i in 65:
                    player.seek(player.current_animation_length*i/65.,true)
                    var grip: Transform3D=actor.grip_transform(false)
                    var tip: Vector3=grip*Vector3(0,actor.contacts.LENGTH[weapon],0)
                    check(tip.y>0.,preset+" "+weapon+" "+key+" tip")
                if key=="Thrust":
                    player.seek(player.current_animation_length*.47,true)
                    check(actor.grip_transform(false).basis.y.normalized().z>.98,"thrust axis")
    var events := []
    actor.motion_event.connect(func(clip,event):events.append([clip,event]))
    check(not actor.play_clip("Missing"),"unknown")
    for repeat in 2:
        check(actor.play_clip("Combo"),"play")
        for i in 100:
            player.advance(.033)
    check(events.size()==6 and events[0]==["Combo","hit"],str(events))
    var log := FileAccess.open(ProjectSettings.globalize_path("res://../logs/motion-metrics.json").simplify_path(),FileAccess.WRITE)
    log.store_line(JSON.stringify(result,"  "))
    print("MOTION_TEST failures=",failed)
    actor.free()
    quit(int(failed>0))

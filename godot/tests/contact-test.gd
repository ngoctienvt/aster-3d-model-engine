extends SceneTree
const Recipe=preload("res://agent/recipe.gd")
const Demo=preload("res://studio/cup-demo.gd")
var actor=preload("res://character/lyra.tscn").instantiate()
var errors:=0
var seen: Array=[]

func _initialize() -> void:
    run.call_deferred()

func check(ok: bool,detail: String) -> void:
    if not ok:
        errors+=1
        if errors<10:
            push_error(detail)

func locomotion(key: String) -> float:
    var player: AnimationPlayer=actor.player
    var rig: Skeleton3D=actor.rig
    player.play(key)
    player.pause()
    var drift:=0.
    for side in ["L","R"]:
        var start:=Vector3.ZERO
        var left: bool=side=="L"
        var centre:=.25 if left!=(key=="TurnLeft") else .75
        var half:=.23
        if key=="Run":
            centre=.13 if left else .69
            half=.043
        elif key=="Jog":
            centre=.118 if left else .618
            half=.056
        for j in 31:
            var time:=(centre+half*(j/15.-1.))*player.current_animation_length
            player.seek(time,true)
            var ankle:=rig.transform*rig.get_bone_global_pose(rig.find_bone("Foot"+side)).origin
            ankle.z+=time*actor.movement_speed(key)
            if j==0:
                start=ankle
            drift=maxf(drift,Vector2(start.x-ankle.x,start.z-ankle.z).length()*1000.)
    return drift

func run() -> void:
    root.add_child(actor)
    actor.player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    actor.motion_event.connect(func(_k,e):seen.append(e))
    var player: AnimationPlayer=actor.player
    var rig: Skeleton3D=actor.rig
    for preset in ["wolf","warden","tiny","sage"]:
        player.stop()
        rig.reset_bone_poses()
        check(Recipe.apply(actor,Recipe.resolve("--preset",preset)),"apply")
        actor.equip("offhand","")
        var drift:={}
        for key in ["TurnLeft","TurnRight","Run","Jog"]:
            drift[key]=locomotion(key)
            check(drift[key]<20.,key+" drift "+str(drift[key]))
        player.play("Idle")
        player.advance(.4)
        var demo:=Demo.new()
        demo.setup(actor)
        var rest:=demo.cup.global_transform
        demo.cup.position.z+=5.
        check(not demo.play(),"accepted distant item")
        demo.cup.global_transform=rest
        seen.clear()
        check(demo.play(),preset+" start "+actor.prop.last_error)
        var grip:=0.
        var mouth:=INF
        var held:=0
        for i in 240:
            actor.rotation.y=.85*sin(PI*i/239.)
            player.advance(1./60.)
            if actor.prop.held:
                held+=1
                grip=maxf(grip,demo.cup.global_position.distance_to(actor.grip_transform(true).origin)*1000.)
                if player.current_animation=="Drink":
                    var face:=rig.global_transform*rig.get_bone_global_pose(rig.find_bone("Head"))
                    var lip:=face*Vector3(.012,.026,.205 if preset=="wolf" else .125)
                    mouth=minf(mouth,lip.distance_to(demo.cup.global_transform*Vector3(0,.06,0))*1000.)
        print("CONTACT ",preset," ",drift," grip=",grip," lip=",mouth," held=",held," ",seen," ",actor.prop.last_error)
        check(held>100 and grip<10. and mouth<10. and seen==["grasp","sip","release"],preset+" sequence")
        check(demo.cup.global_transform.is_equal_approx(rest) and not actor.prop.active,"set down")
        player.play("Idle")
        player.advance(.5)
        check(demo.play(),"replay")
        player.advance(.55)
        actor.play_clip("Walk")
        check(demo.cup.global_transform.is_equal_approx(rest) and not actor.prop.active,"interrupt")
        demo.stop()
    actor.free()
    print("CONTACT_TEST errors=",errors)
    quit(int(errors!=0))

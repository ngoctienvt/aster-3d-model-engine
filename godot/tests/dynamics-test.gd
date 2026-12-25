extends SceneTree

const Recipe := preload("res://agent/recipe.gd")
const Hero := preload("res://character/lyra.tscn")
const Dynamics := preload("res://character/dynamics.gd")
var issues := 0
var tested := 0

func _initialize() -> void:
    run.call_deferred()

func check(pass_test: bool, issue: String) -> void:
    tested+=1
    if not pass_test:
        if issues<5:
            push_error(issue)
        issues+=1

func exercise(actor, rate: int) -> void:
    var delta:=1./rate
    var rig: Skeleton3D=actor.rig
    var sim=actor._follow
    sim.discard()
    var max_motion:={"tail":0.,"neck":0.}
    var jump:=0.
    actor.player.play("Walk")
    for i in rate*3:
        var t:=i*delta
        var step:=clampf((t-.32)*1.16,0.,1.)
        actor.position.x=.65*smoothstep(0.,1.,step)
        actor.rotation.y=1.42*smoothstep(0.,1.,step)
        if i==2*rate:
            actor.position.z+=4.
        actor.player.advance(delta)
        var original:={}
        for slot in Dynamics.CHAINS:
            var settings: Array=Dynamics.CHAINS[slot]
            var tip:=rig.find_bone(settings[0]+str(settings[1]))
            original[slot]=rig.get_bone_global_pose(tip).origin
        actor._process(delta)
        for slot in Dynamics.CHAINS:
            var settings: Array=Dynamics.CHAINS[slot]
            for k in range(1,int(settings[1])+1):
                var bone:=rig.find_bone(settings[0]+str(k))
                var pose:=rig.get_bone_global_pose(bone)
                var base:=rig.get_bone_global_pose(rig.get_bone_parent(bone))
                var length:=rig.get_bone_rest(bone).origin.length()
                check(pose.is_finite() and absf(pose.origin.distance_to(base.origin)-length)<.00001,"chain stretched "+slot)
            var tip:=rig.find_bone(settings[0]+str(settings[1]))
            var now:=rig.get_bone_global_pose(tip).origin
            var displacement:=now.distance_to(original[slot])
            if i==2*rate:
                jump=maxf(jump,displacement)
            else:
                max_motion[slot]=maxf(max_motion[slot],displacement)
    for slot in max_motion:
        check(max_motion[slot]>.01 and max_motion[slot]<.55,"inertial motion "+slot)
    check(jump<.06,"teleport did not reset")
    print("METRIC ",rate," Hz ",JSON.stringify(max_motion)," warp=",jump)

func run() -> void:
    var actor=Hero.instantiate()
    root.add_child(actor)
    actor.set_process(false)
    actor.player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    for prompt in ["Sói tuyết cao 176 cm","snow wolf","chiến binh sói có khăn quàng đỏ"]:
        var spec:=Recipe.resolve("--text",prompt)
        check(not spec.is_empty() and spec.outfit.head=="wolf" and spec.outfit.hair=="mane","wolf parser "+prompt)
        check(Recipe.apply(actor,spec) and actor.worn.has("tail") and actor.worn.has("neck"),"wolf fit")
    for rate in [30,60,120]:
        exercise(actor,rate)
    var spec:=Recipe.resolve("--text","Sói không đuôi, tháo khăn, bỏ vũ khí")
    check(Recipe.apply(actor,spec),"apply without gear")
    check(not actor.worn.has("tail") and not actor.worn.has("neck") and not actor.worn.has("weapon"),"removed")
    check(actor._follow.chains.is_empty(),"dynamics not reset")
    actor.free()
    print("DYNAMICS_COMPLETE checked=",tested," failed=",issues)
    quit(1 if issues else 0)

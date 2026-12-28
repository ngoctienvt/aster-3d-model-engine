extends SceneTree
# --script res://tests/limb-test.gd -- <absolute path to converted UAL .json.gz>
const Bake = preload("res://tools/action-baker.gd")
const Demo = preload("res://studio/cup-demo.gd")
const Recipe = preload("res://agent/recipe.gd")
const Human = preload("res://character/humanoid.gd")
var actor = preload("res://character/lyra.tscn").instantiate()
var rig: Skeleton3D
var player: AnimationPlayer
var failures := 0
var checks := 0
var fingers: Array[String] = []
var worst_floor := 0.

func _initialize() -> void:
    run.call_deferred()

func check(condition: bool, note: String) -> void:
    checks += 1
    if not condition:
        failures += 1
        if failures < 9:
            push_error(note)

func rotation(bone: String) -> Quaternion:
    return rig.get_bone_pose_rotation(rig.find_bone(bone))

func build_clips(data: Dictionary) -> void:
    var lib := AnimationLibrary.new()
    for bone: String in Human.PROFILE_MAP.values():
        if bone.left(-2) in ["Index","Middle","Ring","Little","Thumb"]:
            fingers.append(bone)
    check(fingers.size()==30,"finger coverage")
    for mode in ["all","L","R","none","partial"]:
        var raw: Dictionary=data.duplicate(true)
        for bone in fingers:
            if mode!="all" and not bone.ends_with(mode) and not (mode=="partial" and bone in ["Ring2L","Thumb3R"]):
                raw.tracks.erase(bone)
        check(Bake.valid(raw),"invalid "+mode)
        lib.add_animation(mode,Bake.build("Idle_Loop",raw,false))
    check(player.add_animation_library("hands",lib)==OK,"library")

func sample(key: String, phase:=.3) -> void:
    player.stop()
    rig.reset_bone_poses()
    player.play(key)
    player.pause()
    player.seek(player.current_animation_length*phase,true)

func verify_hands(clip: Animation, busy: String, label: String) -> void:
    for bone in fingers:
        var idx := clip.find_track("Rig:"+bone,Animation.TYPE_ROTATION_3D)
        var q := rotation(bone)
        if busy.contains(bone.right(1)):
            check(q.angle_to(Quaternion.IDENTITY)<.002,label+" double curl "+bone)
        elif idx>=0 and clip.track_is_enabled(idx) and clip.track_get_key_count(idx)>0:
            check(q.angle_to(clip.rotation_track_interpolate(idx,player.current_animation_position))<.002,label+" overwritten "+bone)
        else:
            check(q.is_normalized() and q.angle_to(Quaternion.IDENTITY)>.01,label+" missing "+bone)

func test_cup(mode: String) -> void:
    # Use the real prop sequence and the same imported finger tracks on all three clips.
    var lib:=player.get_animation_library("")
    var src:=player.get_animation("hands/"+mode)
    var originals:={}
    player.stop()
    for key in Demo.SEQUENCE:
        var current:=lib.get_animation(key)
        originals[key]=current
        var mixed: Animation=current.duplicate()
        for bone in fingers:
            var idx:=src.find_track("Rig:"+bone,Animation.TYPE_ROTATION_3D)
            if idx>=0:
                src.copy_track(idx,mixed)
        lib.remove_animation(key)
        lib.add_animation(key,mixed)
    sample("Idle")
    var demo:=Demo.new()
    demo.setup(actor)
    check(demo.play(),"cup start")
    var held:=0
    for i in 240:
        player.advance(1./60.)
        if actor.prop.held:
            held+=1
            if held%15==0:
                verify_hands(player.get_animation(player.assigned_animation),"L","cup "+mode)
    check(held>100 and not actor.prop.active,"cup released "+mode)
    demo.stop()
    player.stop()
    for key in originals:
        lib.remove_animation(key)
        lib.add_animation(key,originals[key])

func test_blends() -> void:
    player.stop()
    actor.play_clip("Idle")
    player.advance(.45)
    for key in ["Guard","Idle","hands/all","hands/partial","Idle"]:
        var steps:=[]
        actor.play_clip(key)
        for frame in 18:
            var prior:=rotation("Index1R")
            player.advance(1./60.)
            steps.append(snappedf(rad_to_deg(prior.angle_to(rotation("Index1R"))),.01))
        print("BLEND ",key," ",steps)
        check(steps[0]<2. and steps.max()<15.,"jerk "+key)
        verify_hands(player.get_animation(key),"",key)

func test_feet() -> void:
    for side in ["L","R"]:
        var other:="R" if side=="L" else "L"
        var clip:=player.get_animation("hands/all").duplicate() as Animation
        clip.remove_track(clip.find_track("Rig:Toe"+other,Animation.TYPE_ROTATION_3D))
        var source:=Quaternion(Vector3.RIGHT,-.25)
        rig.set_bone_pose_rotation(rig.find_bone("Toe"+side),source)
        rig.set_bone_pose_rotation(rig.find_bone("Toe"+other),Quaternion.IDENTITY)
        Human.solve_toes(rig,clip,"Walk",.1 if other=="R" else .6)
        check(rotation("Toe"+side).angle_to(source)<.002,"authored toe "+side)
        check(rotation("Toe"+other).get_angle()>.15,"toe fallback "+other)

func run() -> void:
    root.add_child(actor)
    rig=actor.rig
    player=actor.player
    player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    var args:=OS.get_cmdline_user_args()
    var data:=Bake.load_data(args[0]) if args.size()==1 else {}
    if not Bake.valid(data.get("Idle_Loop")):
        push_error("Pass the converted UAL animation file")
        actor.free()
        quit(2)
        return
    for key in data:
        check(Bake.valid(data[key]),"invalid "+key)
    build_clips(data.Idle_Loop)
    for outfit in [["","",""],["tide-sleeves","tide-shoes",""],["plate-arms","greaves","shield"]]:
        player.stop()
        check(Recipe.apply(actor,Recipe.resolve("--preset","shorekeeper")),"apply")
        check(actor.equip("arms",outfit[0]) and actor.equip("boots",outfit[1]),"dress")
        for mode in ["all","R","L","none","partial"]:
            for gear in [["",""],["saber",""],["","shield"],["saber","shield"],["",""]]:
                check(actor.equip("weapon",gear[0]) and actor.equip("offhand",gear[1]),"gear")
                var busy:=("R" if gear[0] else "")+("L" if gear[1] else "")
                for key in ["hands/"+mode,"Idle"]:
                    sample(key)
                    verify_hands(player.get_animation(key),busy,key)
                    var floor_y: float=actor.contacts.floor_height(rig,actor.worn)*rig.scale.y+rig.position.y
                    if key.begins_with("hands/"):
                        worst_floor=maxf(worst_floor,absf(floor_y))
                        check(absf(floor_y)<.003,"floor "+str(floor_y))
            test_cup(mode)
    test_feet()
    test_blends()
    print("LIMB_TEST clips=",data.size()," floor_mm=",worst_floor*1000.," checks=",checks," failed=",failures)
    actor.free()
    quit(int(failures>0))

extends SceneTree
# Compare final poses after character-specific adjustments, including actual playback transitions.
const Hero = preload("res://character/lyra.tscn")
const Recipe = preload("res://agent/recipe.gd")
const HZ := 60
const JOINTS := ["Hips","Chest","Head","ArmL","ArmR","ElbowL","ElbowR","WristL","WristR","ThighL","ThighR","KneeL","KneeR","FootL","FootR"]
var actor = Hero.instantiate()
var player: AnimationPlayer
var rig: Skeleton3D
var ids := []
var failures := 0

func _initialize() -> void:
    run.call_deferred()

func pose() -> Array:
    var result := []
    for idx in ids:
        var frame := rig.transform*rig.get_bone_global_pose(idx)
        if not frame.is_finite():
            failures+=1
        result.append(frame)
    return result

func delta(a: Array,b: Array) -> Array:
    var peak := 0.
    var angle := 0.
    var joint := ""
    var twist := ""
    for i in a.size():
        var p: Transform3D=a[i]
        var q: Transform3D=b[i]
        var mm:=p.origin.distance_to(q.origin)*1000.
        var deg:=rad_to_deg(p.basis.get_rotation_quaternion().angle_to(q.basis.get_rotation_quaternion()))
        if mm>peak:
            peak=mm
            joint=JOINTS[i]
        if deg>angle:
            angle=deg
            twist=JOINTS[i]
    return [snappedf(peak,.01),joint,snappedf(angle,.01),twist]

func edge(src: String,dst: String) -> Array:
    player.stop(true)
    player.play(src)
    player.advance(player.current_animation_length*.57)
    var prev:=pose()
    actor.play_clip(dst)
    player.advance(1./HZ)
    return delta(prev,pose())

func inspect_clip(key: String) -> Dictionary:
    actor.equip("weapon","staff" if key=="StaffGuard" else "dagger")
    var enter:=edge("Idle",key)
    var leave:=edge(key,"Idle")
    player.stop(true)
    player.play(key)
    player.pause()
    var length:=player.current_animation_length
    var count:=ceili(length*HZ)
    var prev: Array=[]
    var first: Array=[]
    var fastest := [0.,"",0.,""]
    var rotation := [0.,"",0.,""]
    var at := 0
    var spin := 0
    for i in count+1:
        player.seek(length*i/count,true)
        var current:=pose()
        if i==0:
            first=current
        else:
            var diff:=delta(prev,current)
            if diff[0]>fastest[0]:
                fastest=diff
                at=i
            if diff[2]>rotation[2]:
                rotation=diff
                spin=i
        prev=current
    var seam := delta(first,prev) if player.get_animation(key).loop_mode else []
    var issues := []
    if maxf(enter[0],leave[0])>65. or maxf(enter[2],leave[2])>35.:
        issues.append("transition")
    if not seam.is_empty() and (seam[0]>2. or seam[2]>1.):
        issues.append("loop")
    if rotation[2]>65.:
        issues.append("rotation")
    return {"frames":count+1,"enter":enter,"leave":leave,"loop":seam,"peak":fastest,
        "peak_frame":at,"rotation":rotation,"rotation_frame":spin,"issues":issues}

func run() -> void:
    var args:=OS.get_cmdline_user_args()
    if args.size()!=1 or not Recipe.safe_label(args[0]):
        push_error("Expected -- <audit-id>")
        quit(2)
        return
    root.add_child(actor)
    player=actor.player
    player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    rig=actor.rig
    actor.set_process(false)
    for key in JOINTS:
        ids.append(rig.find_bone(key))
    var summary := {"hz":HZ,"frames":0,"clips":player.get_animation_list().size(),"issues":{},"presets":{}}
    if summary.clips<101:
        failures+=1
    for preset in ["wolf","warden","tiny","sage"]:
        player.stop()
        rig.reset_bone_poses()
        if not Recipe.apply(actor,Recipe.resolve("--preset",preset)) or not actor.equip("offhand",""):
            failures+=1
            continue
        var rows := {}
        for key in player.get_animation_list():
            var row:=inspect_clip(key)
            summary.frames+=row.frames
            rows[key]=row
            for issue in row.issues:
                summary.issues[issue]=summary.issues.get(issue,0)+1
        summary.presets[preset]=rows
        print("AUDITED ",preset," ",rows.size())
    var path:=ProjectSettings.globalize_path("res://../logs/qa/").simplify_path().path_join(args[0])
    if DirAccess.make_dir_recursive_absolute(path)!=OK:
        failures+=1
    var file:=FileAccess.open(path.path_join("motion.json"),FileAccess.WRITE)
    if file:
        summary.failures=failures
        file.store_line(JSON.stringify(summary))
        file.close()
    else:
        failures+=1
    print("AUDIT ",summary.frames," ",summary.issues," failures=",failures)
    actor.free()
    quit(int(failures!=0 or not summary.issues.is_empty()))

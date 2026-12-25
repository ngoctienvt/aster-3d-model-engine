extends SceneTree
# Evaluate rigidly weighted soles, skull crown and hand-held gear in world metres.
const Hero = preload("res://character/lyra.tscn")
const Recipe = preload("res://agent/recipe.gd")
const Slots = preload("res://character/slots.gd")
const Stature = preload("res://character/stature.gd")
var actor = Hero.instantiate()
var rig: Skeleton3D
var meter = preload("res://agent/pose-meter.gd").new()
var samples := {}
var failures := 0
func _initialize() -> void:
    run.call_deferred()

func check(ok: bool, what: String) -> void:
    if not ok:
        failures += 1
        push_error(what)

func dimensions(key: String, data: Dictionary) -> void:
    actor.player.stop()
    rig.reset_bone_poses()
    check(Recipe.apply(actor,data),key+" apply")
    rig.force_update_all_bone_transforms()
    var readings: Dictionary = meter.measure(actor)
    for issue in readings.issues:
        check(false,key+" "+issue)
    samples[key]=readings
    print("METRIC ",key," ",JSON.stringify(readings))

func handles() -> void:
    for slot in ["weapon","offhand"]:
        var wrist := "WristR" if slot=="weapon" else "WristL"
        for id in Slots.OPTIONS[slot]:
            if id=="":
                continue
            var minimum := INF
            var highest := -INF
            for name in ["tiny","warden","sage"]:
                var spec:=Recipe.resolve("--preset",name)
                spec.outfit[slot] = id
                check(Recipe.apply(actor,spec),id+" fit")
                var gear := meter.points(slot)
                for clip in ["Idle","Walk","Salute"]:
                    actor.player.play(clip)
                    actor.player.pause()
                    for i in 24:
                        actor.player.seek(actor.player.current_animation_length*i/24.,true)
                        rig.force_update_all_bone_transforms()
                        var transform: Transform3D = meter.skin(wrist)
                        for point in transform*gear:
                            minimum=minf(minimum,point.y)
                            highest=maxf(highest,point.y/Stature.height(spec.proportions)*100.)
            samples[id]={"min_mm":snappedf(minimum*1000.,.1),"peak":snappedf(highest,.01)}
            print("METRIC ",id," ",JSON.stringify(samples[id]))
            check(is_finite(minimum) and minimum>-.002,id+" intersects ground")

func run() -> void:
    root.add_child(actor)
    rig=actor.rig
    for key in Slots.PRESETS:
        dimensions(key,Recipe.resolve("--preset",key))
    for h in [60.,76.5,92.,112.,152.,225.]:
        var sample:=Recipe.resolve("--preset","page")
        sample.proportions.Height=h
        dimensions("child-"+str(h),sample)
    for h in [60.,225.]:
        var sample:=Recipe.resolve("--preset","warden")
        sample.proportions.Height=h
        dimensions("adult-"+str(h),sample)
    handles()
    var out := FileAccess.open(ProjectSettings.globalize_path("res://../logs/fit-test.json"),FileAccess.WRITE)
    out.store_line(JSON.stringify(samples,"  "))
    out.close()
    actor.free()
    print("FIT_COMPLETE failures=",failures)
    quit(1 if failures else 0)

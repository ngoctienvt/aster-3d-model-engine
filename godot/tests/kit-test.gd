extends SceneTree
# This file is copied into an empty probe project by make-kit.py.
const Slots = preload("res://character/slots.gd")
const Stature = preload("res://character/stature.gd")
var failed := false

func _initialize() -> void:
    verify.call_deferred()

func verify() -> void:
    var found := 0
    for sample in DirAccess.get_directories_at("res://aster-examples"):
        var folder := "res://aster-examples/"+sample+"/"
        var info = JSON.parse_string(FileAccess.get_file_as_string(folder+"recipe.json"))
        var packed := load(folder+"character.tscn") as PackedScene
        if not packed or not info is Dictionary:
            failed=true
            continue
        var actor = packed.instantiate()
        root.add_child(actor)
        if actor.equipment()!=info.outfit or actor.dyes!=info.dyes:
            failed=true
        if absf(Stature.height(actor.proportions)-float(info.height_cm))>.001 or Stature.age(actor.proportions)!=info.age_group:
            failed=true
        if actor.rig.get_bone_count()!=info.bones or actor.rig.find_bone("Brush8")<0 or actor.rig.find_bone("Silk6")<0 or actor.player.autoplay!=&"Idle":
            failed=true
        for key in info.proportions:
            if absf(actor.proportions.get(key,-999.)-info.proportions[key])>.001:
                failed=true
        actor.play_clip("Walk")
        actor.player.advance(.25)
        var pos: float = actor.player.current_animation_position
        for slot in ["hair","weapon","offhand","facewear","skirt","top","tail","neck"]:
            for item in Slots.choices(slot,actor.proportions):
                if not actor.equip(slot,item) or actor.player.current_animation_position!=pos:
                    failed=true
        actor.free()
        print("KIT_SCENE ",sample," ",info.age_group," ",info.height_cm," cm")
        found+=1
    print("KIT_TEST scenes=",found," failed=",failed)
    quit(1 if failed or not found else 0)

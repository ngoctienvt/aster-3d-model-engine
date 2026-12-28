extends SceneTree
# This file is copied into an empty probe project by make-kit.py.
const Slots = preload("res://character/slots.gd")
const Stature = preload("res://character/stature.gd")
const Design = preload("res://character/design.gd")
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
        var record: Dictionary=info.get("design",{})
        if not Design.valid(record) or actor.design.get("assets",{})!=record.get("assets",{}) or actor.design.get("locks",[])!=record.get("locks",[]):
            failed=true
        for slot in actor.worn:
            if actor.worn[slot].mesh.resource_path!=Design.mesh_path(record,slot,info.outfit[slot]):
                failed=true
        if absf(Stature.height(actor.proportions)-float(info.height_cm))>.001 or Stature.age(actor.proportions)!=info.age_group:
            failed=true
        if actor.rig.get_bone_count()!=info.bones or actor.rig.find_bone("Brush8")<0 or actor.rig.find_bone("Silk6")<0 or actor.player.autoplay!=&"Idle":
            failed=true
        if info.outfit.head=="anime":
            var mask: Texture2D=actor.materials["anime-skin"].get_shader_parameter("bang_sdf")
            if info.outfit.hair.begins_with("anime-") and (not mask or actor.materials["anime-eye"].get_shader_parameter("bang_sdf")!=mask):
                failed=true
            var expected: String="res://character/complexion/"+info.outfit.hair+"-shadow.res"
            var hair: Dictionary=record.get("assets",{}).get("hair",{})
            if hair.get("id")==info.outfit.hair:
                expected=Design.ROOT+hair.rev+"/"+hair.id+"-shadow.res"
            if mask and mask.resource_path!=expected:
                failed=true
            if not actor.mix_expression({"Happy":.45,"BlinkLeft":1.},Vector2(.45,.05)):
                failed=true
        for key in info.proportions:
            if absf(actor.proportions.get(key,-999.)-info.proportions[key])>.001:
                failed=true
        if DirAccess.dir_exists_absolute("res://aster-examples/standalone") and PackedStringArray(info.animations)!=actor.player.get_animation_list():
            failed=true
        for clip in ["Slash","Combo","Cast","WalkGuard","StaffGuard"]:
            if not actor.play_clip(clip):
                failed=true
            actor.player.advance(.22)
        if actor.movement_speed("Run")<=actor.movement_speed("Jog") or actor.movement_speed("Jog")<=actor.walk_speed():
            failed=true
        actor.play_clip("Walk")
        actor.player.advance(.25)
        var pos: float = actor.player.current_animation_position
        for slot in ["hair","weapon","offhand","facewear","skirt","top","tail","neck"]:
            for item in Slots.choices(slot,actor.proportions):
                var before: String=actor.equipment()[slot]
                var locked: bool=Design.frozen(record,slot) and before!=item
                var accepted: bool=actor.equip(slot,item)
                if accepted==locked or actor.equipment()[slot]!=(before if locked else item) or actor.player.current_animation_position!=pos:
                    failed=true
        actor.free()
        print("KIT_SCENE ",sample," ",info.age_group," ",info.height_cm," cm")
        found+=1
    print("KIT_TEST scenes=",found," failed=",failed)
    quit(1 if failed or not found else 0)

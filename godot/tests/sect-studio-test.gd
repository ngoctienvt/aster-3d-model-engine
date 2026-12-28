extends SceneTree
# Run after tools/sect-preview.gd -- bake. Exercise the same controls as the EXE.
const Exporter = preload("res://agent/exporter.gd")
const Sect = preload("res://studio/sect-motion.gd")
var failures:=0

func check(ok: bool,message: String) -> void:
    if not ok:
        push_error(message)
        failures+=1

func _initialize() -> void:
    run.call_deferred()

func run() -> void:
    var room=preload("res://atelier.tscn").instantiate()
    root.add_child(room)
    room.select("wolf")
    await process_frame
    var picker=room.menu.picker
    var player: AnimationPlayer=room.actor.player
    var popup: PopupMenu=picker.group.get_popup()
    var reference:=Sect.description()
    if not picker.group.visible or popup.item_count!=20 or reference.size()!=190:
        push_error("Missing baked sect motion or group")
        quit(1)
        return
    var base:=PackedStringArray(player.get_animation_library("").get_animation_list())
    check(base.size()==101 and picker.groups[""].size()==102,"Base list and cup")
    var visited:={}
    room.actor.equip("offhand","shield")
    var before: Dictionary=room.actor.equipment()
    for index in range(1,popup.item_count):
        popup.index_pressed.emit(index)
        var style: String=picker.groups.keys()[index]
        check(picker.active==style and popup.is_item_checked(index),style)
        check(picker.selector.get_item_text(0)=="Đứng","Expected idle for "+style)
        await process_frame
        check(picker.get_rect().end.x<=room.menu.panel.size.x and picker.selector.size.x>=96.,style+" layout "+str(picker.selector.size))
        for j in picker.selector.item_count:
            picker.selector.item_selected.emit(j)
            var key: String=picker.groups[style][j]
            var row: Dictionary=reference[key]
            check(row.style==style and picker.selector.text==row.label,key+" label")
            check(not visited.has(key) and room.clip==key and player.assigned_animation==key,key)
            visited[key]=true
            check(row.weapon==room.actor.equipment().weapon and not "offhand" in room.actor.worn,key+" gear")
            player.advance(minf(.32,row.seconds*.52))
            check(player.current_animation_position>0. and absf(player.current_animation_length-row.seconds)<.00051,key+" playback")
    check(visited.size()==190,"Complete library")
    popup.index_pressed.emit(0)
    check(room.clip=="Idle" and room.actor.equipment()==before,"Return to outfit")
    room.play("sect/vodangkiem2_03_Attack")
    room.freeze()
    room.play(room.clip)
    check(not room.frozen and player.speed_scale==1.,"Replay from pause")
    room.actor.equip("weapon","hammer")
    room.play("Walk")
    check(room.actor.equipment().weapon=="hammer" and "offhand" in room.actor.worn,"Respect gear changes")
    room.play("sect/caibangbong2_02_Spell")
    room.select("tiny")
    check(room.actor.equipment().weapon=="staff","Reapply school on preset switch")
    var folder:=ProjectSettings.globalize_path("res://../.build/sect/scene-test").simplify_path()
    check(Exporter.save(room.actor,folder,{}),"Save while playing sect motion")
    var recipe=JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("recipe.json")))
    check(PackedStringArray(recipe.animations)==base,"Recipe must describe saved scene")
    popup.index_pressed.emit(0)
    check(room.actor.equipment().weapon=="","Restore tiny gear")
    room.play("CupSequence")
    room.play("sect/thieulamquyennew6_06_Stand_Loop")
    check(not room.actor.prop.active and room.cup_demo==null,"Leave prop without overlap")
    room.free()
    print("SECT_STUDIO_TEST clips=",visited.size()," failed=",failures)
    quit(int(failures>0))

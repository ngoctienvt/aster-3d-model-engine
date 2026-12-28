extends HBoxContainer
const UI = preload("res://studio/ui-kit.gd")
const Actions = preload("res://character/actions.gd")
const Sect = preload("res://studio/sect-motion.gd")
const COMMON := ["Idle","Walk","Jog","Run","TurnLeft","TurnRight","Guard","Slash","Thrust","Combo","Block","Dodge","Hit","Charge","Cast","StaffGuard","CupSequence"]
var group := MenuButton.new()
var selector := OptionButton.new()
var pause: Button
var groups := {"":[]}
var active := ""
var room
var original := {}
var suggested := {}

func setup(studio) -> void:
    room=studio
    add_theme_constant_override("separation",7)
    var player: AnimationPlayer=room.actor.player
    if not player.has_animation_library("sect"):
        var pack:=Sect.packed()
        if pack and not Sect.attach(room.actor,pack):
            push_error("Could not attach sect animation library")
    for key in COMMON+Actions.LABELS.keys()+Array(player.get_animation_library("").get_animation_list()):
        if key not in groups[""] and (key=="CupSequence" or player.has_animation(key)):
            groups[""].append(key)
    add_child(group)
    group.visible=player.has_animation_library("sect")
    if group.visible:
        var library:=player.get_animation_library("sect")
        for key in library.get_animation_list():
            var style: String=library.get_animation(key).get_meta("style")
            if style not in groups:
                groups[style]=[]
            groups[style].append("sect/"+key)
        var popup:=group.get_popup()
        popup.max_size.y=560
        popup.add_radio_check_item("Cơ bản")
        for style in groups:
            if not style.is_empty():
                groups[style].sort_custom(func(a,b):return player.get_animation(a).get_meta("order")<player.get_animation(b).get_meta("order"))
                popup.add_radio_check_item(style+"    ·    "+str(groups[style].size()))
        popup.index_pressed.connect(choose)
        group.flat=false
        var bg:=UI.box(Color("205059"),5,Color("477c81"),1)
        bg.content_margin_left=7.
        bg.content_margin_right=6.
        group.add_theme_stylebox_override("normal",bg)
        group.add_theme_color_override("font_color",UI.CYAN)
        group.add_theme_font_size_override("font_size",15)
        group.tooltip_text="Chọn võ phái để thử chiêu và vũ khí. Chọn Cơ bản để trở về."
        print("STUDIO_SECT groups=",groups.size()-1," clips=",library.get_animation_list().size())
    add_child(selector)
    selector.fit_to_longest_item=false
    selector.size_flags_horizontal=SIZE_EXPAND_FILL
    selector.add_theme_font_size_override("font_size",16)
    var field:=UI.box(UI.QUIET,5)
    field.content_margin_left=7.
    field.content_margin_right=4.
    selector.add_theme_stylebox_override("normal",field)
    selector.custom_minimum_size=Vector2(122,39)
    selector.get_popup().max_size.y=480
    selector.item_selected.connect(func(i):room.play(groups[active][i]))
    var replay := UI.action(self,"Phát lại",func():room.play(room.clip),39,16)
    replay.size_flags_horizontal=SIZE_SHRINK_END
    replay.custom_minimum_size.x=65
    pause=UI.action(self,"Ⅱ",room.freeze,39)
    pause.custom_minimum_size.x=45
    pause.size_flags_horizontal=SIZE_SHRINK_END
    populate()

func choose(index: int) -> void:
    var style: String=groups.keys()[index]
    if style==active:
        return
    var keys: Array=groups[style]
    # Keep an equivalent move selected when comparing two schools.
    if not style.is_empty() and not active.is_empty():
        var label: String=room.actor.player.get_animation(room.clip).get_meta("label")
        for key in keys:
            if room.actor.player.get_animation(key).get_meta("label")==label:
                room.play(key)
                return
    room.play(keys[0])

func populate() -> void:
    selector.clear()
    group.text=("Võ phái" if active.is_empty() else active.replace(" · ","\n"))+"  ▾"
    if group.visible:
        group.get_popup().set_item_checked(groups.keys().find(active),true)
    for key in groups[active]:
        if key=="CupSequence":
            selector.add_item("Nhặt cốc · uống · đặt")
        elif active.is_empty():
            selector.add_item(Actions.LABELS.get(key,key.replace("_"," ")))
        else:
            selector.add_item(room.actor.player.get_animation(key).get_meta("label"))

func preview_gear(key: String, reset:=false) -> void:
    var actor=room.actor
    var gear: Dictionary=actor.equipment()
    if reset:
        original.clear()
        suggested.clear()
    # Explicit gear edits take precedence when leaving the preview.
    for slot in suggested:
        if gear[slot]!=suggested[slot]:
            original[slot]=gear[slot]
    if key.begins_with("sect/"):
        if original.is_empty():
            original={"weapon":gear.weapon,"offhand":gear.offhand}
        suggested={"weapon":actor.player.get_animation(key).get_meta("weapon"),"offhand":""}
    var target:=suggested if key.begins_with("sect/") else original
    for slot in target:
        if not actor.equip(slot,target[slot]):
            push_error("Invalid preview equipment "+slot)
    if not key.begins_with("sect/"):
        original.clear()
        suggested.clear()

func refresh() -> void:
    var style: String=room.actor.player.get_animation(room.clip).get_meta("style") if room.clip.begins_with("sect/") else ""
    if style!=active:
        group.get_popup().set_item_checked(groups.keys().find(active),false)
        active=style
        populate()
    selector.select(groups[active].find(room.clip))
    selector.tooltip_text=selector.text
    pause.text="▶" if room.frozen else "Ⅱ"
    pause.tooltip_text="Phát" if room.frozen else "Tạm dừng"

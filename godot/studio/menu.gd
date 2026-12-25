extends Control
const UI = preload("res://studio/ui-kit.gd")
const Emblem = preload("res://studio/emblem.gd")
const Slots = preload("res://character/slots.gd")
const Stature = preload("res://character/stature.gd")
const Customize = preload("res://studio/customize.gd")
const CLIPS := {"Idle":"Đứng","Walk":"Bước đi","Salute":"Chào"}
const SETS := {"tide":"Triều lam","dawn":"Bình minh","jade":"Ngọc lan","warden":"Vệ binh","ranger":"Kiểm lâm",
    "magus":"Pháp sư","page":"Học việc","sage":"Hiền giả","scout":"Trinh sát","tiny":"Tí hon","wolf":"Sói tuyết","base":"Lớp lót"}
const TABS := {"face":"Mặt / tóc","sculpt":"Chi tiết","body":"Dáng","outfit":"Y phục","gear":"Trang bị"}
var room
var panel := PanelContainer.new()
var editor := Customize.new()
var presets := OptionButton.new()
var pages := {}
var tabs := {}
var motion := {}
var look := {}
var footer: HBoxContainer
var id_block: VBoxContainer
var badge: HBoxContainer
var count: Label
var title: Label
var name_tag: Label
var detail: Label
var hint: Label
var lamp: Button
var pause: Button
var orbit: Button
var prompt: Button
var explode: Button

func setup(source: Node3D) -> void:
    room = source
    theme = UI.theme()
    set_anchors_and_offsets_preset(PRESET_FULL_RECT)
    mouse_filter = MOUSE_FILTER_IGNORE
    add_child(panel)
    panel.add_theme_stylebox_override("panel",UI.box(Color("0d1b2bee"),12,Color("677a8366"),1))
    var content := UI.col(UI.margin(panel,23),10)
    var header := UI.row(content,9)
    var heading := UI.label(header,"Nhân vật",29,UI.PALE,true)
    heading.size_flags_horizontal = SIZE_EXPAND_FILL
    count = UI.label(header,"",16,UI.CYAN)
    explode = UI.action(header,"Tách lớp",room.explode,36,16)
    explode.size_flags_horizontal = SIZE_SHRINK_END
    explode.custom_minimum_size.x = 97
    var set_bar := UI.row(content)
    set_bar.add_child(presets)
    presets.size_flags_horizontal = SIZE_EXPAND_FILL
    presets.custom_minimum_size.y=41
    presets.add_theme_stylebox_override("normal",UI.box(UI.QUIET,5,Color("3a546a"),1))
    presets.add_theme_font_size_override("font_size",17)
    presets.add_item("Phối riêng")
    for key in SETS:
        presets.add_item("   "+SETS[key]+"   ·   "+String.num(Stature.height(Slots.profile(key)),1)+" cm")
    presets.item_selected.connect(load_preset)
    presets.tooltip_text="Áp dụng cả gương mặt, hình thể, trang phục và màu"
    var clothes := MenuButton.new()
    clothes.text = "Đổi bộ đồ  ▾"
    clothes.custom_minimum_size.x = 126
    clothes.add_theme_font_size_override("font_size",16)
    clothes.add_theme_stylebox_override("normal",UI.box(Color("204154"),5))
    clothes.tooltip_text = "Chỉ thay trang phục, giữ gương mặt, dáng người và trang bị"
    set_bar.add_child(clothes)
    for key in SETS:
        clothes.get_popup().add_item(SETS[key])
    clothes.get_popup().index_pressed.connect(func(i):room.wear(SETS.keys()[i]))
    content.add_child(editor)
    editor.sizes(room)
    var row:=UI.row(content,5)
    var section := MarginContainer.new()
    content.add_child(section)
    section.size_flags_vertical = SIZE_EXPAND_FILL
    for key in TABS:
        tabs[key]=UI.action(row,TABS[key],show_tab.bind(key),41,16)
        pages[key]=UI.col(section,6)
    editor.pieces(pages.face,["head","hair"])
    editor.swatches(pages.face,"skin","Màu da")
    editor.swatches(pages.face,"hair","Màu tóc")
    editor.swatches(pages.face,"iris","Màu mắt")
    editor.sculpt(pages.face,"Eyes","Độ mở mắt")
    editor.sculpt(pages.face,"Cheeks","Gò má")
    editor.sculpt(pages.face,"Jaw","Quai hàm")
    var fine:={"Bridge":"Sống mũi","Sockets":"Hốc mắt","Spacing":"Cự ly mắt","Mouth":"Môi","Chin":"Cằm","Brows":"Chân mày","Smile":"Nụ cười"}
    for field in fine:
        editor.sculpt(pages.sculpt,field,fine[field])
    var morphs:=UI.row(pages.sculpt)
    UI.action(morphs,"Tạo nét mặt khác",room.vary_face,38,16)
    UI.action(morphs,"Khôi phục nét gốc",room.restore_face,38,16)
    editor.builds(pages.body)
    editor.pieces(pages.outfit,["top","arms","shoulders","skirt","belt","train","boots"])
    editor.swatches(pages.outfit,"fabric","Màu vải")
    editor.pieces(pages.gear,["weapon","offhand","back","pouch","jewels","facewear","tail","neck"])
    editor.swatches(pages.gear,"gold","Viền kim loại")
    content.add_child(HSeparator.new())
    var clips := UI.row(content)
    for key in CLIPS:
        motion[key] = UI.action(clips,CLIPS[key],room.play.bind(key),39,16)
    pause = UI.action(clips,"Ⅱ",room.freeze,39)
    pause.custom_minimum_size.x = 45
    pause.size_flags_horizontal = SIZE_SHRINK_END
    var modes := UI.row(content)
    lamp = UI.action(modes,"",room.light,38,16)
    orbit = UI.action(modes,"Xoay 360°",room.spin,38,16)
    var output := UI.row(content)
    prompt = UI.action(output,"Tạo từ mô tả hoặc ảnh",room.open_input,47,18)
    var save := UI.action(output,"Lưu",room.save_look,47,18)
    save.size_flags_horizontal = SIZE_SHRINK_END
    save.custom_minimum_size.x = 92
    save.tooltip_text = "Lưu scene Godot cùng công thức trang bị"
    prompt.add_theme_stylebox_override("normal",UI.box(Color("206b73"),5,Color("59b5b1"),1))
    badge = UI.row(self,12)
    badge.add_child(Emblem.new("star",45))
    UI.label(badge,"ASTER   /   ATELIER",19,UI.GOLD,true)
    id_block = UI.col(self,0)
    detail = UI.label(id_block,"",16,UI.GOLD)
    name_tag = UI.label(id_block,"",52,UI.PALE,true)
    title = UI.label(id_block,"",20,UI.PALE)
    footer = UI.row(self,7)
    for key in ["Toàn thân","Bán thân","Cận mặt"]:
        var action := UI.action(footer,key,room.frame.bind(look.size()),43,17)
        action.custom_minimum_size.x = 111
        look[key] = action
    hint = UI.label(self,"Kéo để xoay   ·   Lăn để thu phóng   ·   H ẩn bảng",16,UI.FAINT)
    show_tab("face")
    resized.connect(arrange)
    refresh()
    presets.grab_focus()

func load_preset(index: int) -> void:
    if index>0:
        room.select(SETS.keys()[index-1])
    else:
        refresh()

func show_tab(key: String) -> void:
    for name_id in tabs:
        pages[name_id].visible = name_id==key
        UI.mark(tabs[name_id],name_id==key)
    arrange()

func arrange() -> void:
    if not is_instance_valid(footer):
        return
    var margin := clampf(size.y*.032,21.,38.)
    var width := maxf(465.,panel.get_combined_minimum_size().x)
    panel.position = Vector2(size.x-margin-width,margin)
    panel.size = Vector2(width,size.y-2*margin)
    var pivot := (panel.position.x+(0. if room.parts.expanded else 78.))/2.
    room.stage.pivot = pivot/size.x
    badge.position = Vector2(39,margin+3)
    var low_weapon: bool = room.actor.equipment().weapon in ["saber","greatsword","hammer","dagger"]
    id_block.position = Vector2(46,size.y*(.19 if low_weapon and room.actor.equipment().back!="wings" else .62))
    footer.position = Vector2(46,size.y-103)
    hint.position = Vector2(46,size.y-51)
    hint.visible = room.stage.target_zoom<.44
    id_block.visible = room.stage.target_zoom<.44 and not room.parts.expanded and panel.position.x>767 and not (low_weapon and room.actor.equipment().back=="wings")

func refresh() -> void:
    var gear: Dictionary = room.actor.equipment()
    editor.refresh(gear)
    var shape: Dictionary = room.actor.proportions
    name_tag.text = "Lyra" if gear.head=="head" else ("Fen" if gear.head=="wolf" else gear.head.capitalize())
    detail.text = Customize.AGES[Stature.age(shape)]+"   /   "+String.num(Stature.height(shape),1)+" cm"
    count.text = "%d mảnh" % (gear.size()-gear.values().count(""))
    title.text = "Phối riêng"
    presets.select(0)
    for key in SETS:
        if gear==Slots.outfit(key) and shape==Slots.profile(key):
            title.text = SETS[key]
            presets.select(SETS.keys().find(key)+1)
            break
    for key in motion:
        UI.mark(motion[key],key==room.clip)
    for i in look.size():
        UI.mark(look.values()[i],absf(room.stage.target_zoom-room.FRAMING[i])<.015)
    pause.text = "▶" if room.frozen else "Ⅱ"
    pause.tooltip_text = "Phát" if room.frozen else "Tạm dừng"
    lamp.text = ["Sáng dịu","Chiều tà","Ngược sáng"][room.stage.sun_index]
    UI.mark(orbit,room.stage.spin)
    UI.mark(explode,room.parts.expanded)
    explode.text = "Mặc lại" if room.parts.expanded else "Tách lớp"
    arrange()

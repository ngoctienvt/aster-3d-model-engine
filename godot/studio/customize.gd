extends VBoxContainer
const UI = preload("res://studio/ui-kit.gd")
const Slots = preload("res://character/slots.gd")
const Stature = preload("res://character/stature.gd")
const Emblem = preload("res://studio/emblem.gd")
const Person = preload("res://agent/person.gd")
const AGES := {"child":"Trẻ em","adult":"Người lớn","elder":"Cao tuổi"}
const BODY := {"lean":"Mảnh","average":"Cân đối","strong":"Khỏe","broad":"Đầy đặn"}
const TITLES := {"tail":"Đuôi","neck":"Khăn cổ","facewear":"Phụ kiện mặt","head":"Gương mặt","hair":"Kiểu tóc","jewels":"Trang sức","top":"Áo","arms":"Tay áo",
    "shoulders":"Giáp vai","skirt":"Quần / váy","belt":"Thắt lưng","train":"Tà áo","boots":"Giày",
    "weapon":"Tay phải","offhand":"Tay trái","back":"Sau lưng","pouch":"Túi hông"}
const NAMES := {"nomad":"Áo du mục","gauntlets":"Găng vuốt","hakama":"Quần võ","paws":"Chân sói","wolf":"Sói tuyết","mane":"Bờm tuyết","brush":"Đuôi tuyết","scarf":"Khăn đỏ","":"Tháo","swept":"Vuốt ngược","coiled":"Búi cài trâm","glasses":"Kính tròn","beard":"Râu dài","head":"Lyra","anime":"Anime · Ngọc","anime-cascade":"Anime · Tóc dài","anime-buns":"Anime · Song hoàn","anime-bob":"Anime · Tóc ngắn","anime-mist":"Anime · Tóc sương","crop":"Tóc tém","ponytail":"Đuôi ngựa","buns":"Song hoàn",
    "anime-swept":"Anime · Tóc vuốt búi","anime-plait":"Anime · Tóc tết","anime-pin":"Trâm sao","anime-coat":"Áo vạt lệch",
    "anime-flare":"Váy cánh xòe","anime-streamers":"Dải lụa đôi",
    "tide-hem":"Váy xếp cánh","tide-cinch":"Khóa bướm","tide-stream":"Dải thủy triều","tide-shoes":"Ủng ngọc",
    "tide-collar":"Vòng bạc","tide-silk":"Lụa sương","tide-sleeves":"Tay cánh bướm",
    "tide-veil":"Mũ bướm lam","pins":"Trâm ngọc","silk":"Giao lĩnh","bells":"Tay loe","lotus":"Liên hoa","cascade":"Tóc dài",
    "bob":"Tóc ngắn","compass":"Sao Bắc Đẩu","tunic":"Bạch nguyệt","jabot":"Hoa hồng","cloud":"Vân lam",
    "ember":"Lửa hồng","aegis":"Lam ngọc","garnet":"Hồng ngọc","pleats":"Sóng biếc","petals":"Cánh hồng",
    "belt":"Kim sa","train":"Thủy triều","greaves":"Bạc ánh trăng","riders":"Kỵ binh","smock":"Áo học việc",
    "sleeves":"Tay phồng","slacks":"Ống rộng","jerkin":"Áo da","cuirass":"Giáp tấm","arcana":"Áo pháp sư",
    "breeches":"Quần dài","cuisses":"Giáp chân","bracers":"Bao tay da","plate-arms":"Giáp tay",
    "saber":"Kiếm đơn","greatsword":"Đại kiếm","dagger":"Dao găm","staff":"Trượng","halberd":"Kích",
    "hammer":"Búa","bow":"Cung","shield":"Khiên","fan":"Quạt","book":"Sách phép","quiver":"Ống tên",
    "wings":"Đôi cánh","satchel":"Túi da","xian":"Tiên tử Chibi",
    "ink-head":"Lục Thanh Hà","ink-tail":"Đuôi ngựa mực","ink-ribbon":"Dải buộc ngọc bích","ink-robe":"Áo giao lĩnh ngà","ink-sleeves":"Tay áo sơn thủy",
    "ink-coat":"Áo khoác trúc mực","ink-gown":"Váy sơn thủy","ink-sash":"Đai ngọc bích","ink-boots":"Ủng mực","ink-scabbard":"Kiếm đeo lưng",
    "ink-sheath":"Vỏ kiếm rỗng","ink-gourd":"Bầu rượu","jian":"Trường kiếm","topknot":"Búi cao mái bạc",
    "lotus-pin":"Trâm liên hoa","hanfu":"Hán phục tiên","drape":"Tay áo rộng tiên",
    "cloud-skirt":"Váy phượng vân","sash":"Đai lụa đỏ","slippers":"Hài thêu vân","jade-pendant":"Ngọc bội"}
const COLORS := {"skin":["ffdfc8","f3c4a5","d49775","b17757","8c523c","694136"],
    "hair":["e7e6fa","342339","8a4a36","d8b274","7f3759","56949f"],
    "iris":["2acdbf","a66033","4899e3","9f59da","cc4854","e4bd57"],
    "fabric":["245879","2d9d91","bb4a55","694aa6","4b754a","d38b41"],
    "gold":["f4c175","e8eef4","b07649","95b2de","92bbad","df9da3"]}
var room
var ages := {}
var sliders := {}
var entries := {}
var chips := {}
var figures := {}
var spin := SpinBox.new()
var ruler: Button

func line(parent: Control, caption: String, icon := "") -> HBoxContainer:
    var row := UI.row(parent,7)
    row.size_flags_vertical = SIZE_EXPAND_FILL
    if icon!="":
        row.add_child(Emblem.new(icon))
    var label := UI.label(row,caption,16,UI.FAINT)
    label.custom_minimum_size.x = 94 if icon!="" else 101
    return row

func sizes(source: Node3D) -> void:
    room = source
    add_theme_constant_override("separation",7)
    var row := UI.row(self)
    for key in AGES:
        ages[key]=UI.action(row,AGES[key],room.change_age.bind(key),37,16)
    row = UI.row(self,10)
    UI.label(row,"Chiều cao",16,UI.PALE)
    var scale := slider(row,"Height",Stature.MIN_CM,Stature.MAX_CM,.1)
    scale.tooltip_text="Chiều cao từ mặt đất đến đỉnh đầu, không tính tóc"
    row.add_child(spin)
    spin.min_value = Stature.MIN_CM
    spin.max_value = Stature.MAX_CM
    spin.step = .1
    spin.suffix = "cm"
    spin.custom_minimum_size = Vector2(102,37)
    spin.get_line_edit().add_theme_font_size_override("font_size",16)
    spin.get_line_edit().select_all_on_focus = true
    spin.value_changed.connect(change.bind("Height"))
    ruler=UI.action(row,"Tỷ lệ",room.lock_view,37,15)
    ruler.size_flags_horizontal=SIZE_SHRINK_END
    ruler.custom_minimum_size.x=59
    ruler.tooltip_text="Giữ camera cố định để so sánh chiều cao"

func slider(row: Control, key: String, low: float, high: float, step_by: float) -> HSlider:
    var control := HSlider.new()
    row.add_child(control)
    control.min_value=low
    control.max_value=high
    control.step=step_by
    control.size_flags_horizontal=SIZE_EXPAND_FILL
    control.size_flags_vertical=SIZE_SHRINK_CENTER
    control.custom_minimum_size.y=34
    control.scrollable=false
    for state in ["slider","grabber_area","grabber_area_highlight"]:
        var style := UI.box(Color("385570") if state=="slider" else Color("68c1bc"),3)
        style.content_margin_top=3
        style.content_margin_bottom=3
        control.add_theme_stylebox_override(state,style)
    control.value_changed.connect(change.bind(key))
    sliders[key]=control
    return control

func change(value: float, key: String) -> void:
    room.reshape({key:value})

func sculpt(parent: Control, key: String, caption: String) -> void:
    var row := line(parent,caption)
    var bar := slider(row,key,0. if key=="Almond" else -1.,1.,.01)
    bar.tick_count=5
    var reset := UI.action(row,"0",change.bind(0.,key),32,15)
    reset.size_flags_horizontal=SIZE_SHRINK_END
    reset.custom_minimum_size.x=54
    reset.tooltip_text="Đặt lại"
    entries[key]=reset

func builds(parent: Control) -> void:
    var row := UI.row(parent,6)
    for key in BODY:
        figures[key] = UI.action(row,BODY[key],room.reshape.bind(Person.BUILDS[key]),41,16)
    for key in {"Frame":"Bề ngang","Build":"Vai và ngực","Waist":"Vòng eo"}:
        sculpt(parent,key,{"Frame":"Bề ngang","Build":"Vai và ngực","Waist":"Vòng eo"}[key])
    sculpt(parent,"NeckLength","Độ dài cổ")
    sculpt(parent,"NeckWidth","Bề rộng cổ")
    UI.label(parent,"Điều chỉnh theo từng người",18,UI.GOLD,true)
    var note := UI.label(parent,"Quần áo dùng chung khung xương và thay đổi theo dáng. Bấm vào số cạnh mỗi thanh để đặt lại.",16,UI.FAINT)
    note.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART

func pieces(parent: Control, keys: Array) -> void:
    for key in keys:
        var row := line(parent,TITLES[key],key)
        var back := UI.action(row,"‹",room.cycle.bind(key,-1),35,21)
        var value := UI.action(row,"",room.cycle.bind(key,1),35,16)
        value.add_theme_stylebox_override("normal",UI.box(Color("162c3d"),4))
        var next := UI.action(row,"›",room.cycle.bind(key,1),35,21)
        for btn in [back,next]:
            btn.size_flags_horizontal = SIZE_SHRINK_CENTER
            btn.custom_minimum_size.x=34
            btn.add_theme_color_override("font_color",UI.GOLD)
        for btn in [back,value,next]:
            btn.size_flags_vertical=SIZE_SHRINK_CENTER
            btn.tooltip_text="Đổi "+TITLES[key].to_lower()
        entries[key]=value

func swatches(parent: Control,key: String,caption: String) -> void:
    var row := line(parent,caption)
    chips[key]=[]
    for i in COLORS[key].size():
        var color := Color(COLORS[key][i])
        var btn := UI.action(row,"",room.dye.bind(key,Color.TRANSPARENT if i==0 else color),30)
        btn.tooltip_text="Mặc định" if i==0 else "#"+COLORS[key][i]
        btn.size_flags_vertical=SIZE_SHRINK_CENTER
        btn.add_theme_stylebox_override("hover",UI.box(color,7,Color.WHITE,2))
        btn.add_theme_stylebox_override("pressed",UI.box(color,7,UI.CYAN,2))
        chips[key].append(btn)

func refresh(gear: Dictionary) -> void:
    var shape: Dictionary = room.actor.proportions
    for k in ages:
        UI.mark(ages[k],k==Stature.age(shape))
    for k in figures:
        var active:=true
        for feature in Person.BUILDS[k]:
            if not is_equal_approx(shape.get(feature,0.),Person.BUILDS[k][feature]):
                active=false
        UI.mark(figures[k],active)
    for k in sliders:
        var v: float=Stature.height(shape) if k=="Height" else shape.get(k,0.)
        sliders[k].set_value_no_signal(v)
        if k=="Height":
            spin.set_value_no_signal(v)
        else:
            entries[k].text = "%+.2f"%v
    for key in gear:
        if key in entries:
            entries[key].text=NAMES.get(gear[key],String(gear[key]).capitalize())
            entries[key].add_theme_color_override("font_color",UI.FAINT if gear[key]=="" else UI.PALE)
    for key in chips:
        for i in chips[key].size():
            var hex: String = COLORS[key][i]
            var on: bool = room.actor.dyes.get(key,COLORS[key][0])==hex
            chips[key][i].add_theme_stylebox_override("normal",UI.box(Color(hex),7,UI.PALE if on else UI.DARK,3 if on else 1))
    UI.mark(ruler,room.stage.fixed_scale)

extends RefCounted
const UI = preload("res://studio/ui-kit.gd")
const LABELS := {"Smile":"Mỉm cười","Happy":"Vui","Sad":"Buồn","Angry":"Giận",
    "Surprised":"Ngạc nhiên","JoyfulEyes":"Mắt cười","BlinkLeft":"Nhắm trái",
    "BlinkRight":"Nhắm phải","MouthOpen":"Mở miệng","X":"Nhìn ngang","Y":"Nhìn dọc"}
var bars := {}
var actor

func setup(page: Control, hero) -> void:
    actor = hero
    var actions := UI.row(page)
    for key in ["","Smile","Happy","Sad"]:
        UI.action(actions,"Nét gốc" if key=="" else LABELS[key],preset.bind(key),33,15)
    var scroll := ScrollContainer.new()
    scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
    page.add_child(scroll)
    var list := UI.col(scroll,3)
    list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    for key in LABELS:
        var row := UI.row(list,6)
        UI.label(row,LABELS[key],16,UI.FAINT).custom_minimum_size.x = 108
        var bar := HSlider.new()
        bar.min_value = -1. if key in ["X","Y"] else 0.
        bar.max_value = 1.
        bar.step = .01
        bar.scrollable = false
        bar.custom_minimum_size.y = 27
        bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
        row.add_child(bar)
        bars[key] = bar
        bar.value_changed.connect(apply)
        var reset := UI.action(row,"0",bar.set_value.bind(0.),26,14)
        reset.size_flags_horizontal = Control.SIZE_SHRINK_END
        reset.custom_minimum_size.x = 32
        reset.tooltip_text = "Đặt lại"

func preset(key: String) -> void:
    for id in bars:
        bars[id].set_value_no_signal(1. if id==key else 0.)
    apply()

func apply(_value := 0.) -> void:
    if actor.equipment().head!="anime":
        return
    var weights := {}
    for id in bars:
        if id not in ["X","Y"]:
            weights[id] = bars[id].value
    actor.mix_expression(weights,Vector2(bars.X.value,bars.Y.value).limit_length(.99999))

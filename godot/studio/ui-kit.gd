extends RefCounted
const GOLD := Color("edce93")
const PALE := Color("f6edda")
const FAINT := Color("adc6d5")
const CYAN := Color("7fedd6")
const QUIET := Color("223b51")
const DARK := Color("101e30")

static func font(serif: bool) -> SystemFont:
    var f := SystemFont.new()
    f.font_names = PackedStringArray(["Georgia","Cambria","Times New Roman"] if serif else ["Segoe UI","Inter","Arial"])
    return f

static func theme() -> Theme:
    var t := Theme.new()
    t.default_font = font(false)
    t.default_font_size = 18
    t.set_color("font_color","Label",PALE)
    t.set_color("font_color","Button",PALE)
    t.set_color("font_hover_color","Button",Color.WHITE)
    t.set_color("font_pressed_color","Button",DARK)
    t.set_color("font_focus_color","Button",GOLD)
    t.set_color("font_hover_pressed_color","Button",DARK)
    t.set_stylebox("normal","Button",box(QUIET,4))
    t.set_stylebox("focus","Button",box(Color.TRANSPARENT,4,GOLD,1))
    t.set_stylebox("pressed","Button",box(GOLD,4))
    t.set_stylebox("hover_pressed","Button",box(PALE,4))
    t.set_stylebox("hover","Button",box(Color("335571"),4))
    return t

static func box(color: Color,r: int,c:=Color.TRANSPARENT,w:=0) -> StyleBoxFlat:
    var s := StyleBoxFlat.new()
    s.bg_color = color
    s.set_corner_radius_all(r)
    s.set_border_width_all(w)
    s.border_color = c
    return s

static func label(parent: Control,txt: String,sz: int,col:=PALE,serif:=false) -> Label:
    var l := Label.new()
    l.text = txt
    l.add_theme_color_override("font_color",col)
    l.add_theme_font_size_override("font_size",sz)
    if serif:
        l.add_theme_font_override("font",font(true))
    l.mouse_filter = Control.MOUSE_FILTER_IGNORE
    parent.add_child(l)
    return l

static func action(parent: Control,txt: String,handler: Callable,height:=42,sz:=17) -> Button:
    var btn := Button.new()
    btn.text = txt
    btn.custom_minimum_size = Vector2(0,height)
    btn.add_theme_font_size_override("font_size",sz)
    btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    btn.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
    btn.pressed.connect(handler)
    parent.add_child(btn)
    return btn

static func row(parent: Control,gap:=7) -> HBoxContainer:
    var bar := HBoxContainer.new()
    bar.add_theme_constant_override("separation",gap)
    parent.add_child(bar)
    return bar

static func col(parent: Control,gap:=7) -> VBoxContainer:
    var col := VBoxContainer.new()
    col.add_theme_constant_override("separation",gap)
    parent.add_child(col)
    return col

static func margin(parent: Control,inset: int) -> MarginContainer:
    var frame := MarginContainer.new()
    for side in ["left","top","right","bottom"]:
        frame.add_theme_constant_override("margin_"+side,inset)
    parent.add_child(frame)
    return frame

static func spacer(parent: Control,h: int) -> Control:
    var gap := Control.new()
    gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
    gap.custom_minimum_size.y = h
    parent.add_child(gap)
    return gap

static func mark(btn: Button,active: bool) -> void:
    btn.toggle_mode = true
    btn.set_pressed_no_signal(active)
    var fg := DARK if active else PALE
    btn.add_theme_color_override("font_pressed_color",DARK)
    btn.add_theme_color_override("font_focus_color",fg)

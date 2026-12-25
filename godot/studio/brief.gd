extends ColorRect
const UI = preload("res://studio/ui-kit.gd")
var room: Node3D
var edit := LineEdit.new()
var message: Label
var picker := FileDialog.new()

func setup(source: Node3D) -> void:
    room = source
    theme = UI.theme()
    set_anchors_and_offsets_preset(PRESET_FULL_RECT)
    color = Color("071424ca")
    var center := CenterContainer.new()
    add_child(center)
    center.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
    var card := PanelContainer.new()
    center.add_child(card)
    card.add_theme_stylebox_override("panel",UI.box(UI.DARK,12,UI.GOLD,1))
    card.custom_minimum_size.x = 730.
    var box := UI.col(UI.margin(card,36),15)
    var header := UI.row(box)
    var title := UI.label(header,"Tạo nhân vật",32,UI.PALE,true)
    title.size_flags_horizontal = SIZE_EXPAND_FILL
    var exit := UI.action(header,"Đóng",close,39,17)
    exit.size_flags_horizontal = SIZE_SHRINK_END
    exit.custom_minimum_size.x = 90
    UI.label(box,"Nhập tuổi, chiều cao từ 60 đến 225 cm, kiểu tóc, quần áo và trang bị.",18,UI.FAINT)
    box.add_child(edit)
    edit.max_length = 1024
    edit.placeholder_text = "Ông lão 70 tuổi cao 165 cm, tóc bạc, cầm trượng và sách phép"
    edit.custom_minimum_size.y = 57
    edit.add_theme_stylebox_override("normal",UI.box(Color("182d41"),4,UI.QUIET,2))
    edit.text_submitted.connect(submit)
    var row := UI.row(box)
    UI.action(row,"Ảnh hoặc JSON…",browse,48)
    var create := UI.action(row,"Áp dụng mô tả",func(): submit(edit.text),48)
    create.add_theme_stylebox_override("normal",UI.box(Color("236976"),4))
    message = UI.label(box,"",16,UI.CYAN)
    message.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    message.custom_minimum_size.y = 53
    add_child(picker)
    picker.file_mode = FileDialog.FILE_MODE_OPEN_FILE
    picker.access = FileDialog.ACCESS_FILESYSTEM
    picker.filters = PackedStringArray(["*.png,*.jpg,*.jpeg,*.webp ; Ảnh nhân vật","*.json ; Công thức nhân vật"])
    picker.file_selected.connect(import_image)
    hide()

func present() -> void:
    show()
    room.menu.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_DISABLED
    message.text = "Hoặc kéo ảnh toàn thân vào cửa sổ. Ảnh dùng để chọn dáng và màu trong thư viện hiện có. Xử lý cục bộ."
    edit.grab_focus()

func close() -> void:
    hide()
    room.menu.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_INHERITED
    room.menu.prompt.grab_focus()

func browse() -> void:
    picker.popup_centered_ratio(.74)

func submit(text: String) -> void:
    if room.from_text(text):
        close()
    else:
        message.text = "Kiểm tra mô tả và chiều cao trong khoảng 60–225 cm."

func import_image(file: String) -> void:
    if file.get_extension().to_lower()=="json":
        if room.apply_recipe(preload("res://agent/recipe.gd").resolve("--recipe",file)):
            close()
        else:
            present()
            message.text="Công thức chưa hợp lệ. Kiểm tra tệp JSON và giới hạn chiều cao."
    elif room.from_image(file):
        close()
    else:
        present()
        message.text = "Không thể đọc ảnh. Chọn ảnh nhân vật PNG, JPG hoặc WebP trên nền đơn giản."

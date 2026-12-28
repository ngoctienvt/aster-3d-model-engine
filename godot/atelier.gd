extends Node3D
const Hero = preload("res://character/lyra.tscn")
const Slots = preload("res://character/slots.gd")
const Describe = preload("res://agent/describe.gd")
const Recognise = preload("res://agent/recognise.gd")
const Stature = preload("res://character/stature.gd")
const Recipe = preload("res://agent/recipe.gd")
const FRAMING := [0.,.474,1.]
var actor = Hero.instantiate()
var stage := preload("res://studio/stage.gd").new()
const Menu = preload("res://studio/menu.gd")
const Brief = preload("res://studio/brief.gd")
var menu: Menu
var brief: Brief
var parts := preload("res://studio/explode.gd").new()
var camera := stage.camera
var clip := "Idle"
var cup_demo: Node3D
var frozen := false
var last_recipe := {}

func _ready() -> void:
    add_child(actor)
    add_child(stage)
    stage.setup(actor)
    add_child(parts)
    parts.setup(actor)
    actor.rotation.y = .21
    var args := OS.get_cmdline_user_args()
    if "--qa" in args:
        await get_tree().process_frame
        var status: int = await preload("res://agent/quality.gd").run(self,args)
        get_tree().quit(status)
        return
    if "--name" in args or "--catalog" in args or "--help" in args:
        await get_tree().process_frame
        var status: int = await preload("res://agent/batch.gd").run(actor,args,self)
        get_tree().quit(status)
        return
    if "--examples" in args and OS.has_feature("editor"):
        await get_tree().process_frame
        var status: int = await preload("res://tools/examples.gd").render(self,args)
        get_tree().quit(status)
        return
    if "--capture" in args:
        stage.set_process(false)
        stage.pivot = .5
        stage.update_view()
        await preload("res://tools/shoot.gd").shoot(self,args)
        return
    if "--show" in args and (args.size()!=2 or args[0]!="--show" or args[1] not in Slots.PRESETS or DisplayServer.get_name()=="headless"):
        push_error("Select a catalog preset using --show <id> with a display")
        get_tree().quit(2)
        return
    menu = Menu.new()
    brief = Brief.new()
    var ui := CanvasLayer.new()
    add_child(ui)
    ui.add_child(menu)
    menu.setup(self)
    ui.add_child(brief)
    brief.setup(self)
    get_window().files_dropped.connect(dropped)
    if "--show" in args:
        select(args[1])
    print("ATELIER_READY Godot ",Engine.get_version_info().string)
    if "--review" in args and OS.has_feature("editor"):
        await preload("res://tools/review.gd").capture(self)
        return
    if "--snapshot" in args:
        if "portrait" in args:
            frame(2)
            stage.zoom = 1.
        for preset in Slots.PRESETS:
            if preset in args:
                select(preset)
        for key in args:
            if key.begins_with("sect/") and actor.player.has_animation(key):
                play(key)
        for tab in menu.tabs:
            if tab in args:
                menu.show_tab(tab)
        if "scale" in args:
            lock_view()
        if "prompt" in args:
            open_input()
        if "split" in args:
            explode()
            parts.blend = 1.
            stage.spread = 1.
        for i in 12:
            await RenderingServer.frame_post_draw
        var folder := ProjectSettings.globalize_path("res://../shots").simplify_path()
        if not OS.has_feature("editor"):
            folder = OS.get_executable_path().get_base_dir().path_join("../shots").simplify_path()
        if DirAccess.make_dir_recursive_absolute(folder)!=OK:
            push_error("Cannot create screenshot directory")
            get_tree().quit(1)
            return
        var file := folder.path_join("atelier.png")
        print("SNAPSHOT ",file)
        get_tree().quit(get_viewport().get_texture().get_image().save_png(file))

func save_look() -> void:
    var folder := "user://outfits/"+Time.get_datetime_string_from_system().replace(":","-")+"-"+str(Time.get_ticks_msec())
    var success := preload("res://agent/exporter.gd").save(actor,folder,last_recipe)
    var info := AcceptDialog.new()
    info.title = "Aster Atelier"
    if success:
        info.dialog_text = "Đã lưu character.tscn và recipe.json. Dùng cùng thư mục res://character/.\n"+ProjectSettings.globalize_path(folder)
        info.add_button("Mở thư mục",true,"open")
        info.custom_action.connect(func(_id): OS.shell_open(ProjectSettings.globalize_path(folder)))
    else:
        info.dialog_text = "Không thể ghi hoặc kiểm tra scene. Xem nhật ký Godot."
    info.close_requested.connect(info.queue_free)
    info.confirmed.connect(info.queue_free)
    add_child(info)
    info.popup_centered()

func open_input() -> void:
    brief.present()

func dropped(files: PackedStringArray) -> void:
    if files.size()==1:
        brief.import_image(files[0])

func apply_recipe(recipe: Dictionary) -> bool:
    if is_instance_valid(cup_demo):
        play("Idle")
    if not Recipe.apply(actor,recipe):
        return false
    if clip.begins_with("sect/"):
        menu.picker.preview_gear(clip,true)
    last_recipe = recipe.duplicate(true)
    if last_recipe.get("input","")=="recipe" or last_recipe.get("height_source","") in ["text","override","manual"]:
        last_recipe.height_edited=true
    print("RECIPE ",JSON.stringify(recipe))
    menu.refresh()
    return true

func from_text(text: String) -> bool:
    return apply_recipe(Describe.make(text))

func from_image(file: String) -> bool:
    return apply_recipe(Recognise.make(file))

func select(key: String) -> void:
    apply_recipe(Recipe.resolve("--preset",key))

func change_age(group: String) -> void:
    if group not in Stature.AGES or group==Stature.age(actor.proportions):
        menu.refresh()
        return
    var gear: Dictionary = actor.equipment()
    var shape: Dictionary = actor.proportions.duplicate()
    var dyes: Dictionary = actor.dyes.duplicate()
    var male: bool = gear.head in ["kestrel","soren","orion"]
    shape.erase("Junior")
    shape.erase("Elder")
    var age_key := "scout" if male else "tide"
    if group=="child":
        age_key="page"
        shape.Junior=1.
        gear.weapon=""
        gear.offhand=""
        gear.back=""
        gear.train=""
        gear.facewear=""
        gear.belt=""
        gear.shoulders=""
        for slot in Slots.CHILD_OPTIONS:
            gear[slot] = Slots.CHILD_OPTIONS[slot][0]
    elif group=="elder":
        age_key = "sage" if male else "magus"
        shape.Elder=1.
        dyes.hair="d8d6de"
    if not last_recipe.get("height_edited",false):
        shape.Height = Stature.height(Slots.profile(age_key))
    var beast: bool=gear.head=="wolf"
    gear.head = "wolf" if beast else Slots.outfit(age_key).head
    if group=="elder" and not beast:
        gear.hair = Slots.outfit(age_key).hair
        gear.facewear = Slots.outfit(age_key).facewear
    elif gear.facewear=="beard":
        gear.facewear=""
    if group=="child" and gear.hair in ["cascade","anime-cascade"]:
        gear.hair = "anime-bob" if gear.hair=="anime-cascade" else "bob"
    var spec := {"input":"studio","height_source":"manual" if last_recipe.get("height_edited",false) else "preset","outfit":gear,"proportions":shape,"dyes":dyes,
        "height_edited":last_recipe.get("height_edited",false)}
    apply_recipe(spec)

func reshape(values: Dictionary) -> void:
    var shape: Dictionary = actor.proportions.duplicate()
    shape.merge(values,true)
    if actor.fit(shape):
        if "Height" in values:
            last_recipe.height_edited = true
            last_recipe.height_source = "manual"
        menu.refresh()

func vary_face() -> void:
    var identity_seed:=int(randi()&0x7fffffff)
    var altered:=preload("res://agent/identity.gd").generate(actor.proportions,identity_seed,false)
    if actor.fit(altered):
        last_recipe.identity_seed=identity_seed
        frame(2)

func restore_face() -> void:
    var shape: Dictionary=actor.proportions.duplicate()
    for key in Stature.FACE_FIELDS+["Cheeks","Eyes","Jaw"]:
        shape.erase(key)
    if actor.fit(shape):
        last_recipe.erase("identity_seed")
        menu.refresh()

func dye(key: String, hue: Color) -> void:
    var palette: Dictionary = actor.dyes.duplicate()
    if hue.a==0.:
        palette.erase(key)
    else:
        palette[key] = hue.to_html(false)
    if actor.set_dyes(palette):
        menu.refresh()

func lock_view() -> void:
    stage.fixed_scale = not stage.fixed_scale
    frame(0)

func wear(key: String) -> void:
    var outfit := Slots.outfit(key)
    for slot in ["body","head","hair","jewels","facewear","weapon","offhand","back","pouch","tail"]:
        outfit[slot] = actor.equipment()[slot]
    if actor.dress(Slots.fitted(outfit,actor.proportions)):
        var fabric: String = Slots.palette(key).get("fabric","")
        dye("fabric",Color(fabric) if fabric else Color.TRANSPARENT)
        menu.refresh()

func cycle(key: String,direction: int) -> void:
    var opts: Array = Slots.choices(key,actor.proportions)
    var current := opts.find(actor.equipment()[key])
    var next: String = opts[posmod(current+direction,opts.size())]
    if actor.equip(key,next):
        if key=="head":
            if next=="wolf":
                actor.equip("hair","mane")
            elif actor.equipment().hair=="mane":
                actor.equip("hair","swept")
        print("EQUIP ",key," ",next)
        menu.refresh()

func play(key: String) -> void:
    if is_instance_valid(cup_demo):
        cup_demo.stop()
        cup_demo=null
    if key.begins_with("sect/") and actor.player.has_animation(key):
        if actor.player.get_animation(key).get_meta("style")!=menu.picker.active:
            menu.picker.preview_gear(key)
        print("SECT_PLAY ",key)
    elif clip.begins_with("sect/") and (key=="CupSequence" or actor.player.has_animation(key)):
        menu.picker.preview_gear(key)
    if key=="CupSequence":
        if "offhand" in actor.worn:
            menu.refresh()
            var info:=AcceptDialog.new()
            info.dialog_text="Hãy tháo món ở tay phụ trước khi thử cầm cốc."
            info.confirmed.connect(info.queue_free)
            info.canceled.connect(info.queue_free)
            add_child(info)
            info.popup_centered()
            return
        actor.player.play("Idle")
        actor.player.advance(0.)
        cup_demo=preload("res://studio/cup-demo.gd").new()
        cup_demo.setup(actor)
        if not cup_demo.play():
            push_warning("Cup preview: "+actor.prop.last_error)
            play("Idle")
            return
    if key=="CupSequence" or actor.play_clip(key):
        clip = key
        if frozen:
            freeze()
        menu.refresh()

func explode() -> void:
    parts.toggle(not parts.expanded)
    stage.split = parts.expanded
    stage.frame(0.)
    menu.refresh()

func frame(i: int) -> void:
    if parts.expanded:
        explode()
    stage.frame(FRAMING[i])
    menu.refresh()

func freeze() -> void:
    frozen = not frozen
    actor.player.speed_scale = 0. if frozen else 1.
    actor.set_process(not frozen)
    menu.refresh()

func spin() -> void:
    stage.spin = not stage.spin
    menu.refresh()

func light() -> void:
    stage.lighting(stage.sun_index+1)
    menu.refresh()

func _unhandled_input(event: InputEvent) -> void:
    if not brief:
        return
    if brief.visible:
        if event.is_action_pressed("ui_cancel"):
            brief.close()
        return
    if event is InputEventMouseMotion:
        if event.button_mask & MOUSE_BUTTON_MASK_LEFT:
            if stage.spin:
                spin()
            actor.rotation.y += event.relative.x*.009
            stage.tilt = clampf(stage.tilt+event.relative.y*.0021,-.33,.54)
        elif event.button_mask & MOUSE_BUTTON_MASK_RIGHT:
            stage.pan = clampf(stage.pan+event.relative.y*.0018,-1.52,.24)
    if event is InputEventMouseButton and event.pressed and not parts.expanded:
        if event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
            var d := 1. if event.button_index==MOUSE_BUTTON_WHEEL_UP else -1.
            stage.target_zoom = clampf(stage.target_zoom+d*.082,0.,1.)
            menu.refresh()
    if event is InputEventKey and event.pressed and not event.echo:
        if get_viewport().gui_get_focus_owner() is LineEdit:
            return
        match event.keycode:
            KEY_1,KEY_2,KEY_3,KEY_4: select(["tide","dawn","jade","base"][event.keycode-KEY_1])
            KEY_5,KEY_6,KEY_7,KEY_8,KEY_9,KEY_0:
                select(["warden","ranger","magus","page","sage","tiny"][posmod(event.keycode-KEY_5,10)])
            KEY_E: explode()
            KEY_L: light()
            KEY_R: spin()
            KEY_F: frame(0 if stage.target_zoom>.6 else 2)
            KEY_P: freeze()
            KEY_H:
                menu.visible = not menu.visible
                if menu.visible:
                    menu.arrange()
                    menu.prompt.grab_focus()
                else:
                    stage.pivot = .5

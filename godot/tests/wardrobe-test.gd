extends SceneTree

const Hero = preload("res://character/lyra.tscn")
const Slots = preload("res://character/slots.gd")
const Exporter = preload("res://agent/exporter.gd")
const Describe = preload("res://agent/describe.gd")
const Recognise = preload("res://agent/recognise.gd")
const Vision = preload("res://agent/vision.gd")
const Batch = preload("res://agent/batch.gd")
const Recipe = preload("res://agent/recipe.gd")
const Stature = preload("res://character/stature.gd")
var passed := 0
var failed := 0

func expect(cond: bool, reason: String) -> void:
    if cond:
        passed+=1
    else:
        push_error(reason)
        failed+=1

func _initialize() -> void:
    check.call_deferred()

func check() -> void:
    if "--negative" in OS.get_cmdline_user_args():
        expect(false,"runner self-check")
    for test in ["rig","swap","interrupt","text_input","profiles","identities","reference","storage","screen"]:
        var done = await call(test)
        expect(done==true,"incomplete "+test)
    print("TESTS_COMPLETE passed=",passed," failed=",failed)
    quit(1 if failed>0 else 0)

func rig() -> bool:
    var actor = Hero.instantiate()
    root.add_child(actor)
    for key in Slots.PRESETS:
        var gear := Slots.outfit(key)
        expect(actor.dress(gear),key)
        expect(Exporter.check(actor,gear),"invalid bind or materials "+key)
    # Grip targets depend on held gear. Test shape inputs on an empty-handed actor.
    expect(actor.dress(Slots.outfit("base")),"unarmed shape fixture")
    expect(not actor.fit({"Frame":2.}),"bad scale")
    expect(actor.fit({"Frame":-.65,"Cheeks":.42}),"shape")
    expect(actor.equip("skirt","lotus"),"fit skirt")
    for piece in actor.worn.values():
        if piece.get_blend_shape_count()>0:
            expect(piece.mesh.blend_shape_mode==Mesh.BLEND_SHAPE_MODE_NORMALIZED,"shape mode")
        for idx in piece.get_blend_shape_count():
            var target: String = piece.mesh.get_blend_shape_name(idx)
            expect(is_equal_approx(piece.get_blend_shape_value(idx),actor.proportions.get(target,0.)),"shape mismatch "+target)
    actor.dress(Slots.outfit("base"))
    for back in ["wings","quiver"]:
        expect(actor.equip("back",back),"back "+back)
        var part: MeshInstance3D = actor.worn.back
        var idx := part.find_blend_shape_by_name("ManeRoom")
        expect(part.get_blend_shape_value(idx)==1.,"back clearance")
        actor.equip("hair","bob")
        expect(part.get_blend_shape_value(idx)==0.,"short hair clearance")
        actor.equip("hair","cascade")
        var hair: MeshInstance3D=actor.worn.hair
        var morph:=hair.find_blend_shape_by_name(back.capitalize())
        expect(hair.get_blend_shape_value(morph)==1.,"gather long hair")
        actor.equip("back","")
        expect(hair.get_blend_shape_value(morph)==0.,"release hair")
    expect(not actor.equip("body",""),"removed body")
    expect(not actor.equip("top","../any"),"invalid path")
    expect(not actor.equip("hair","tunic"),"wrong slot")
    expect(not actor.dress({"top":"jabot"}),"missing body")
    expect(not actor.set_dyes({"hair":"bad-color"}),"bad colour")
    expect(not actor.set_dyes({"alien":"fff000"}),"bad material")
    expect(actor.equipment()==Slots.outfit("base"),"invalid command changed clothing")
    actor.free()
    return true

func swap() -> bool:
    var actor = Hero.instantiate()
    root.add_child(actor)
    var ref: Skeleton3D = actor.rig
    var body_id: int = actor.worn.body.get_instance_id()
    for clip in ["Idle","Walk","Salute"]:
        actor.player.play(clip)
        actor.player.seek(.641,true)
        var at: float = actor.player.current_animation_position
        var prev := ref.get_bone_global_pose(ref.find_bone("ElbowR"))
        for slot in Slots.OPTIONS:
            for piece in Slots.OPTIONS[slot]:
                expect(actor.equip(slot,piece),"equip "+piece)
                expect(actor.equipment()[slot]==piece,"wrong piece")
                expect(actor.rig==ref and ref.get_child_count()==actor.worn.size(),"rig changed or duplicate mesh")
                expect(actor.player.current_animation==clip and actor.player.current_animation_position==at,"clip interrupted")
                expect(ref.get_bone_global_pose(ref.find_bone("ElbowR")).is_equal_approx(prev),"pose changed")
                expect(body_id==actor.worn.body.get_instance_id(),"body changed")
        actor.player.advance(.143)
        expect(not ref.get_bone_global_pose(ref.find_bone("ElbowR")).is_equal_approx(prev),"motion stopped")
    actor.free()
    return true

func interrupt() -> bool:
    var a = Hero.instantiate()
    var b = Hero.instantiate()
    root.add_child(a)
    root.add_child(b)
    a.set_dyes({"hair":"210b44"})
    expect(a.materials.hair!=b.materials.hair,"shared tint on actors")
    expect(a.materials.hair.get_shader_parameter("dye_hair")!=b.materials.hair.get_shader_parameter("dye_hair"),"tint leaked")
    expect(a.worn.hair.mesh==b.worn.hair.mesh,"mesh not shared")
    expect(not a.play_clip("missing"),"accepted missing clip")
    a.free()
    b.free()
    return true

func text_input() -> bool:
    var sample := Describe.make("tóc đen ngắn, mắt tím, váy đỏ, không tà áo, tháo giáp vai")
    expect(sample.outfit.hair=="bob" and sample.dyes.hair=="19172c","black bob")
    expect(sample.outfit.train=="" and sample.outfit.shoulders=="","removal")
    expect(sample.outfit.skirt=="petals" and sample.dyes.iris=="8752b4","dyes")
    sample = Describe.make("tóc búi, cổ trang, áo xanh ngọc")
    expect(sample.outfit.top=="silk" and sample.outfit.hair=="buns","hanfu")
    expect(sample.dyes.fabric=="1faf9f","teal")
    sample = Describe.make("long silver hair, blue eyes, no boots")
    expect(sample.dyes.hair=="bccce5" and sample.dyes.iris=="3481d8" and sample.outfit.boots=="","English")
    sample=Describe.make("Ông lão 70 tuổi cao 165 cm tóc bạc cầm trượng và sách phép")
    expect(sample.outfit.head=="orion" and sample.outfit.weapon=="staff" and sample.outfit.offhand=="book","mage gear")
    expect(sample.proportions.Height==165. and sample.proportions.Elder==1. and sample.dyes.hair=="becce5","mage")
    sample=Describe.make("Hiền giả tóc bạc dùng pháp trượng cùng sách")
    expect(sample.outfit.weapon=="staff" and sample.outfit.head=="orion" and sample.outfit.facewear=="beard","sage equipment")
    sample=Describe.make("Bé gái 8 tuổi cao 125 cm áo xanh quần dài")
    expect(sample.outfit.head=="piper" and sample.outfit.weapon=="" and sample.outfit.skirt=="breeches","child gear")
    expect(sample.proportions.Height==125. and sample.dyes.fabric=="319ddb","child dimensions")
    sample=Describe.make("nam chiến binh cao 190 cm vai rộng mặc giáp bạc cầm đại kiếm và khiên")
    expect(sample.outfit.weapon=="greatsword" and sample.outfit.offhand=="shield" and sample.outfit.top=="cuirass","warrior gear")
    expect(sample.proportions.Height==190. and sample.proportions.Build>.75 and sample.dyes.fabric=="becce5","warrior build")
    for prompt in ["cao 60cm","cao 60 cm","người lớn cao 0,60 m","bé gái 0.6m","bé cao 60","child 60 cm tall"]:
        sample=Describe.make(prompt)
        expect(sample.proportions.Height==60.,prompt)
    expect(Stature.age(Describe.make("người lớn cao 60cm").proportions)=="adult","short adult")
    expect(Stature.age(Describe.make("con nít cao 1m35").proportions)=="child","child")
    expect(Describe.make("An adult man 1.82m tall").proportions.Height==182.,"metres")
    expect(Describe.make("cao 1m65").proportions.Height==165.,"vn units")
    expect(Describe.make("cao 2 mét").proportions.Height==200.,"vn metres")
    for prompt in ["cao 59 cm","cao 226cm","cao -120 cm","height 0.59m","cao 2m30"]:
        expect(Describe.make(prompt).is_empty(),"invalid height "+prompt)
    expect(Describe.make("").is_empty(),"empty prompt")
    expect(Describe.make("x".repeat(1025)).is_empty(),"large prompt")
    return true

func profiles() -> bool:
    var actor = Hero.instantiate()
    root.add_child(actor)
    var ref = actor.rig
    for key in Slots.PRESETS:
        var preset := Recipe.resolve("--preset",key)
        expect(Recipe.apply(actor,preset),"preset "+key)
        expect(actor.equipment()==Slots.outfit(key) and actor.proportions==Slots.profile(key),"profile mismatch "+key)
        actor.blink(1.)
        var face: MeshInstance3D = actor.worn.head
        expect(face.get_blend_shape_value(face.find_blend_shape_by_name("Blink"))==1.,"blink "+key)
        actor.blink(0.)
        for grip in ["GripR","GripL"]:
            var i: int = actor.worn.body.find_blend_shape_by_name(grip)
            var held: bool = actor.worn.has("weapon" if grip=="GripR" else "offhand")
            expect(actor.worn.body.get_blend_shape_value(i)==float(held),"grip "+key)
        for height in [60.,101.3,165.,225.]:
            var shape := Slots.profile(key)
            shape.Height=height
            expect(actor.fit(shape),"height "+str(height))
            expect(actor.rig==ref and actor.scale==Vector3.ONE,"scale leaked to root")
            for clip in ["Walk","Idle","Salute"]:
                actor.player.play(clip)
                actor.player.seek(.31,true)
                expect(is_equal_approx(ref.get_bone_pose_scale(ref.find_bone("Head")).x,Stature.head_ratio(shape)),clip+" lost head size")
                expect(is_equal_approx(ref.get_bone_pose_scale(ref.find_bone("ThighL")).x,Stature.leg_ratio(shape)),clip+" lost leg length")
    for bad in [{"Height":59.99},{"Height":225.1},{"Height":NAN},{"Height":"165"},{"Junior":1.,"Elder":1.},{"Junior":.25}]:
        expect(not actor.fit(bad),"bad profile accepted "+str(bad))
    var override := Batch.specification(PackedStringArray(["--name","short","--preset","tide","--height","60"]))
    expect(override.proportions.Height==60.,"override height")
    expect(Batch.specification(PackedStringArray(["--name","outside","--preset","tide","--height","59"])).is_empty(),"height boundary")
    expect(Batch.specification(PackedStringArray(["--name","ok","--preset","tide","--other","65"])).is_empty(),"unknown CLI switch")
    expect(Batch.catalog().presets.size()==Slots.PRESETS.size(),"agent catalog missing presets")
    var old: Dictionary = actor.equipment()
    expect(not Recipe.apply(actor,{"outfit":Slots.outfit("page"),"dyes":{"hair":"?"},"proportions":{"Junior":1.}}),"bad dye")
    expect(actor.equipment()==old,"bad request changed equipment")
    expect(actor.fit({"Junior":1.,"Height":60.}),"60 cm")
    expect(not actor.equip("top","") and not actor.equip("skirt","") and not actor.equip("skirt","petals"),"missing coverage")
    expect(actor.equip("top","smock") and actor.equip("skirt","slacks"),"child swap")
    expect(not Recipe.apply(actor,{"outfit":Slots.outfit("base"),"proportions":{"Junior":1.}}),"child outfit boundary")
    expect(not Recipe.safe_label("../outside") and not Recipe.safe_label("nul"),"outside output")
    actor.free()
    return true

func identities() -> bool:
    var source:="Tóc bạc mắt xanh, hốc mắt sâu, sống mũi cao, mắt xa nhau, môi đầy, cằm dài, mày xếch, mỉm cười"
    var base:=Describe.make(source)
    expect(base.dyes.get("iris")=="319ddb","chin changed iris colour")
    expect(not Describe.make("mắt to, cằm ngắn, da nâu").dyes.has("iris"),"unwanted orange iris")
    expect(Describe.make("mắt màu cam, tóc bạc").dyes.iris=="db6f37","genuine orange iris")
    for field in Stature.FACE_FIELDS:
        expect(base.proportions.get(field,0.)>.5,"parse shape "+field)
    var args:=PackedStringArray(["--name","group","--text",source,"--height","185","--seed","412"])
    var a:=Batch.specification(args)
    var b:=Batch.specification(args)
    expect(a==b and a.proportions.Height==185.,"repeatable face")
    args[-1]="413"
    var c:=Batch.specification(args)
    expect(a.proportions!=c.proportions and a.outfit==c.outfit,"identity variation")
    expect(c.proportions.Bridge==a.proportions.Bridge,"overrode explicit trait")
    args[-1]="-3"
    expect(Batch.specification(args).is_empty(),"invalid seed")
    var actor=Hero.instantiate()
    root.add_child(actor)
    var meter=preload("res://agent/pose-meter.gd").new()
    meter.actor=actor
    for head in Slots.OPTIONS.head:
        a.outfit.head=head
        expect(Recipe.apply(actor,a),"identity "+head)
        var item: MeshInstance3D=actor.worn.head
        for field in Stature.FACE_FIELDS:
            var idx:=item.find_blend_shape_by_name(field)
            expect(idx>=0 and is_equal_approx(item.get_blend_shape_value(idx),a.proportions[field]),head+" "+field)
        var first: PackedVector3Array=meter.points("head")
        actor.fit({"Bridge":-.78,"Chin":-.81,"Smile":-.86})
        var updated: PackedVector3Array=meter.points("head")
        var moved:=0
        for idx in first.size():
            if updated[idx].is_finite() and first[idx].distance_to(updated[idx])>.002:
                moved+=1
        expect(moved>250,"no sculpted vertices "+head)
    actor.free()
    return true

func reference() -> bool:
    var blank := Image.create(64,64,false,Image.FORMAT_RGB8)
    blank.fill(Color.BLACK)
    expect(Recognise.predict(blank).is_empty(),"blank image")
    expect(not Vision.valid_image("../local.jpg"),"relative file")
    expect(not Vision.valid_image("res://character/lyra.tscn"),"invalid extension")
    var file := ProjectSettings.globalize_path("res://../shots/reference.png")
    expect(Vision.valid_image(file),"missing image fixture")
    var spec := Recognise.make(file)
    expect(Slots.valid(spec.outfit),"invalid prediction")
    expect(spec.outfit.hair=="cascade" and spec.outfit.top!="" and spec.outfit.skirt!="","reference appearance")
    return true

func storage() -> bool:
    var actor = Hero.instantiate()
    root.add_child(actor)
    for key in Slots.PRESETS:
        expect(Recipe.apply(actor,Recipe.resolve("--preset",key)),"storage fit "+key)
        actor.play_clip("Walk")
        actor.player.advance(.3)
        expect(Exporter.save(actor,"user://tests/"+key,{}),"archive "+key)
    actor.free()
    return true

func screen() -> bool:
    var app = load("res://atelier.tscn").instantiate()
    root.add_child(app)
    await process_frame
    await process_frame
    expect(root.gui_get_focus_owner()!=null,"no focus")
    for key in app.menu.tabs:
        app.menu.show_tab(key)
        await process_frame
        expect(app.menu.pages[key].visible and app.menu.panel.get_rect().end.y<=app.menu.size.y,"overflow "+key)
    app.select("tiny")
    var body_before: Dictionary=app.actor.equipment()
    app.vary_face()
    expect(app.actor.proportions.has("Bridge") and app.actor.equipment()==body_before,"vary face")
    app.restore_face()
    expect(not app.actor.proportions.has("Bridge") and app.actor.proportions.Height==60.,"restore face")
    expect(app.menu.editor.spin.value==60.,"missing tiny preset")
    app.menu.editor.spin.value=75.
    expect(app.actor.proportions.Height==75.,"height control")
    app.change_age("elder")
    expect(app.actor.proportions.Height==75. and Stature.age(app.actor.proportions)=="elder","age independence")
    app.select("warden")
    app.wear("ranger")
    expect(app.actor.worn.head.name=="kestrel" and app.actor.worn.skirt.name=="breeches" and app.actor.worn.weapon.name=="greatsword","wardrobe only")
    app.lock_view()
    expect(app.stage.fixed_scale,"locked camera")
    app.select("tide")
    app.play("Walk")
    app.explode()
    app.parts._process(1.)
    expect(app.parts.copies.size()==9,"separation")
    app.select("jade")
    app.cycle("skirt",1)
    app.explode()
    app.parts._process(1.)
    expect(app.parts.copies.is_empty(),"copies after dressing")
    for item in app.actor.worn.values():
        expect(item.visible,"hidden after dressing")
    app.freeze()
    expect(app.actor.player.speed_scale==0.,"pause")
    app.play("Idle")
    expect(app.actor.player.speed_scale==1.,"resume")
    app.actor.equip("offhand","")
    app.play("CupSequence")
    expect(app.cup_demo!=null and app.actor.prop.active,"cup preview")
    app.actor.player.advance(.46)
    app.play("Walk")
    expect(app.cup_demo==null and not app.actor.prop.active,"leave cup preview")
    app.open_input()
    expect(app.brief.visible,"no input")
    app.brief.submit("tóc đen ngắn, mắt xanh, váy đỏ")
    expect(app.actor.worn.hair.name=="bob" and not app.brief.visible,"input not applied")
    app.free()
    return true

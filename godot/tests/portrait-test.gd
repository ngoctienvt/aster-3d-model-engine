extends SceneTree

const Slots = preload("res://character/slots.gd")
const Hero = preload("res://character/lyra.tscn")
const Describe = preload("res://agent/describe.gd")
const Exporter = preload("res://agent/exporter.gd")
const Portrait = preload("res://character/portrait.gdshader")
var failures := 0

func check(ok: bool, message: String) -> void:
    if not ok:
        push_error(message)
        failures+=1

func _initialize() -> void:
    run.call_deferred()

func run() -> void:
    check(not Portrait.get_shader_uniform_list().is_empty(),"portrait shader")
    var actor = Hero.instantiate()
    root.add_child(actor)
    var old = actor.equipment()
    var skin_index: int = actor.worn.body.mesh.surface_find_by_name("skin")
    var old_skin = actor.worn.body.get_surface_override_material(skin_index)
    check(not actor.set_expression(.1,.2),"unsupported head")
    for prompt in ["Nữ kiếm khách bán hiện thực","Lian","semi-realistic swordswoman"]:
        var gear=Describe.make(prompt).outfit
        check(gear.head=="lian" and gear.hair=="silktail",prompt+str(gear))
    check(actor.dress(Slots.outfit("lian")),"equip preset")
    check(actor.worn.body.get_surface_override_material(skin_index).shader==Portrait,"neck shading")
    check(actor.fit({"Smile":.25,"Eyes":-.31,"Bridge":.32}),"fit")
    var mesh=actor.worn.head
    var smile=mesh.find_blend_shape_by_name("Smile")
    check(actor.set_expression(.84,-.16,Vector2(.31,.12)),"expression")
    check(mesh.get_blend_shape_value(smile)==1.,"limit smile")
    check(not actor.set_expression(NAN,0.),"nonfinite weight")
    check(not actor.set_expression(0.,0.,Vector2(1.,1.)),"invalid gaze")
    check(actor.materials.cornea.get_shader_parameter("gaze")==Vector2(.31,.12),"gaze changed after rejection")
    actor.blink(1.)
    check(mesh.get_blend_shape_value(mesh.find_blend_shape_by_name("Blink"))==1.,"blink")
    check(is_equal_approx(mesh.get_blend_shape_value(mesh.find_blend_shape_by_name("BlinkEyes")),-.31),"eye scale")
    check(actor.set_expression(0.,0.),"reset")
    check(mesh.get_blend_shape_value(smile)==.25,"lost identity")
    check(actor.set_dyes({"skin":"ad745c","iris":"502512","hair":"19171c"}),"dye")
    check(actor.play_clip("Walk"),"walk")
    check(Exporter.check(actor,Slots.outfit("lian")),"bind")
    check(actor.dress(old),"restore old")
    check(actor.worn.body.get_surface_override_material(skin_index)==old_skin,"legacy shader not restored")
    check(actor.equip("head","lian"),"reequip")
    check(actor.materials.cornea.get_shader_parameter("gaze")==Vector2.ZERO,"gaze leak")
    actor.free()
    print("PORTRAIT_TEST failures=",failures)
    quit(1 if failures else 0)

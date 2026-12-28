extends SceneTree
const Recipe = preload("res://agent/recipe.gd")
const Proof = preload("res://agent/proof.gd")
const Exporter = preload("res://agent/exporter.gd")
var actor = preload("res://character/lyra.tscn").instantiate()
var stage = preload("res://studio/stage.gd").new()
var camera = stage.camera
var failures := 0
var checks := 0

func check(value: bool, title: String) -> void:
    checks+=1
    if not value:
        push_error(title)
        failures+=1

func _initialize() -> void:
    run.call_deferred()

func weight(key: String) -> float:
    var head: MeshInstance3D = actor.worn.head
    return head.get_blend_shape_value(head.find_blend_shape_by_name(key))

func run() -> void:
    var out := ProjectSettings.globalize_path("res://../results/aster-anime").simplify_path()
    root.add_child(actor)
    root.add_child(stage)
    stage.setup(actor)
    stage.pivot=.5
    stage.set_process(false)
    actor.set_process(false)
    var gpu := DisplayServer.get_name()!="headless"
    var poses := [{},{"Happy":.9,"JoyfulEyes":1.},{"BlinkLeft":1.,"Smile":.8},{"Surprised":1.},{"Angry":1.},{"Sad":1.}]
    var size := 310
    var sheet := Image.create(size*poses.size(),size*3,false,Image.FORMAT_RGB8)
    var lights := Image.create(size*3,size*3,false,Image.FORMAT_RGB8)
    var template: Mesh
    check(not preload("res://character/anime.gdshader").get_shader_uniform_list().is_empty(),"shader")
    check(Recipe.resolve("--text","Nữ kiếm khách anime mắt to").outfit.head=="anime","text route")
    for text in ["Tóc dài anime","Nhân vật anime tóc ngắn","Anime song hoàn"]:
        var choice := Recipe.resolve("--text",text)
        check(choice.outfit.hair.begins_with("anime-"),"anime hair from prompt "+text)
    check(Recipe.resolve("--text","Tóc ngắn").outfit.hair=="bob","legacy hair prompt")
    check(Recipe.resolve("--text","Anime không tóc").outfit.hair=="","bald prompt")
    var masks := []
    for row in 3:
        var id: String = ["lan","mai","yen"][row]
        var original := Recipe.resolve("--recipe",out.path_join(id+".json"))
        var spec := Recipe.resolve("--preset","anime" if id=="lan" else "anime-"+id)
        check(spec.proportions==original.proportions and spec.dyes==original.dyes,"identity "+id)
        check(spec.outfit.hair=="anime-"+original.outfit.hair,"hairstyle "+id)
        if not Recipe.apply(actor,spec):
            push_error("Failed to load "+id)
            quit(1)
            return
        check(Exporter.check(actor,spec.outfit),"bindings "+id)
        var skin: ShaderMaterial = actor.materials["anime-skin"]
        var hair: ShaderMaterial = actor.materials["anime-hair"]
        var mask: Texture2D = skin.get_shader_parameter("bang_sdf")
        check(mask!=null and mask.get_size()==Vector2(768,768) and mask not in masks,"unique shadow "+id)
        check(actor.materials["anime-eye"].get_shader_parameter("bang_sdf")==mask,"eye shadow "+id)
        check(mask!=null and mask.resource_path.ends_with(spec.outfit.hair+"-shadow.res"),"external shadow "+id)
        masks.append(mask)
        check(skin.next_pass.shader==preload("res://character/anime-edge.gdshader") and hair.next_pass.shader==skin.next_pass.shader,"outline")
        check(skin.get_shader_parameter("face_sdf").get_size()==Vector2(512,512),"face threshold map")
        check(hair.get_shader_parameter("band_ramp").get_size()==Vector2(512,16),"specular bands")
        for part in [actor.worn.head,actor.worn.hair]:
            check(part.mesh.get_meta("far_triangles")<part.mesh.get_meta("near_triangles"),"LOD "+part.name)
        if row==0:
            template=actor.worn.head.mesh
        check(actor.worn.head.mesh==template,"shared topology")
        check(template.get_blend_shape_count()==22 and template.get_blend_shape_name(20)==&"Taper" and template.get_blend_shape_name(21)==&"Almond","shape count")
        check(actor.mix_expression({"BlinkLeft":1.}),"wink")
        check(weight("BlinkLeft")==1. and weight("BlinkRight")==0.,"asymmetry")
        check(is_equal_approx(weight("ScaleLeft"),spec.proportions.get("Eyes",0.)),"identity correction")
        for invalid in [{"Happy":NAN},{"Sad":-1},{"Open":1.},{"Smile":"1"},{"Angry":1.1}]:
            check(not actor.mix_expression(invalid) and weight("BlinkLeft")==1.,"atomic rejection")
        check(not actor.mix_expression({},Vector2(0,2)),"invalid gaze")
        check(actor.mix_expression({"BlinkRight":1.,"MouthOpen":.6}),"open wink")
        check(weight("BlinkRight")==1. and is_equal_approx(weight("Open"),.6),"open weight")
        for col in poses.size():
            Proof.focus(self,"portrait")
            actor.rotation.y = .025
            camera.position.z *= .78
            var gaze := Vector2(.52,.18) if col==2 else Vector2.ZERO
            check(actor.mix_expression(poses[col],gaze),"pose")
            if gpu:
                for frame in 3:
                    await RenderingServer.frame_post_draw
                var img:=root.get_texture().get_image()
                img.convert(Image.FORMAT_RGB8)
                img.resize(size,size,Image.INTERPOLATE_LANCZOS)
                sheet.blit_rect(img,Rect2i(0,0,size,size),Vector2i(col,row)*size)
        actor.mix_expression({})
        check(is_equal_approx(weight("Smile"),spec.proportions.get("Smile",0.)) and weight("Open")==0.,"restore")
        if gpu:
            Proof.focus(self,"portrait")
            actor.rotation.y = .2
            camera.position.z *= .78
            for light in 3:
                stage.lighting(light)
                for frame in 3:
                    await RenderingServer.frame_post_draw
                var img := root.get_texture().get_image()
                img.convert(Image.FORMAT_RGB8)
                img.resize(size,size,Image.INTERPOLATE_LANCZOS)
                lights.blit_rect(img,Rect2i(0,0,size,size),Vector2i(light,row)*size)
            stage.lighting(0)
    var second = preload("res://character/lyra.tscn").instantiate()
    root.add_child(second)
    check(Recipe.apply(second,Recipe.resolve("--preset","anime-mai")),"second actor")
    var other_outline: ShaderMaterial = second.materials["anime-hair"].next_pass
    var initial_color: Color = other_outline.get_shader_parameter("pigment")
    check(actor.set_dyes({"hair":"94badd"}),"blue hair dye")
    var chosen: Color = actor.materials["anime-hair"].next_pass.get_shader_parameter("pigment")
    check(chosen.is_equal_approx(Color("94badd")) and other_outline.get_shader_parameter("pigment")==initial_color,"isolated outline")
    check(actor.equip("hair",""),"remove fringe")
    check(actor.materials["anime-skin"].get_shader_parameter("bang_sdf")==null,"remove shadow")
    check(second.materials["anime-skin"].get_shader_parameter("bang_sdf")==masks[1],"actor isolation")
    check(actor.equip("hair","buns") and actor.materials["anime-eye"].get_shader_parameter("bang_sdf")==null,"legacy hair")
    check(actor.equip("hair","anime-cascade"),"switch back")
    for gear in ["quiver","wings"]:
        check(actor.equip("back",gear),"wear "+gear)
        var item: MeshInstance3D = actor.worn.hair
        check(item.get_blend_shape_value(item.find_blend_shape_by_name(gear.capitalize()))==1.,"hair fit "+gear)
        item=actor.worn.back
        check(item.get_blend_shape_value(item.find_blend_shape_by_name("ManeRoom"))==1.,"equipment fit "+gear)
    second.free()
    var head_index: int = actor.rig.find_bone("Head")
    actor.rig.set_bone_pose_rotation(head_index,Quaternion(Vector3.UP,.55))
    actor.rig.force_update_all_bone_transforms()
    await process_frame
    await process_frame
    var axis: Basis = actor.materials["anime-skin"].get_shader_parameter("head_axes")
    check(absf(axis.z.x)>.3 and is_equal_approx(axis.determinant(),1.),"light follows bone")
    check(actor.equip("head","mei") and not actor.mix_expression({"Smile":1.}),"old head")
    if gpu:
        check(lights.save_png(out.path_join("lighting.png"))==OK,"save lighting")
        check(sheet.save_png(out.path_join("expressions.png"))==OK,"save sheet")
    actor.free()
    stage.free()
    print("ANIME_TEST checked=",checks," failed=",failures)
    quit(1 if failures else 0)

extends SceneTree
# Deterministic contact sheets from the in-game rig. Arguments are restricted to local fixtures.
const Recipe = preload("res://agent/recipe.gd")
const Proof = preload("res://agent/proof.gd")
var actor = preload("res://character/lyra.tscn").instantiate()
var stage = preload("res://studio/stage.gd").new()
var camera = stage.camera
var failures := 0
var out := ProjectSettings.globalize_path("res://../results/anime-studio").simplify_path()
var images := {}

func _initialize() -> void:
    run.call_deferred()

func capture(angle: float, slot: int, name_id: String, pose: Dictionary={}, gaze:=Vector2.ZERO, zoom:=.785) -> Image:
    if slot>=0:
        stage.lighting(slot)
    Proof.focus(self,"portrait")
    actor.rotation.y=angle
    camera.position.z*=zoom
    if not actor.mix_expression(pose,gaze):
        failures+=1
    for i in 3:
        await RenderingServer.frame_post_draw
    var frame:=root.get_texture().get_image()
    frame.convert(Image.FORMAT_RGB8)
    if not name_id.is_empty():
        if frame.save_png(out.path_join(name_id+".png"))!=OK:
            failures+=1
        images[name_id]=str(frame.get_size())
    return frame

func variations() -> void:
    var size := 284
    var sheet := Image.create(size*4,size*3,false,Image.FORMAT_RGB8)
    var hues := ["462e49","18151f","e5b56f","8b3941","b1c7ef","9a6b82","583c2e","4f705c","75537c","433351","4d718f","d6d1cc"]
    var recipes := []
    for i in 12:
        var spec := Recipe.resolve("--preset","anime")
        var id := 307+47*i
        spec.proportions = preload("res://agent/identity.gd").generate(spec.proportions,id,false)
        spec.outfit.hair = ["anime-cascade","anime-buns","anime-bob"][i%3]
        spec.outfit.jewels = "pins" if i%3==1 else ""
        spec.dyes.hair = hues[i]
        spec.dyes.iris = ["b0602f","249795","6b70bd","9f4977"][i%4]
        spec.dyes.skin = ["ffe2d1","ffe2d1","f5c4a0","ab6950"][i%4]
        recipes.append(spec)
        if not Recipe.apply(actor,spec):
            push_error("Could not apply identity "+str(id))
            failures+=1
            continue
        var img := await capture(.1,0,"",{},Vector2.ZERO,.77)
        img.resize(size,size,Image.INTERPOLATE_LANCZOS)
        sheet.blit_rect(img,Rect2i(0,0,size,size),Vector2i(i%4,floori(i/4.))*size)
    if sheet.save_png(out.path_join("variants.png"))!=OK:
        failures+=1
    var log_file := FileAccess.open(out.path_join("variants.json"),FileAccess.WRITE)
    if not log_file:
        failures+=1
        return
    log_file.store_string(JSON.stringify(recipes,"  "))
    log_file.close()

func light_sweep() -> void:
    var size := 270
    var sheet := Image.create(size*5,size*2,false,Image.FORMAT_RGB8)
    stage.lighting(0)
    var angles := [-145.,-95.,-90.,-85.,-50.,0.,50.,85.,90.,95.]
    for i in angles.size():
        var a := deg_to_rad(angles[i])
        actor.set_key_light(Vector3(sin(a),.46,cos(a)))
        var img:=await capture(0.,-1,"",{},Vector2.ZERO,.73)
        img.resize(size,size,Image.INTERPOLATE_LANCZOS)
        sheet.blit_rect(img,Rect2i(0,0,size,size),Vector2i(i%5,floori(i/5.))*size)
    if sheet.save_png(out.path_join("sweep.png"))!=OK:
        failures+=1

func run() -> void:
    var args:=OS.get_cmdline_user_args()
    if DisplayServer.get_name()=="headless" or args.size()!=1 or args[0] not in ["after","draft"]:
        quit(2)
        return
    out=out.path_join(args[0])
    if DirAccess.make_dir_recursive_absolute(out)!=OK:
        quit(1)
        return
    root.add_child(actor)
    root.add_child(stage)
    stage.setup(actor)
    stage.pivot=.5
    stage.set_process(false)
    actor.set_process(false)
    root.mesh_lod_threshold=.1
    var size := 340
    var sheet := Image.create(size*4,size*3,false,Image.FORMAT_RGB8)
    var poses := Image.create(size*4,size*3,false,Image.FORMAT_RGB8)
    for j in 3:
        var id: String = ["yen","lan","mai"][j]
        var spec := Recipe.resolve("--preset","anime" if id=="lan" else "anime-"+id)
        if not Recipe.apply(actor,spec):
            push_error("Missing fixture "+id)
            quit(1)
            return
        for i in 4:
            var img := await capture([.055,.65,-.38,1.36][i],[0,1,2,0][i],id+str(i))
            img.resize(size,size,Image.INTERPOLATE_LANCZOS)
            sheet.blit_rect(img,Rect2i(0,0,size,size),Vector2i(i,j)*size)
        if args[0]!="draft":
            for i in 4:
                var pose: Dictionary = [{"Angry":.8},{"Happy":.78,"BlinkLeft":1.},{"JoyfulEyes":1.,"Smile":1.},{"Surprised":.75}][i]
                var img:=await capture([-.2,.32,.04,.47][i],0,"",pose,Vector2(.58,.15),.71)
                img.resize(size,size,Image.INTERPOLATE_LANCZOS)
                poses.blit_rect(img,Rect2i(0,0,size,size),Vector2i(i,j)*size)
        if j==1 and args[0]=="after":
            await light_sweep()
        if j==0:
            await capture(.12,0,"eye",{},Vector2.ZERO,.49)
            await capture(-.48,1,"wink",{"BlinkRight":1.,"Smile":.5},Vector2(-.32,.13),.58)
            actor.set_dyes({"hair":"94badd","iris":"7164e8","skin":"ffdfda"})
            await capture(-.09,0,"cool")
    if args[0]=="after":
        await variations()
    if sheet.save_png(out.path_join("views.png"))!=OK:
        failures+=1
    if args[0]!="draft" and poses.save_png(out.path_join("poses.png"))!=OK:
        failures+=1
    var file:=FileAccess.open(out.path_join("report.json"),FileAccess.WRITE)
    if not file:
        push_error("Could not save capture log")
        quit(1)
        return
    for key in ["views","poses","sweep","variants"]:
        var path := out.path_join(key+".png")
        if FileAccess.file_exists(path):
            images[key]=str(Image.load_from_file(path).get_size())
    file.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"gpu":RenderingServer.get_video_adapter_name(),"images":images,"failures":failures}, "  "))
    file.close()
    actor.free()
    stage.free()
    print("STUDIO_CAPTURE images=",images.size()," failures=",failures)
    quit(1 if failures else 0)

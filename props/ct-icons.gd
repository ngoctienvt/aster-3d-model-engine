extends SceneTree

const BASE = "res://assets/cultivation-together/"
var camera = Camera3D.new()
var view = SubViewport.new()
var failed = false

func _initialize():
    render_all.call_deferred()

func block(parent, center, dimensions, color, tilt=0.0):
    var part = MeshInstance3D.new()
    part.mesh = BoxMesh.new()
    part.mesh.size = dimensions
    part.material_override = StandardMaterial3D.new()
    part.material_override.albedo_color = Color(color)
    parent.add_child(part)
    part.position = center
    part.rotation.z = tilt

func extra(key):
    var model = Node3D.new()
    if key == "secret_book":
        block(model,Vector3.ZERO,Vector3(1,.22,1.4),"ead9ad")
        for height in [-.13,.13]: block(model,Vector3(0,height,0),Vector3(1.06,.05,1.46),"285679")
        block(model,Vector3(-.47,0,0),Vector3(.14,.32,1.46),"263334")
        for depth in [-.54,-.21,.21,.54]: block(model,Vector3(-.46,0,depth),Vector3(.22,.35,.045),"ead9ad")
        block(model,Vector3(.25,.16,-.24),Vector3(.24,.02,.66),"ead9ad")
        for depth in [-.42,-.24,-.06]: block(model,Vector3(.25,.18,depth),Vector3(.105,.02,.095),"b64532")
    elif key == "silver":
        for offset in [-.25,.25]:
            var base = Vector3(offset,0,offset*1.65)
            block(model,base,Vector3(.84,.27,.55),"93acb8")
            for side in [-1,1]: block(model,base+Vector3(side*.43,.12,0),Vector3(.23,.48,.55),"c6dbe2",-side*.43)
            var nugget = MeshInstance3D.new()
            nugget.mesh = SphereMesh.new()
            nugget.scale = Vector3(.58,.52,.46)
            nugget.material_override = StandardMaterial3D.new()
            nugget.material_override.albedo_color = Color("e6f4ff")
            model.add_child(nugget)
            nugget.position = base+Vector3.UP*.12
    else:
        var index = ["seal_north","seal_west","seal_east"].find(key)
        var hue = ["288477","285679","b54c37"][index]
        block(model,Vector3.ZERO,Vector3(1,.38,1),hue)
        block(model,Vector3(0,-.1,0),Vector3(1.04,.05,1.04),"dcb568")
        block(model,Vector3(0,.22,0),Vector3(.84,.095,.84),"263334")
        for side in [-1,1]:
            if index == 0:
                block(model,Vector3(side*.19,.54,0),Vector3(.13,.68,.18),hue,-side*.46)
                block(model,Vector3(side*.36,.69,0),Vector3(.32,.115,.16),"dcb568",side*.35)
            elif index == 1:
                for tier in range(3): block(model,Vector3(side*(.18+tier*.1),.42+tier*.15,0),Vector3(.46-.09*tier,.14,.19),hue,side*.42)
            else: block(model,Vector3(side*.24,.52,0),Vector3(.23,.53,.31),hue,-side*.32)
        if index == 2: block(model,Vector3(0,.56,0),Vector3(.19,.78,.26),"db823e",.11)
    return model

func render_all():
    var args = OS.get_cmdline_user_args()
    view.size = Vector2i.ONE * int(args[1])
    view.transparent_bg = true
    view.msaa_3d = Viewport.MSAA_4X
    view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
    root.add_child(view)
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.environment = Environment.new()
    camera.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    camera.environment.ambient_light_color = Color(.86,.91,.96)
    camera.environment.ambient_light_energy = .65
    view.add_child(camera)
    camera.current = true
    var sun = DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-55,-35,0)
    view.add_child(sun)
    for job in JSON.parse_string(FileAccess.get_file_as_string(args[0]+"/jobs.json")):
        var path = BASE + job[1]
        var model
        if job[1] == "": model = extra(job[0])
        elif path.ends_with(".scn"):
            var packed = load(path)
            if packed: model = packed.instantiate()
        else:
            var document = GLTFDocument.new()
            var state = GLTFState.new()
            if document.append_from_file(path,state) == OK: model = document.generate_scene(state)
        if not model:
            failed = true
            continue
        view.add_child(model)
        for child in model.get_children():
            if job[2] and child.name != job[2]: child.visible = false
        var person = path.ends_with("/near.scn") and job[1].begins_with("characters/")
        var animal = job[1].begins_with("creatures/")
        if person: model.rotation.y = .39
        if animal: model.rotation.y = PI+.38
        if job[0].begins_with("seal_"): model.rotation.y = .49
        if job[0] in ["coat","armor"]: model.rotation.y = .41
        if job[0].ends_with("sword"): model.rotation.z = -.74
        for angle in [45,135,225,315]:
            if int(args[1]) < 256 and angle != 45: continue
            camera.rotation_degrees = Vector3(-12 if person or animal or job[0] in ["coat","armor"] else -30 if job[0].begins_with("seal_") else -45,angle,0)
            if job[0] in ["npc_archer","npc_guard"]: camera.rotation_degrees.x = 2
            camera.position = camera.basis.z*20
            camera.size = 8
            for frame in range(3): await RenderingServer.frame_post_draw
            var image = view.get_texture().get_image()
            var rect = image.get_used_rect()
            if not rect.has_area():
                print("EMPTY ",job[0])
                failed = true
                break
            var unit = 8.0/view.size.x
            var delta = rect.get_center()-view.size/2
            camera.position += (camera.basis.x*delta.x-camera.basis.y*delta.y)*unit
            camera.size = max(rect.size.x,rect.size.y)*unit*1.32
            if person:
                camera.position += camera.basis.y*rect.size.y*unit*.29
                camera.size = rect.size.y*unit*.53
            for frame in range(2): await RenderingServer.frame_post_draw
            view.get_texture().get_image().save_png(args[0]+"/%s-%d.png" % [job[0],angle])
        model.free()
    quit(int(failed))

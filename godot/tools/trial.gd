extends SceneTree
# A new outfit beside the delivered one, same body, light, pose and camera, without touching the wardrobe:
#   godot --path godot --script res://tools/trial.gd -- knight warden
# Reads props/out/<name>/<name>-<piece>.glb; add an animation name to see that clip only. The steel paint is a patched shader copy that lives only in this run.
const Slots = preload("res://character/slots.gd")
const Paint = preload("res://character/paint.gd")
const Stage = preload("res://studio/stage.gd")
const PIECES := {"top":"chest","arms":"arms","shoulders":"shoulders",
    "hair":"helm","skirt":"legs","boots":"boots","weapon":"sword","offhand":"shield"}
const PATCH := ["    if(layer==8) {
        float glint", "    if(layer==14) {
        // Bright sky, hard dark horizon, warm ground: reads as metal from afar and stays neutral beside dyed cloth.
        vec3 mirror = reflect(-v,n);
        float h = mirror.y+.34*mirror.x;
        vec3 room = mix(vec3(.62,.52,.47),vec3(.27,.28,.37),smoothstep(-.8,-.2,h));
        room = mix(room,vec3(.86,.89,.97),smoothstep(-.06,.05,h));
        room = mix(room,vec3(.60,.64,.75),smoothstep(.12,.42,h));
        room = mix(room,vec3(1.62,1.60,1.55),smoothstep(.52,.72,h));
        paint = color*room*mix(.62,1.1,shade);
        float hot = pow(max(0.,dot(normalize(l+v),n)),60.);
        // Enamel keeps its colour: only bare steel takes the white shine.
        float bare = 1.-.9*smoothstep(.4,.7,1.-min(color.r,min(color.g,color.b))/max(.001,max(color.r,max(color.g,color.b))));
        paint += bare*vec3(1.,.97,.9)*(.85*smoothstep(.35,.6,hot))*dot(color,vec3(.33));
        paint += bare*vec3(.20,.26,.34)*pow(1.-f,3.)*smoothstep(-.2,.5,n.y);
    }
    if(layer==8) {
        float glint"]
const LIGHT := ["if(layer==9) {
        float gleam", "if(layer==14) {
        float bare = 1.-.9*smoothstep(.4,.7,1.-min(pigment.r,min(pigment.g,pigment.b))/max(.001,max(pigment.r,max(pigment.g,pigment.b))));
        light_color = base_light+bare*vec3(.83,.91,1.)*pow(max(dot(n,normalize(LIGHT+VIEW)),0.),38.);
        amount = .175;
    }
    if(layer==9) {
        float gleam"]
const WEAVE := ["if(layer>=11) {", "if(layer>=11 && layer!=14) {"]       # No cloth threads on steel.
const DYE := ["    if(layer==7) color = mix(color,dye_gold", "    if(layer==14 && color.g<.3*color.r) color = mix(color,dye_fabric.rgb*(color.r*2.28),dye_fabric.a);
    if(layer==7) color = mix(color,dye_gold"]
const VIEWS := {
    "game": [22.,"Idle",.17,Vector3(0,1.0,7.6),24.], "full": [0.,"Idle",.17,Vector3(0,.98,5.4),23.6],
    "chest": [18.,"Idle",.17,Vector3(0,1.27,3.),19.], "side": [80.,"Idle",.17,Vector3(0,1.27,3.),19.],
    "back": [180.,"Idle",.17,Vector3(0,1.27,3.),19.], "walk": [35.,"Walk",.3,Vector3(0,1.2,3.6),21.],
    "salute": [20.,"Salute",.42,Vector3(0,1.3,3.6),21.],
    "head": [28.,"Idle",.17,Vector3(0,1.62,1.9),17.], "legs": [25.,"Idle",.17,Vector3(0,.42,3.2),18.],
    "stride": [70.,"Walk",.3,Vector3(0,.95,4.4),25.], "rear": [205.,"Idle",.17,Vector3(0,.98,5.4),23.6],
    "right": [25.,"Idle",.17,Vector3(-.42,.82,1.9),17.], "left": [-20.,"Idle",.17,Vector3(.42,.78,2.4),20.],
    "nape": [215.,"Idle",.17,Vector3(0,1.6,2.1),18.], "brow": [90.,"Idle",.17,Vector3(0,1.62,1.9),18.], "guard": [15.,"Guard",.5,Vector3(0,.95,5.4),24.],
    "charge": [30.,"Charge",.5,Vector3(0,.95,5.8),26.], "pickup": [50.,"PickUp",.5,Vector3(0,.95,5.8),26.],
    "draw": [20.,"Draw",.5,Vector3(0,.95,5.8),26.], "hit": [30.,"Hit",.5,Vector3(0,.95,5.8),26.],
    "thrust": [40.,"Thrust",.45,Vector3(0,.95,5.8),26.],
}

func _initialize() -> void:
    run.call_deferred()

func mesh_of(path: String) -> ArrayMesh:
    var doc := GLTFDocument.new()
    var state := GLTFState.new()
    if doc.append_from_file(path,state)!=OK:
        return null
    var scene := doc.generate_scene(state)
    var mesh: ArrayMesh = scene.find_children("*","MeshInstance3D",true,false)[0].mesh
    for i in mesh.get_surface_count():
        mesh.surface_set_name(i,mesh.surface_get_material(i).resource_name)
        mesh.surface_set_material(i,null)
    scene.free()
    return mesh

func paint(label: String, shader: Shader, hero: Node3D) -> ShaderMaterial:
    if label!="plate":
        return hero.material_for(label)
    var mat: ShaderMaterial = Paint.make("gold")       # Same ink outline; bare steel never had one.
    mat.shader = shader
    mat.set_shader_parameter("layer",14)
    Paint.apply(mat,hero.dyes)
    return mat

func run() -> void:
    var args := OS.get_cmdline_user_args()
    var outfit := args[0]
    var preset := args[1]
    var body := args[2] if args.size()>2 else preset     # The same outfit on the build of another character.
    var shots := "shots/" if body==preset else "shots/"+body+"-"
    var folder := ProjectSettings.globalize_path("res://../props/out/"+outfit+"/")
    var code: String = load("res://character/toon.gdshader").code
    if code.count(PATCH[0])!=1 or code.count(LIGHT[0])!=1 or code.count(WEAVE[0])!=1 or code.count(DYE[0])!=1:
        push_error("The shader changed; cannot place the plate paint")
        quit(1)
        return
    var shader := Shader.new()
    shader.code = code.replace(PATCH[0],PATCH[1]).replace(LIGHT[0],LIGHT[1]).replace(WEAVE[0],WEAVE[1]).replace(DYE[0],DYE[1])
    root.size = Vector2i(900,1100)
    var hero = load("res://character/lyra.tscn").instantiate()
    root.add_child(hero)
    var stage = Stage.new()
    root.add_child(stage)
    stage.setup(hero)
    stage.set_process(false)
    hero.set_process(false)
    hero.fit(Slots.profile(body))
    hero.set_dyes(Slots.palette(body))
    DirAccess.make_dir_recursive_absolute(folder+"shots/")
    for state: String in ["before","after"]:
        var worn := Slots.outfit(preset)
        worn.head = Slots.outfit(body).head
        if state=="after":
            worn.belt = ""
        hero.dress(worn)
        if state=="after":
            for slot: String in PIECES:
                var item: MeshInstance3D = hero.worn[slot]
                item.mesh = mesh_of(folder+outfit+"-"+PIECES[slot]+".glb")
                for i in item.mesh.get_surface_count():
                    item.set_surface_override_material(i,paint(item.mesh.surface_get_name(i),shader,hero))
                hero.fit_piece(item)
        var tall: float = (hero.rig.global_transform*hero.rig.get_bone_global_pose(hero.rig.find_bone("Head"))).origin.y/1.51
        for view: String in VIEWS:
            var v: Array = VIEWS[view]
            if not hero.player.has_animation(v[1]):
                continue
            hero.rotation.y = deg_to_rad(v[0])
            stage.camera.position = v[3]*Vector3(1,tall,1)
            stage.camera.rotation = Vector3.ZERO
            stage.camera.fov = v[4]
            hero.player.play(v[1])
            hero.player.pause()
            hero.player.seek(hero.player.current_animation_length*v[2],true)
            for frame in 4:
                await RenderingServer.frame_post_draw
            root.get_texture().get_image().save_png(folder+shots+view+"-"+state+".png")
    print("TRIAL_SHOTS ",outfit," on ",preset)
    quit()

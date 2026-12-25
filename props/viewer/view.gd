extends SceneTree
# Imports nothing itself: run --import first. Usage: --script res://view.gd -- chest C:/abs/output
# Direction, distance in prop sizes, height aimed at (0 floor, 1 top), clip position.
const SHOTS := {
    "front": [Vector3(0,.05,1),2.35,.5,0.], "hero": [Vector3(.6,.34,.8),2.35,.5,0.],
    "open": [Vector3(-.56,.42,.84),2.6,.62,1.], "back": [Vector3(-.6,.28,-.85),2.35,.5,0.],
    "close": [Vector3(.28,.2,1),.95,.78,0.], "game": [Vector3(.45,.42,.8),6.,.5,0.]}

func _initialize() -> void:
    run.call_deferred()

func run() -> void:
    var args := OS.get_cmdline_user_args()
    var scene := load("res://%s.glb" % args[0]) as PackedScene
    if scene==null:
        push_error("Missing imported model")
        quit(1)
        return
    var world := Node3D.new()
    root.add_child(world)
    var prop := scene.instantiate()
    world.add_child(prop)
    var env := WorldEnvironment.new()
    env.environment = Environment.new()
    env.environment.background_mode = Environment.BG_SKY
    env.environment.sky = Sky.new()
    var sky := ProceduralSkyMaterial.new()
    sky.sky_top_color = Color("3b4d66")
    sky.sky_horizon_color = Color("b6a894")
    sky.ground_horizon_color = Color("85796b")
    sky.ground_bottom_color = Color("2b2622")
    env.environment.sky.sky_material = sky
    env.environment.tonemap_mode = Environment.TONE_MAPPER_AGX
    env.environment.ssao_enabled = true
    world.add_child(env)
    var sun := DirectionalLight3D.new()
    sun.light_color = Color("ffe2bd")
    sun.light_energy = 2.1
    sun.shadow_enabled = true
    world.add_child(sun)
    sun.look_at(Vector3(-.55,-.8,-.62))
    var rim := DirectionalLight3D.new()
    rim.light_color = Color("8fb4ff")
    rim.light_energy = .6
    world.add_child(rim)
    rim.look_at(Vector3(.8,-.35,.7))
    var floor_mesh := MeshInstance3D.new()
    floor_mesh.mesh = PlaneMesh.new()
    floor_mesh.mesh.size = Vector2(12,12)
    var stone := StandardMaterial3D.new()
    stone.albedo_color = Color("4d4944")
    stone.roughness = .9
    floor_mesh.material_override = stone
    world.add_child(floor_mesh)
    var cam := Camera3D.new()
    cam.fov = 28.
    world.add_child(cam)
    cam.current = true
    var found := prop.find_children("*","AnimationPlayer")
    var player: AnimationPlayer = found[0] if found.size()>0 else null
    var stats := {"clips":Array(player.get_animation_list()) if player else [],"triangles":0,"surfaces":0,"lods":[]}
    for item: MeshInstance3D in prop.find_children("*","MeshInstance3D"):
        for i in item.mesh.get_surface_count():
            stats.surfaces+=1
            stats.triangles+=item.mesh.surface_get_array_index_len(i)/3
            var data := RenderingServer.mesh_get_surface(item.mesh.get_rid(),i)
            stats.lods.append(data.get("lods",[]).size())
            var mat := item.mesh.surface_get_material(i) as StandardMaterial3D
            stats.maps = {"albedo":mat.albedo_texture!=null,"normal":mat.normal_enabled and mat.normal_texture!=null,
                "roughness":mat.roughness_texture!=null,"metallic":mat.metallic_texture!=null,"ao":mat.ao_enabled and mat.ao_texture!=null}
    var box := AABB()
    for item: MeshInstance3D in prop.find_children("*","MeshInstance3D"):
        var bounds := item.global_transform*item.get_aabb()
        box = bounds if box.size==Vector3.ZERO else box.merge(bounds)
    prop.position.y -= box.position.y
    for shot: String in SHOTS:
        var setup: Array = SHOTS[shot]
        if player:
            player.play(stats.clips[0])
            player.pause()
            player.seek(player.current_animation_length*setup[3],true)
        var aim := Vector3(0,box.size.y*setup[2],0)
        cam.position = aim+setup[0].normalized()*box.size[box.get_longest_axis_index()]*setup[1]
        cam.look_at(aim)
        for i in 12:
            await RenderingServer.frame_post_draw
        root.get_texture().get_image().save_png(args[1].path_join(shot+".png"))
    print("VIEW ",JSON.stringify(stats))
    quit(0)

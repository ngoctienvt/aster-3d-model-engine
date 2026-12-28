extends SceneTree
# Usage after --import: --script res://creature.gd -- model C:/abs/output [film]
const STILLS := [["hero","Idle",0.,-32.,8.,3.0,.62],["front","Idle",0.,0.,3.,3.0,.62],["side","Idle",0.,-90.,3.,3.1,.62],["back","Idle",0.,-145.,12.,3.1,.62],
	["face","Idle",.2,-25.,2.,1.5,.86],["blink","Idle",.73,-25.,2.,1.5,.86],["walk","Walk",.15,-75.,5.,3.2,.60],["run","Run",.10,-75.,5.,3.2,.60],
	["run2","Run",.55,-75.,5.,3.2,.60],["bite","Bite",.36,-55.,5.,3.2,.60],["howl","Howl",.55,-60.,2.,3.3,.66],["hurt","Hurt",.25,-40.,6.,3.1,.58],
	["swipe","Swipe",.32,-28.,5.,3.2,.60],["strike","Swipe",.50,-28.,5.,3.2,.60],["roar","Roar",.50,-35.,3.,3.2,.62],
	["attack","Attack",.48,-40.,6.,3.2,.60],["spell","Spell",.52,-32.,6.,3.3,.62],["death","Death",.92,-45.,14.,3.4,.52],
	["game","Walk",.4,-40.,28.,6.5,.5]]
const FILM := [["Idle",-32.,72],["Walk",-60.,60],["Run",-60.,45],["Bite",-60.,34],["Swipe",-28.,34],["Howl",-55.,84],["Roar",-35.,66],["Hurt",-40.,24]]
var cam := Camera3D.new()
var player: AnimationPlayer
var clips := {}

func _initialize() -> void:
	run.call_deferred()

func pose(clip: String, share: float) -> void:
	player.play(clips[clip])
	player.pause()
	player.seek(player.current_animation_length*share,true)

func look(yaw: float, pitch: float, far: float, height: float) -> void:
	var aim := Vector3(0,height,-.02)
	cam.position = aim+Vector3(0,0,far).rotated(Vector3.RIGHT,-deg_to_rad(pitch)).rotated(Vector3.UP,deg_to_rad(yaw))
	cam.look_at(aim)

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var model := (load("res://%s.glb" % args[0]) as PackedScene).instantiate()
	root.size = Vector2i(720,720)
	root.msaa_3d = Viewport.MSAA_4X
	root.add_child(model)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color("bfe0ea")
	root.add_child(env)
	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.
	sun.shadow_opacity = .8
	sun.shadow_enabled = true
	sun.shadow_normal_bias = 1.2
	sun.directional_shadow_max_distance = 7.
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	RenderingServer.directional_shadow_atlas_set_size(8192,true)
	root.add_child(sun)
	sun.look_at(Vector3(.42,-.72,-.66))
	var ground := MeshInstance3D.new()
	ground.mesh = PlaneMesh.new()
	ground.mesh.size = Vector2(60,60)
	var grass := StandardMaterial3D.new()
	grass.albedo_color = Color("9fce8a")
	grass.roughness = 1.
	grass.metallic_specular = 0.
	ground.material_override = grass
	root.add_child(ground)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color.WHITE
	env.environment.ambient_light_energy = .45
	var stats := {"triangles":0,"surfaces":0,"bones":0,"lods":[]}
	var ink := ShaderMaterial.new()
	ink.shader = load("res://outline.gdshader")
	var box := AABB()
	var first_box := true
	for item: MeshInstance3D in model.find_children("*","MeshInstance3D",true,false):
		var b := item.get_aabb()
		box = b if first_box else box.merge(b)
		first_box = false
		for i in item.mesh.get_surface_count():
			var old := item.mesh.surface_get_material(i) as StandardMaterial3D
			var mat := ShaderMaterial.new()
			mat.shader = load("res://creature.gdshader")
			mat.set_shader_parameter("albedo",old.albedo_texture)
			for map: Array in [["normal_map",old.normal_texture],["orm",old.roughness_texture]]:
				if map[1]:
					mat.set_shader_parameter(map[0],map[1])
					stats.maps = stats.get("maps",0)+1
			if i==0:
				mat.next_pass = ink
			else:
				mat.set_shader_parameter("rim_strength",0.)
			item.set_surface_override_material(i,mat)
			stats.triangles += item.mesh.surface_get_array_index_len(i)/3
			stats.surfaces += 1
			stats.lods.append(RenderingServer.mesh_get_surface(item.mesh.get_rid(),i).get("lods",[]).size())
	for bones: Skeleton3D in model.find_children("*","Skeleton3D",true,false):
		stats.bones += bones.get_bone_count()
	player = model.find_children("*","AnimationPlayer",true,false)[0]
	stats.clips = {}
	for clip in player.get_animation_list():
		clips[clip.trim_suffix("-loop")] = clip
		stats.clips[clip] = [snappedf(player.get_animation(clip).length,.01),player.get_animation(clip).loop_mode]
	cam.fov = 28.
	root.add_child(cam)
	cam.current = true
	if args.size()>2:
		var n := 0
		for part: Array in FILM:
			if not clips.has(part[0]):
				continue
			var count: int = part[2]
			var length := player.get_animation(clips[part[0]]).length
			for f in count:
				pose(part[0],fposmod(f/30./length,1.) if part[0] in ["Idle","Walk","Run"] else minf(f/30./length,1.))
				look(part[1]+(f*.25 if part[0]=="Idle" else 0.),6.,3.7,.60)
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_jpg(args[1].path_join("f%04d.jpg" % n),.92)
				n += 1
	else:
		var h_scale := 1.0 if box.size.y <= 1.4 else (box.size.y / 1.18)
		for s: Array in STILLS:
			if not clips.has(s[1]):
				continue
			pose(s[1],s[2])
			look(s[3],s[4],s[5]*h_scale,s[6]*h_scale)
			for i in 3:
				await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(args[1].path_join(s[0]+".png"))
	print("VIEW ",JSON.stringify(stats))
	quit(0)

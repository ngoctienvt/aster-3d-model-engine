extends SceneTree

const BASE := "res://assets/cultivation-together/"
var stage := Node3D.new()
var pivot := Node3D.new()
var camera := Camera3D.new()
var roofs: Array[Node3D] = []
var report := {"assets": {}, "issues": [], "frames": {}}


func _initialize() -> void:
	_run.call_deferred()


func _setup() -> void:
	root.add_child(stage)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.88, 0.89, 0.79)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.86, 0.91, 0.96)
	env.ambient_light_energy = 0.55
	camera.environment = env
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-55, -35, 0)
	sun.shadow_enabled = true
	stage.add_child(sun)
	stage.add_child(pivot)
	pivot.position.y = 1.5
	pivot.add_child(camera)
	camera.position.z = 128
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.keep_aspect = Camera3D.KEEP_WIDTH
	camera.current = true
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(180, 180)
	ground.mesh = plane
	ground.position.y = -0.003
	var material := StandardMaterial3D.new()
	material.albedo_color = Color("d4bd8b")
	ground.material_override = material
	stage.add_child(ground)


func _load_model(path: String) -> Node3D:
	if not FileAccess.file_exists(path):
		return null
	if path.get_extension() == "glb":
		var document := GLTFDocument.new()
		var state := GLTFState.new()
		if document.append_from_file(path, state) == OK:
			return document.generate_scene(state) as Node3D
	elif path.get_extension() in ["scn", "tscn"]:
		var scene := load(path) as PackedScene
		if scene:
			return scene.instantiate() as Node3D
	return null


func _run():
	_setup()
	for id in OS.get_cmdline_user_args()+PackedStringArray(['ct_well','ct_stove','ct_store']):
		var house=id.begins_with('ct_')
		var model=_load_model(BASE+(id+'.glb' if house else 'creatures/'+id+'/near.scn'))
		stage.add_child(model)
		var box=AABB()
		for piece in model.find_children('*','MeshInstance3D',true,false):
			var rect=piece.global_transform*piece.mesh.get_aabb()
			box=box.merge(rect) if box.has_surface() else rect
		pivot.position=box.get_center()
		if not house:pivot.position.z=-pivot.position.z
		camera.size=box.size.length()*.96
		if not house:
			var idle = model.get_node('AnimationPlayer')
			idle.play('idle')
			idle.seek(0,true)
			idle.pause()
		for angle in [45,135,225,315]:
			pivot.rotation_degrees=Vector3(-26 if angle == 225 and not house else -45,angle,0)
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png('res://'+id+str(angle)+'.png')
		if not house:
			var player=model.get_node('AnimationPlayer')
			pivot.rotation_degrees=Vector3(-45,45,0)
			if id=='beast_wolf':
				var collar=model.find_child('PhongMask')
				collar.material_override.albedo_color=Color('277568')
				collar.visible=true
			var clip={'beast_wolf': 'bite', 'boss_stone_deer': 'sweep', 'boss_rain_crane': 'rain_mark', 'boss_ember_tiger': 'pounce','acs_boss_long':'sweep','MiniLong':'sweep','MiniFeng':'fly','acs_boss_feng':'wing_storm','acs_boss_zhulong':'breath','Panda':'attack','Tiger':'attack','Cat':'attack','Bear':'attack','Boar':'attack'}.get(id,'skill')
			if not player.has_animation(clip) and player.has_animation('attack'):
				clip='attack'
			pivot.rotation_degrees=Vector3(-32,225,0)
			if id=='boss_stone_deer':
				for frame in [1.0,1.4,1.65]:
					player.play('stomp')
					player.seek(frame,true)
					player.pause()
					await RenderingServer.frame_post_draw
					await RenderingServer.frame_post_draw
					root.get_texture().get_image().save_png('res://stomp'+str(roundi(frame*100))+'.png')
			for index in 7:
				player.play(clip)
				var attack=player.get_animation(clip)
				var moment=attack.get_marker_time('impact') if attack.has_marker('impact') else attack.length*.5
				player.seek([0,moment*.4,moment*.8,moment,lerp(moment,attack.length,.25),lerp(moment,attack.length,.65),attack.length][index],true)
				player.pause()
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_png('res://'+id+'act'+str(index)+'.png')
			player.stop()
			player.play('idle')
			player.seek(0,true)
			player.pause()
			pivot.rotation_degrees=Vector3(-45,45,0)
			model.rotation.y=0.0
			camera.size=48
			var samples=[]
			for house_id in ['ct_well','ct_stove','ct_store']:
				var sample=_load_model(BASE+house_id+'.glb')
				stage.add_child(sample)
				sample.position=Vector3((samples.size()-1)*6-7,0,(samples.size()-1)*-6-7)
				samples.append(sample)
			for zoom in [12,32,64]:
				camera.size=zoom*1.5
				await RenderingServer.frame_post_draw
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_png('res://'+id+'zoom'+str(zoom)+'.png')
			for sample in samples:sample.free()
			if id.begins_with('acs'):
				camera.size=box.size.length()*1.15
				var black=StandardMaterial3D.new()
				black.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
				black.albedo_color=Color.BLACK
				for piece in model.find_children('*','MeshInstance3D',true,false):
					piece.material_override=black
					piece.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				for direction in 8:
					pivot.rotation_degrees=Vector3(-45,direction*45,0)
					await RenderingServer.frame_post_draw
					root.get_texture().get_image().save_png('res://'+id+'sil'+str(direction)+'.png')
		model.free()
	quit()

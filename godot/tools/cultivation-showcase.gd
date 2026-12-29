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
	material.albedo_color = Color("a3b583")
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


func _add(entry: Dictionary) -> void:
	var model := _load_model(BASE + entry.file)
	if not model:
		report.issues.append("Cannot load " + entry.file)
		return
	stage.add_child(model)
	var bounds := AABB()
	var materials := {}
	var triangles := 0
	var nodes := model.find_children("*", "Node3D", true, false)
	nodes.append(model)
	for node in nodes:
		if node.name.to_lower() == "roof":
			roofs.append(node)
		if not node is MeshInstance3D or not node.mesh or not node.is_visible_in_tree():
			continue
		var mesh: Mesh = node.mesh
		var box: AABB = node.global_transform * mesh.get_aabb()
		bounds = bounds.merge(box) if bounds.has_surface() else box
		for surface in mesh.get_surface_count():
			var active: Material = node.get_active_material(surface)
			if active:
				materials[active] = true
			var arrays := mesh.surface_get_arrays(surface)
			var indices = arrays[Mesh.ARRAY_INDEX]
			triangles += int((indices.size() if indices != null else arrays[Mesh.ARRAY_VERTEX].size()) / 3.0)
	if not triangles:
		report.issues.append("No visible triangles: " + entry.file)
	model.position += Vector3(entry.x, 0, entry.z) * 1.5
	report.assets[entry.file] = {"triangles": triangles, "materials": materials.size(),
		"size_m": [bounds.size.x, bounds.size.y, bounds.size.z], "group": entry.group,
		"cell": [entry.x, entry.z]}


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 2:
		quit(2)
		return
	var entries = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	_setup()
	for entry in entries:
		_add(entry)
	for cut in [false, true]:
		for roof in roofs:
			roof.visible = not cut
		for zoom in [12, 32, 64]:
			camera.size = zoom * 1.5
			for direction in 8:
				var yaw := (45 + direction * 45) % 360
				pivot.rotation_degrees = Vector3(-45, yaw, 0)
				await RenderingServer.frame_post_draw
				await RenderingServer.frame_post_draw
				var key := "%02d-%03d%s" % [zoom, yaw, "-cut" if cut else ""]
				var image := root.get_texture().get_image()
				if image.save_png(args[1].path_join(key + ".png")) != OK:
					report.issues.append("Cannot save " + key)
				report.frames[key] = root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
	report["roofs"] = roofs.size()
	var output := FileAccess.open(args[1].path_join("report.json"), FileAccess.WRITE)
	if not output:
		quit(2)
		return
	output.store_string(JSON.stringify(report, "\t"))
	output.close()
	quit(0 if report.issues.is_empty() else 1)

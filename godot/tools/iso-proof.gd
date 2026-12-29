extends SceneTree
## Reusable Godot 4.8 Isometric Asset Proof & Roof-Cutaway Contact Sheet Renderer.
##
## Usage:
##   & $GODOT --path godot --resolution 1280x960 --audio-driver Dummy --script res://tools/iso-proof.gd -- <out_png> <glb1> [glb2 ...]
##
## Loads each GLB directly via GLTFDocument (verifying Godot 4.8 runtime import), renders a
## 45-deg orthographic isometric contact sheet (plus roof-cutaway tile for buildings with a `roof`
## child node), and writes `<out_png>` plus `<out_png>.json`.

const TILE_W := 320
const TILE_H := 320


func _init() -> void:
	call_deferred("_run")


func _find_node_ci(root: Node, target: String) -> Node:
	if root.name.to_lower() == target:
		return root
	for child in root.get_children():
		var found := _find_node_ci(child, target)
		if found != null:
			return found
	return null


func _compute_aabb(node: Node, parent_xform: Transform3D = Transform3D.IDENTITY) -> AABB:
	var local_xform := parent_xform
	if node is Node3D:
		local_xform = parent_xform * (node as Node3D).transform
	var box := AABB()
	var has_box := false
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null and mi.visible:
			var mb := local_xform * mi.mesh.get_aabb()
			box = mb
			has_box = true
	for child in node.get_children():
		if child is Node3D and not (child as Node3D).visible:
			continue
		var cb := _compute_aabb(child, local_xform)
		if cb.size != Vector3.ZERO:
			if has_box:
				box = box.merge(cb)
			else:
				box = cb
				has_box = true
	return box


func _collect_parts(node: Node, out: Array) -> void:
	if node is MeshInstance3D:
		out.append(node.name)
	for child in node.get_children():
		_collect_parts(child, out)


func _lighting_stats(tile: Image) -> Dictionary:
	if tile.get_format() != Image.FORMAT_RGBA8:
		tile.convert(Image.FORMAT_RGBA8)
	var pixels := tile.get_data()
	var peak := [0, 0, 0]
	var median := []
	for channel in range(3):
		var maximum := 0
		for offset in range(channel, pixels.size(), 4):
			maximum = maxi(maximum, pixels[offset])
		peak[channel] = maximum
		var sample := PackedByteArray()
		for row in range(8, 40):
			for column in range(8, 40):
				sample.append(pixels[(row * TILE_W + column) * 4 + channel])
		sample.sort()
		median.append(sample[sample.size() >> 1])
	var clipped: bool = peak.max() == 255
	if clipped:
		push_warning("ISO_PROOF_CLIPPED max_rgb=%s" % [peak])
	return {"ground_median_rgb": median, "max_rgb": peak, "clipped": clipped}


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2:
		push_error("Usage: --script res://tools/iso-proof.gd -- <out_png> <glb1> [glb2 ...]")
		quit(2)
		return

	var out_png := args[0]
	var glb_paths := args.slice(1)

	var vp := SubViewport.new()
	vp.size = Vector2i(TILE_W, TILE_H)
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.transparent_bg = false
	vp.msaa_3d = Viewport.MSAA_4X
	vp.own_world_3d = true
	get_root().add_child(vp)

	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.88, 0.89, 0.79, 1.0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.86, 0.91, 0.96, 1.0)
	env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_REINHARDT
	env.tonemap_white = 1.5
	env.tonemap_exposure = 1.136

	var we := WorldEnvironment.new()
	we.environment = env
	vp.add_child(we)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-55.0, -35.0, 0.0)
	sun.light_energy = 1.0
	sun.light_color = Color("#FFEFD2")
	sun.shadow_enabled = true
	vp.add_child(sun)

	# Warm paper-sand ground disc for contact shadow readability.
	var ground := MeshInstance3D.new()
	var gmesh := PlaneMesh.new()
	var gmat := StandardMaterial3D.new()
	gmat.albedo_color = Color("#E7D5AD")
	gmat.roughness = 0.96
	gmesh.material = gmat
	ground.mesh = gmesh
	vp.add_child(ground)

	var pivot := Node3D.new()
	pivot.rotation_degrees = Vector3(-45.0, 45.0, 0.0)
	vp.add_child(pivot)

	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.keep_aspect = Camera3D.KEEP_WIDTH
	cam.position = Vector3(0.0, 0.0, 24.0)
	cam.near = 0.1
	cam.far = 120.0
	pivot.add_child(cam)
	cam.current = true

	var stage := Node3D.new()
	vp.add_child(stage)

	var tiles: Array[Image] = []
	var report: Array = []
	var failed := false

	for path in glb_paths:
		var doc := GLTFDocument.new()
		var state := GLTFState.new()
		var err := doc.append_from_file(path, state)
		if err != OK:
			push_error("ISO_PROOF_LOAD_FAILED: %s (err=%d)" % [path, err])
			report.append({"file": path, "ok": false, "error": err})
			failed = true
			continue
		var inst := doc.generate_scene(state)
		if inst == null:
			push_error("ISO_PROOF_SCENE_NULL: %s" % path)
			report.append({"file": path, "ok": false, "error": "null_scene"})
			failed = true
			continue
		stage.add_child(inst)
		await process_frame

		var box := _compute_aabb(inst)
		var parts: Array = []
		_collect_parts(inst, parts)
		var center := box.position + box.size * 0.5
		var span := maxf(maxf(box.size.x, box.size.z) * 1.48, box.size.y * 1.55)
		pivot.position = Vector3(center.x, maxf(0.25, center.y * 0.85), center.z)
		cam.size = maxf(2.1, span)
		ground.position = Vector3(center.x, 0.0, center.z)
		gmesh.size = Vector2.ONE * (cam.size * 2.0 + pivot.position.y * 2.0)

		await process_frame
		await process_frame
		tiles.append(vp.get_texture().get_image())
		var lighting := [_lighting_stats(tiles.back())]

		var roof := _find_node_ci(inst, "roof")
		var has_roof := roof != null
		if has_roof and roof is Node3D:
			(roof as Node3D).visible = false
			await process_frame
			await process_frame
			tiles.append(vp.get_texture().get_image())
			lighting.append(_lighting_stats(tiles.back()))

		report.append({
			"file": path.get_file(),
			"ok": true,
			"parts": parts,
			"lighting": lighting,
			"has_roof_cutaway": has_roof,
			"aabb_size": [snapped(box.size.x, 0.001), snapped(box.size.y, 0.001), snapped(box.size.z, 0.001)],
			"min_y": snapped(box.position.y, 0.001),
		})
		inst.queue_free()
		await process_frame

	if tiles.size() > 0:
		var cols := mini(4, tiles.size())
		var rows := int(ceili(float(tiles.size()) / float(cols)))
		var sheet := Image.create(cols * TILE_W, rows * TILE_H, false, Image.FORMAT_RGBA8)
		sheet.fill(env.background_color)
		for i in range(tiles.size()):
			var tile := tiles[i]
			var cx := (i % cols) * TILE_W
			var cy := int(i / cols) * TILE_H
			sheet.blit_rect(tile, Rect2i(0, 0, TILE_W, TILE_H), Vector2i(cx, cy))
		sheet.save_png(out_png)

	var jf := FileAccess.open(out_png + ".json", FileAccess.WRITE)
	if jf != null:
		jf.store_string(JSON.stringify(report, "  "))
		jf.close()
	print("ISO_PROOF_DONE count=%d tiles=%d failed=%s out=%s" % [report.size(), tiles.size(), str(failed), out_png])
	quit(1 if failed else 0)

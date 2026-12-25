extends SceneTree
# GPU time of 40 copies of one piece: delivered mesh, light mesh with the same paint, light mesh with pictures.
const Tool = preload("res://tools/piece.gd")
const Detail = preload("res://tools/detail.gd")
func _initialize() -> void:
    run.call_deferred()
func run() -> void:
    root.size = Vector2i(1920,1080)
    DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
    var vp := root.get_viewport_rid()
    RenderingServer.viewport_set_measure_render_time(vp,true)
    var cam := Camera3D.new(); root.add_child(cam); cam.position = Vector3(0,1.2,7); cam.fov = 50.
    var sun := DirectionalLight3D.new(); sun.shadow_enabled = true; sun.rotation = Vector3(-.8,.5,0); root.add_child(sun)
    var code: String = load("res://character/toon.gdshader").code
    for patch: Array in Tool.PATCHES:
        code = code.replace(patch[0],patch[1])
    var shader := Shader.new(); shader.code = code
    for piece: String in ["tunic","lotus","cuirass"]:
        var folder := ProjectSettings.globalize_path("res://../props/out/pieces/"+piece+"/")
        var doc := GLTFDocument.new(); var state := GLTFState.new()
        doc.append_from_file(folder+piece+".glb",state)
        var scene := doc.generate_scene(state)
        var light: ArrayMesh = scene.find_children("*","MeshInstance3D",true,false)[0].mesh
        for i in light.get_surface_count():
            light.surface_set_name(i,light.surface_get_material(i).resource_name); light.surface_set_material(i,null)
        light = Detail.generate(light,piece)
        var maps := {}
        for key in ["color","normal","orm"]:
            var img := Image.load_from_file(folder+piece+"_"+key+".png"); img.generate_mipmaps(key=="normal")
            maps[key] = ImageTexture.create_from_image(img)
        var heroes := []
        for i in 40:
            var h = load("res://character/lyra.tscn").instantiate()
            root.add_child(h); h.position = Vector3((i%10-4.5)*.75,0,-float(i/10)*1.2)
            heroes.append(h)
        var Slots = preload("res://character/slots.gd")
        var slot := "top" if piece in Slots.OPTIONS.top else "skirt"
        for h in heroes:
            h.equip(slot,piece); h.set_process(false); h.player.play("Walk")
        var old: Mesh = heroes[0].worn[slot].mesh
        var line: String = piece
        for turn in 2:
            for mode in ["old","light","light+pictures"]:
                for h in heroes:
                    var item: MeshInstance3D = h.worn[slot]
                    item.mesh = old if mode=="old" else light
                    for i in item.mesh.get_surface_count():
                        var label: String = item.mesh.surface_get_name(i)
                        var mat: ShaderMaterial = h.material_for(label)
                        if mode=="light+pictures" and label in Tool.MAPPED:
                            mat = mat.duplicate(); mat.shader = shader
                            for key in maps: mat.set_shader_parameter("map_"+key,maps[key])
                        item.set_surface_override_material(i,mat)
                for f in 40: await process_frame
                var gpu := []
                for f in 200:
                    await process_frame
                    gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
                gpu.sort()
                line += " | %s %.2f ms %d tris" % [mode,gpu[100],RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)]
        print("SPEED ",line)
        for h in heroes: h.free()
    quit()

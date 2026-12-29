extends RefCounted

const Recipe = preload("res://agent/recipe.gd")
const Exporter = preload("res://agent/exporter.gd")
const LIMITS := {"near":[4000,8000], "far":[1000,2000]}
const NEAR := {"body":[540,780],"head":[1050,200],"hair":[560],"fringe":[340],"arms":[940],"top":[740],"belt":[190,95],"boots":[410],"skirt":[810],"back":[950,100],"jewels":[140]}
const FAR := {"body":[133,155],"head":[180,50],"hair":[135],"fringe":[85],"arms":[245],"top":[200],"belt":[55,30],"boots":[112],"skirt":[242],"back":[280,40],"jewels":[40]}

func collapse(points: PackedVector3Array, faces: PackedInt32Array, budget: int, weld_seams: bool) -> PackedInt32Array:
    var weld := {}
    for index in (faces.size() if weld_seams else 0):
        var key := points[faces[index]].snapped(Vector3.ONE*.00001)
        if key not in weld:
            weld[key] = faces[index]
        faces[index] = weld[key]
    while faces.size() > budget*3:
        var planes := {}
        var edges := {}
        for start in range(0,faces.size(),3):
            var plane := Plane(points[faces[start]],points[faces[start+1]],points[faces[start+2]])
            for side in 3:
                var first := faces[start+side]
                var second := faces[start+(side+1)%3]
                if first not in planes:
                    planes[first] = []
                planes[first].append(plane)
                var pair := Vector2i(mini(first,second),maxi(first,second))
                edges[pair] = edges.get(pair,0)+1
        var borders := {}
        for pair: Vector2i in edges:
            if edges[pair]==1:
                for vertex in [pair.x,pair.y]:
                    if vertex not in borders:
                        borders[vertex] = []
                    borders[vertex].append(points[pair.y if vertex==pair.x else pair.x])
        var candidates := []
        for pair: Vector2i in edges:
            var length := points[pair.x].distance_squared_to(points[pair.y])
            var cost := length*.015
            var forward := 0.
            var reverse := 0.
            for plane: Plane in planes[pair.x]:
                forward += plane.distance_to(points[pair.y])**2
            for plane: Plane in planes[pair.y]:
                reverse += plane.distance_to(points[pair.x])**2
            for point: Vector3 in borders.get(pair.x,[]):
                forward += 8.*(point-points[pair.x]).normalized().cross(points[pair.y]-points[pair.x]).length_squared()
            for point: Vector3 in borders.get(pair.y,[]):
                reverse += 8.*(point-points[pair.y]).normalized().cross(points[pair.x]-points[pair.y]).length_squared()
            candidates.append([cost+minf(forward,reverse),pair if forward<reverse else Vector2i(pair.y,pair.x)])
        candidates.sort_custom(func(left,right): return left[0]<right[0])
        var replace := {}
        var used := {}
        for edge in candidates:
            var pair: Vector2i = edge[1]
            if pair.x in used or pair.y in used:
                continue
            replace[pair.x] = pair.y
            used[pair.x] = true
            used[pair.y] = true
            if replace.size() >= maxi(1,(faces.size()/3-budget)/3):
                break
        var reduced := PackedInt32Array()
        for start in range(0,faces.size(),3):
            var first: int = replace.get(faces[start],faces[start])
            var second: int = replace.get(faces[start+1],faces[start+1])
            var third: int = replace.get(faces[start+2],faces[start+2])
            if first!=second and first!=third and second!=third:
                reduced.append(first)
                reduced.append(second)
                reduced.append(third)
        faces = reduced
    return faces

func style_surface(arrays: Array, piece: String, surface: int) -> void:
    var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
    if piece == "ink-field-basket" and surface == 0:
        for index in points.size():
            var point := points[index]
            var weight := smoothstep(1.34, 1.48, point.y)
            point.z *= 1.10
            point.x *= 1.0 + .62 * weight
            point.y -= .52 * maxf(0., point.y - 1.34)
            points[index] = point
    elif piece == "ink-scabbard" and surface == 0:
        for index in points.size():
            points[index].x *= 1.62
            points[index].z *= 1.12
    elif piece == "hammer":
        for index in points.size():
            points[index] *= .88
    elif piece == "ink-head" and surface == 0:
        var coords: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
        for index in coords.size():
            var delta := coords[index] - Vector2(.5, .455)
            var weight := 1. - smoothstep(.038, .093, absf(delta.y))
            coords[index].y += delta.y * .21 * weight
        arrays[Mesh.ARRAY_TEX_UV] = coords
    arrays[Mesh.ARRAY_VERTEX] = points

func reduce_surface(mesh: ArrayMesh, surface: int, budget: int, output: ArrayMesh, piece: String) -> int:
    var arrays := mesh.surface_get_arrays(surface)
    style_surface(arrays, piece, surface)
    var faces := collapse(arrays[Mesh.ARRAY_VERTEX],arrays[Mesh.ARRAY_INDEX],budget,mesh.surface_get_name(surface)!="ink-prop")
    var shapes := mesh.surface_get_blend_shape_arrays(surface)
    var remap := {}
    for index in faces.size():
        var vertex := faces[index]
        if not remap.has(vertex):
            remap[vertex] = remap.size()
        faces[index] = remap[vertex]
    var vertices: int = arrays[Mesh.ARRAY_VERTEX].size()
    for stream in [arrays]+shapes:
        for field in stream.size():
            if stream[field] == null or field == Mesh.ARRAY_INDEX:
                continue
            var original = stream[field]
            var stride := int(original.size()/vertices)
            var compact = original.slice(0,0)
            for vertex in remap:
                for component in stride:
                    compact.append(original[vertex*stride+component])
            stream[field] = compact
    arrays[Mesh.ARRAY_INDEX] = faces
    output.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,shapes)
    return faces.size()/3

func save(root: Window, file: String, recipe: String, lod: String) -> int:
    var spec = JSON.parse_string(FileAccess.get_file_as_string(recipe))
    var actor = preload("res://character/lyra.tscn").instantiate()
    root.add_child(actor)
    if not spec is Dictionary or spec.has("design") or not Recipe.apply(actor,spec):
        push_error("Invalid wardrobe recipe")
        return 1
    actor.player.stop()
    actor.set_process(false)
    actor.set_meta("dyes",actor.dyes)
    actor.set_meta("proportions",actor.proportions)
    actor.scene_file_path = ""
    var total := 0
    for slot in actor.worn:
        var part: MeshInstance3D = actor.worn[slot]
        var mesh: ArrayMesh = part.mesh
        var output := ArrayMesh.new()
        output.resource_name = mesh.resource_name
        for shape in mesh.get_blend_shape_count():
            output.add_blend_shape(mesh.get_blend_shape_name(shape))
        output.blend_shape_mode = mesh.blend_shape_mode
        var count := mesh.get_surface_count()
        var materials := []
        for surface in count:
            materials.append(part.get_surface_override_material(surface))
            var targets: Array = (FAR if lod=="far" else NEAR).get(slot,[])
            var budget: int = targets[surface] if surface<targets.size() else 60
            if lod == "far" and spec.outfit.arms == "ink-field-sleeves":
                var field := {"arms":[328], "top":[322], "back":[196,24], "belt":[36,16], "boots":[76], "hair":[110], "jewels":[20]}
                if field.has(slot):
                    budget = field[slot][surface]
            var actual := reduce_surface(mesh,surface,budget,output,spec.outfit[slot])
            output.surface_set_name(surface,mesh.surface_get_name(surface))
            print(slot," ",materials.back().resource_name," ",mesh.surface_get_array_index_len(surface)/3," -> ",actual," target ",budget)
            total += actual
        part.mesh = output
        for surface in count:
            part.set_surface_override_material(surface,materials[surface])
        actor.fit_piece(part)
    print("GAME_EXPORT ",lod," triangles=",total)
    if total < LIMITS[lod][0] or total > LIMITS[lod][1] or not Exporter.check(actor,spec.outfit):
        push_error("Budget or rig check failed")
        return 1
    var packed := PackedScene.new()
    if packed.pack(actor)!=OK or ResourceSaver.save(packed,file,ResourceSaver.FLAG_COMPRESS)!=OK:
        push_error("Cannot save scene: "+file)
        return 1
    return 0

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

const Tailoring = preload("res://character/field-tailoring.gd")
var chest := -1
var field_style := false
var swordsman := false

func field_surface(arrays: Array, piece: String, surface: int) -> void:
    var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
    var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
    var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
    var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
    var ribbon := Color(.012,.18,.17)
    var coords: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
    for index in points.size():
        var point := points[index]
        if piece in ["ink-robe", "ink-arms-tong-mon", "ink-arms-vo-phuc", "ink-field-sleeves", "body"]:
            point = Tailoring.fit(point, piece, surface, swordsman)
        if not swordsman and (Tailoring.carried(points[index],piece,surface) or piece == "ink-field-basket"):
            var stride := int(bones.size() / points.size())
            for influence in stride:
                bones[index*stride+influence] = chest
                weights[index*stride+influence] = 1. if influence == 0 else 0.
        if piece == "ink-robe" and colors[index].r > .46 and coords[index].x < 29.:
            colors[index] = Color("ede3cc").srgb_to_linear()
        if piece == "ink-hair-bui-nho" and swordsman:
            point.z -= .024 * (1. - smoothstep(1.60,1.69,point.y))
            point.x *= 1. + .09 * smoothstep(1.70,1.76,point.y)
        if piece == "ink-head" or piece.begins_with("ink-hair-") or piece.begins_with("ink-fringe-") or piece in ["ink-field-ties", "ink-orn-vong-tran"]:
            point.x *= 1.36
            point.z *= 1.31
            point.y = 1.73 + (point.y - 1.73) * 1.32
            if piece == "ink-head" and surface == 0:
                if swordsman:
                    var jaw := 1. - smoothstep(1.50,1.579,point.y)
                    point.x *= 1. + .36 * jaw
                    point.y -= .014 * jaw
                    point.z += .009 * jaw * smoothstep(.015,.08,point.z)
                    var brow := absf(point.y - 1.598 - .19 * absf(point.x))
                    if point.z > .068 and absf(point.x) > .018 and absf(point.x) < .088:
                        colors[index] = colors[index].lerp(Color(.022,.013,.009), 1. - smoothstep(.004,.013,brow))
                colors[index] *= Color(1.23,1.19,1.13)
                var cheek := Vector2(absf(point.x) - .055, point.y - 1.525)
                var warmth := (1. - smoothstep(.008,.044,cheek.length())) * smoothstep(.045,.085,point.z)
                colors[index] = colors[index].lerp(Color(.94,.31,.24), warmth * (.37 if swordsman else .56))
            if piece == "ink-field-ties":
                point.x *= .89
                point.z -= .025
                point.x *= 1.08
                point.z += .032
                colors[index] = ribbon
        elif piece == "ink-field-skirt":
            var motif := coords[index].x > 28. and point.z > .095 and point.y > .455 and point.y < .735 and absf(point.x) < .12
            if (coords[index].x >= 22.9 and coords[index].x <= 24.1) or motif:
                var drop := 1. - smoothstep(.43,1.04,point.y)
                point.y -= drop * (.095 if swordsman else .071)
                var fold := cos(10. * atan2(point.x,point.z) + 1.6 * point.y)
                point.z *= 1. + (.15 + .065 * fold) * drop
                point.x *= 1. + .105 * drop * fold
                var overlap := smoothstep(.06,.19,absf(point.x)) * drop
                point.x *= 1. + .16 * overlap
                point.y += .078 * overlap + .026 * drop * fold
                if not motif and (colors[index].r > .25 or point.z < .12 or absf(point.x) > .115):
                    colors[index] = Color("ede3cc").srgb_to_linear()
                if coords[index].y < .16 and not motif and point.z > .12 and absf(point.x) < .115:
                    colors[index] = ribbon
                colors[index] *= 1. + .24 * fold * drop
                if swordsman:
                    point.x += .042 * drop
                    if motif:
                        var height := points[index].y
                        var center := -.16 * points[index].z
                        var width := .56 if height < .65 else 1.65
                        point.x = .042 * drop + center + (points[index].x - center) * width
                        point.z += .012
                        colors[index] = ribbon * .72
            var fullness := smoothstep(.12,.25,point.y) * (1. - smoothstep(.31,.47,point.y))
            point.z *= 1. + .22 * fullness
            point.x += (point.x - signf(point.x) * .12) * .17 * fullness
            if not motif and coords[index].x >= 22.9 and coords[index].x <= 24.1 and points[index].y < .56:
                colors[index] = ribbon if points[index].y < .46 else Color("ede3cc").srgb_to_linear()
        elif piece.begins_with("ink-belt-") and surface == 0:
            point.x *= 1.055
            point.z *= 1.06
            point.y = 1.055 + (point.y - 1.055) * 1.25
            colors[index] = ribbon
        elif piece in ["ink-field-sleeves", "ink-arms-tong-mon", "ink-arms-vo-phuc"]:
            var cuff := points[index].y
            var shade := cos(coords[index].x * TAU * 3.)
            colors[index] *= 1. + .14 * shade
            if swordsman and cuff >= 1.06:
                colors[index] = Color("ede3cc").srgb_to_linear() * (1. + .12 * shade)
            elif swordsman and cuff < 1.06:
                colors[index] = Color(.024,.047,.093) if cuff < 1.035 else Color(.49,.28,.089)
            elif cuff < .97:
                colors[index] = ribbon if cuff < (.92 if swordsman else .95) else Color(.69,.41,.13)
        elif piece == "ink-field-basket" and surface == 0:
            if point.y < 1.34:
                var weave := sin(atan2(point.x,point.z+.215)*24.) * cos(point.y*185.)
                colors[index] *= 1.32 + .58*weave
            elif point.y > 1.41 and point.x > .035 and point.z > -.22:
                colors[index] = Color(.98,.58,.21) if point.y < 1.429 else Color(.98,.89,.66)
            var rise := clampf((point.y - 1.08) / .26,0.,1.)
            var curve := .81 + .26 * sin(rise * 2.05)
            point.x = point.x * 1.24 * curve - .19
            point.z = .19 + (point.z + .237) * 1.36 * curve
            point.y = 1.015 + (point.y - 1.25) * .86 + maxf(0.,point.y - 1.34) * 1.55
        elif piece == "ink-scabbard":
            if surface != 0 or point.z < -.115:
                var blade_x := point.x / 1.62 if surface == 0 else point.x
                var diagonal := Vector2(blade_x + .146,point.y - 1.436).rotated(-.549)
                point.x = .236 + diagonal.x * 1.65 - diagonal.y * .39
                point.y = 1.033 + diagonal.y * .82
                point.z = .125 + (point.z + (.159 if surface == 0 else .142)) * 1.71 + .93 * diagonal.y
                if outline:
                    point.x = -.06 + diagonal.x * 2.98 - 1.09 * diagonal.y
                    point.y = 1.237 + .78 * diagonal.y
                    point.z = -.235 + (point.z - .125 - .93 * diagonal.y) * 1.72 + .19 * diagonal.y
                if surface == 0 and colors[index].r < .11:
                    colors[index] = Color(.013,.044,.085)
            else:
                point.x *= .83
        points[index] = point
    arrays[Mesh.ARRAY_VERTEX] = points
    arrays[Mesh.ARRAY_BONES] = bones
    arrays[Mesh.ARRAY_WEIGHTS] = weights
    arrays[Mesh.ARRAY_COLOR] = colors
    arrays[Mesh.ARRAY_TEX_UV] = coords

const Finish = preload("res://character/disciple_finish.gd")
var job := ""
var outline: RefCounted

func reduce_surface(mesh: ArrayMesh, surface: int, budget: int, output: ArrayMesh, piece: String) -> int:
    var arrays := mesh.surface_get_arrays(surface)
    style_surface(arrays, piece, surface)
    if field_style:
        field_surface(arrays, piece, surface)
        if outline:
            outline.fit(arrays,piece,surface)
    elif outline:
        outline.fit_trade(arrays,piece,surface)
    if outline and job in Finish.JOBS:
        Finish.tailor(arrays,piece,surface,job,outline.palette)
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
    job = spec.get("id", "")
    field_style = spec.get("id", "") in ["disciple_herbalist", "disciple_swordsman"]
    if field_style or spec.get("outline",false):
        actor.set_meta("field_style",true)
        if spec.get("outline",false):
            var sheet = JSON.parse_string(FileAccess.get_file_as_string(recipe.get_base_dir().path_join("sheet.json")))
            if not sheet is Dictionary or not sheet.has("palette") or sheet.get("views",[]).size() != 3:
                push_error("Missing three-view outline")
                return 1
            outline = preload("res://tools/disciple-outline.gd").new(sheet)
            if not field_style:
                outline.trade_cut = spec.id.trim_prefix("disciple_")
                actor.set_meta("trade_palette",sheet.palette)
    swordsman = spec.get("id", "") == "disciple_swordsman"
    if field_style and not swordsman:
        var skin: Skin = actor.worn.body.skin
        var rig: Skeleton3D = actor.get_node("Rig")
        for binding in skin.get_bind_count():
            if skin.get_bind_bone(binding) == rig.find_bone("Chest"):
                chest = binding
                break
        if chest < 0:
            push_error("Missing chest binding")
            return 1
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
            if lod == "far" and spec.outfit.arms == "ink-field-sleeves" and not swordsman:
                var field := {"arms":[328], "top":[322], "back":[196,24], "belt":[36,16], "boots":[76], "hair":[110], "jewels":[20]}
                if field.has(slot):
                    budget = field[slot][surface]
            if field_style and lod == "far":
                if slot == "arms" and surface == 1 and swordsman:
                    budget = 28
                elif slot == "jewels":
                    budget = 72
                elif slot == "body" and surface == 1:
                    budget = 126
                elif slot == "back" and surface == 0:
                    budget -= 19
            if field_style and not swordsman and lod == "near" and slot == "body" and surface == 0:
                budget = 260
            if field_style and not swordsman and slot == "arms":
                budget -= 175 if lod == "near" else 64
            if outline and slot == "back" and surface == 0:
                budget -= 165 if lod == "near" else 54
            if outline and not field_style and lod == "far" and slot == "skirt":
                budget -= 48
            if spec.get("id","") in ["disciple_smith","disciple_carpenter","npc_archer"] and slot in ["top","arms","hair","skirt"]:
                budget -= 28 if lod == "far" else 55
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

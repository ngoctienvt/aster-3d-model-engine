extends RefCounted
# Keep the original surface and skin at full detail. Add distance-selected index buffers.
static func generate(source: ArrayMesh, piece: String) -> ArrayMesh:
    var bake := ImporterMesh.new()
    for i in source.get_blend_shape_count():
        bake.add_blend_shape(source.get_blend_shape_name(i))
    for i in source.get_surface_count():
        bake.add_surface(Mesh.PRIMITIVE_TRIANGLES,source.surface_get_arrays(i),
            source.surface_get_blend_shape_arrays(i),{},null,source.surface_get_name(i))
    bake.generate_lods(60.,25.,[])
    var output := ArrayMesh.new()
    for i in source.get_blend_shape_count():
        output.add_blend_shape(source.get_blend_shape_name(i))
    output.blend_shape_mode = source.blend_shape_mode
    var level_count := 0
    var keep := 0
    var original := 0
    for i in source.get_surface_count():
        var levels := {}
        var label := source.surface_get_name(i)
        var total := source.surface_get_array_index_len(i)
        var min_indices := total
        # Preserve ink strokes and the eyelid rig until the face is subpixel.
        var preserve := label.begins_with("anime-") and label not in ["anime-skin","anime-hair"]
        if not preserve and label not in ["eyes","ink","lashes","crystal","cornea","lid","fringe","tear","chibi-eye","jade"] and total>360:
            for k in mini(3,bake.get_surface_lod_count(i)):
                var idx := bake.get_surface_lod_indices(i,k)
                if idx.size()<total*.105 or idx.size()<96:
                    break
                var error := maxf(.0065*(1<<k),bake.get_surface_lod_size(i,k))
                if label in ["face","anime-skin"]:
                    error *= 1.35
                levels[error] = idx
                min_indices = mini(min_indices,idx.size())
                level_count+=1
        original+=total
        keep+=min_indices
        output.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,source.surface_get_arrays(i),
            source.surface_get_blend_shape_arrays(i),levels)
        output.surface_set_name(i,label)
    output.set_meta("lod_count",level_count)
    output.set_meta("near_triangles",int(original/3.))
    output.set_meta("far_triangles",int(keep/3.))
    print("LOD ",piece," near=",int(original/3.)," far=",int(keep/3.)," buffers=",level_count)
    return output

extends RefCounted

const BASE := "res://assets/cultivation-together/characters/"

static func apply_variant(actor: Node3D, seed_value: int, sex: String) -> int:
    if sex not in ["male", "female"] or not actor.has_node("Rig"):
        return -1
    var data = JSON.parse_string(FileAccess.get_file_as_string(BASE + "variants.json"))
    if not data is Dictionary or data.get("version") != 1:
        return -1
    var index := (5 * posmod(seed_value, 24) + 7) % 24
    var rig := actor.get_node("Rig")
    var head := rig.get_node_or_null("ink-head") as MeshInstance3D
    var hair := rig.find_child("ink-hair-*",false,false) as MeshInstance3D
    if not head or not hair or actor.get("lod") not in ["near","far"]:
        return -1
    var style: String = data.hair[index % 4]
    var mesh := load(BASE + "appearance/" + style + "-" + actor.get("lod") + ".res") as ArrayMesh
    if not mesh:
        return -1
    var paint := hair.get_surface_override_material(0)
    hair.mesh = mesh
    hair.set_surface_override_material(0,paint)
    var face: Dictionary = data.faces[sex][index / 12]
    var broad: bool = face.Jaw > 0.
    head.scale = Vector3(1.105 if broad else .94,1.,1.04 if broad else .99)
    hair.scale.x = head.scale.x
    var fringe := rig.find_child("ink-fringe-*",false,false) as MeshInstance3D
    if fringe:
        fringe.scale.x = head.scale.x
    for shape in face:
        head.set_blend_shape_value(head.find_blend_shape_by_name(shape),face[shape])
    for part in rig.get_children():
        if part is MeshInstance3D:
            for surface in part.mesh.get_surface_count():
                var material := part.get_surface_override_material(surface) as ShaderMaterial
                if material and material.resource_name in ["ink-face","ink-skin"]:
                    material.set_shader_parameter("dye_skin", Color(data.skin[(index / 4) % 3]))
    return index


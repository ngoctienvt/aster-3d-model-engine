extends RefCounted

const WOOD := "a26a43"
const PAPER := "d4bd8b"
const INK := "263334"
const RED := "b9433d"
var output := ArrayMesh.new()
var sides := 8
var bind := -1
var colors := PackedStringArray()

func segment(center: Vector3, axis: Vector3, bottom: float, top: float, color: String) -> void:
    var cylinder := CylinderMesh.new()
    cylinder.radial_segments = sides
    cylinder.rings = 0
    cylinder.height = axis.length()
    cylinder.bottom_radius = bottom
    cylinder.top_radius = top
    var arrays := cylinder.get_mesh_arrays()
    var rotation := Basis(Quaternion(Vector3.UP, axis.normalized()))
    var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
    var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
    var bones := PackedInt32Array()
    var weights := PackedFloat32Array()
    for index in vertices.size():
        vertices[index] = center + rotation * vertices[index]
        normals[index] = rotation * normals[index]
        bones.append_array([bind,0,0,0])
        weights.append_array([1.,0.,0.,0.])
    arrays[Mesh.ARRAY_VERTEX] = vertices
    arrays[Mesh.ARRAY_NORMAL] = normals
    arrays[Mesh.ARRAY_TANGENT] = null
    arrays[Mesh.ARRAY_BONES] = bones
    arrays[Mesh.ARRAY_WEIGHTS] = weights
    output.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
    colors.append(color)

func logs() -> void:
    var axis := Vector3(.08,.09,.84)
    for offset in [Vector3(-.08,0,0), Vector3(.08,0,0), Vector3(0,.137,0)]:
        var center: Vector3 = Vector3(-.245,1.492,-.03) + offset
        segment(center,axis,.081,.078,WOOD)
        segment(center+axis*.504,axis*.009,.068,.068,PAPER)
        segment(center-axis*.504,axis*.009,.071,.071,PAPER)
    for offset in [-.27,.27]:
        segment(Vector3(-.245,1.538,-.03)+axis*offset,axis*.055,.172,.172,INK)

func medicine() -> void:
    var point := Vector3(.303,.99,.18)
    var profile := [[-.17,.064],[-.115,.119],[-.035,.13],[.055,.071],[.116,.095],[.186,.047],[.22,.042],[.26,.045]]
    for index in range(1,profile.size()):
        var lower: Array = profile[index-1]
        var upper: Array = profile[index]
        segment(point+Vector3.UP*(lower[0]+upper[0])*.5,Vector3.UP*(upper[0]-lower[0]),lower[1],upper[1],[WOOD,"c9a35c","c9a35c",PAPER,PAPER,RED,WOOD][index-1])
    segment(point+Vector3.UP*.054,Vector3.UP*.028,.087,.087,RED)
    segment(point+Vector3(-.06,.122,-.076),Vector3(-.115,.15,-.155),.018,.018,INK)

func scroll() -> void:
    var axis := Vector3(.22,.56,.08)
    var center := Vector3(.33,1.065,.139)
    segment(center,axis,.09,.09,PAPER)
    segment(center,axis*.145,.094,.094,RED)
    for signum in [-1,1]:
        segment(center+axis*.48*signum,axis*.05,.095,.095,WOOD)
        segment(center+axis*.544*signum,axis*.078,.042,.042,INK)
    segment(center+Vector3(-.075,0,-.056),Vector3(-.15,0,-.112),.024,.024,INK)

func equip(actor: Node3D, rig: Skeleton3D, skin: Skin, job: String, level: String) -> void:
    if job not in ["disciple_carpenter","disciple_healer","disciple_scholar"]:
        return
    sides = 7 if level == "far" else 16
    var bone := rig.find_bone("Chest" if job == "disciple_carpenter" else "Hips")
    for index in skin.get_bind_count():
        if skin.get_bind_bone(index) == bone:
            bind = index
            break
    assert(bind >= 0)
    match job:
        "disciple_carpenter": logs()
        "disciple_healer": medicine()
        "disciple_scholar": scroll()
    var part := MeshInstance3D.new()
    part.name = "Profession"
    part.mesh = output
    part.skeleton = NodePath("..")
    part.skin = skin
    rig.add_child(part)
    part.owner = actor
    for index in colors.size():
        var material := StandardMaterial3D.new()
        material.albedo_color = Color(colors[index])
        material.roughness = 1.
        material.resource_name = "tool-" + colors[index]
        part.set_surface_override_material(index,material)


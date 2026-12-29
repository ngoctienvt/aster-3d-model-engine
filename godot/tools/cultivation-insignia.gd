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
        segment(Vector3(-.245,1.538,-.03)+axis*offset,axis*.095,.175,.175,"288477")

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

func wicker(rig: Skeleton3D, skin: Skin) -> void:
    attach(rig,skin,"Chest")
    var center := Vector3(-.19,1.015,.19)
    sides = 8
    for index in 6:
        var rise := .13 + .17 * index
        var radius := .141 + .061 * rise
        segment(center + Vector3.UP * (-.146 + rise * .224),Vector3.UP*.024,radius,radius+.006,"e2a862" if index%2 else "96512b")
    sides = 3
    for index in 10:
        var angle := TAU * index / 10.
        var radial := Vector3(cos(angle),0.,sin(angle))
        segment(center + radial*.177 - Vector3.UP*.037,Vector3.UP*.207 + radial*.056,.008,.009,"b87539")
    for offset in [Vector3(.053,.166,.089),Vector3(-.024,.196,.106)]:
        for petal in 5:
            var angle := TAU * petal / 5.
            var axis := Vector3(sin(angle),cos(angle),0.)*.026
            segment(center + offset + axis*.5,axis,.006,.012,"fff0ce")
        segment(center+offset,Vector3.BACK*.024,.013,.011,"e99932")

func sprig(rig: Skeleton3D, skin: Skin, level: String) -> void:
    attach(rig,skin,"Chest")
    sides = 3
    var stem := Vector3(.222,1.155,.212)
    var growth := Vector3(.072,.247,.018)
    segment(stem+growth*.5,growth,.006,.003,"436842")
    for index in (5 if level == "near" else 2):
        var axis := Vector3(.073 if index%2 else -.071,.061,.022)
        var base := stem + growth*(.22+.145*index)
        segment(base+axis*.25,axis*.5,.003,.024,"497438")
        segment(base+axis*.75,axis*.5,.024,.002,"92ac4d")

func equip(actor: Node3D, rig: Skeleton3D, skin: Skin, job: String, level: String) -> void:
    if job.begins_with("npc_"):
        sides = 5 if level == "far" else 12
        npc(rig, skin, job)
    elif job == "disciple_herbalist" and actor.has_meta("field_style"):
        if level == "near":
            wicker(rig,skin)
        sprig(rig,skin,level)
    elif job not in ["disciple_carpenter","disciple_healer","disciple_scholar"]:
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

func attach(rig: Skeleton3D, skin: Skin, bone: String) -> void:
    bind = -1
    for index in skin.get_bind_count():
        if skin.get_bind_bone(index) == rig.find_bone(bone):
            bind = index
            break
    assert(bind >= 0)

func npc(rig: Skeleton3D, skin: Skin, job: String) -> void:
    if job == "npc_visitor":
        attach(rig, skin, "Chest")
        segment(Vector3(0,1.395,0),Vector3.UP*.084,.187,.123,"40605d")
        segment(Vector3(.127,1.29,.115),Vector3(.025,.19,0),.034,.049,"40605d")
        return
    if job == "npc_merchant":
        attach(rig, skin, "Chest")
        segment(Vector3(0,1.21,-.245),Vector3.UP*.54,.197,.255,WOOD)
        for height in [1.02,1.35,1.47]:
            var width: float = .211 + (height-1.)*.11
            segment(Vector3(0,height,-.245),Vector3.UP*.04,width,width,INK)
        segment(Vector3(0,1.53,-.25),Vector3.RIGHT*.65,.105,.105,PAPER)
        for side in [-1.,1.]:
            segment(Vector3(side*.18,1.53,-.25),Vector3.RIGHT*.046,.112,.112,"40605d")
        return
    var guard := job == "npc_guard"
    attach(rig, skin, "Head")
    var brim := .248 if guard else .335
    segment(Vector3(0,1.64,0),Vector3.UP*.043,brim,brim,INK)
    segment(Vector3(0,1.721,0),Vector3.UP*.135,brim,.122 if guard else .028,"40605d" if guard else PAPER)
    segment(Vector3(0,1.797,0),Vector3.UP*.04,.08,.04,"b94a3d")
    attach(rig, skin, "Chest")
    for side in [-1.,1.]:
        var point := Vector3(.217*side,1.36,0)
        segment(point,Vector3.UP*.132,.153 if guard else .115,.09,INK)
        segment(point-Vector3.UP*.048,Vector3.UP*.024,.156 if guard else .119,.15 if guard else .114,PAPER)
    if guard:
        attach(rig, skin, "WristR")
        var grip := Vector3(-.267,.79,.05)
        var axis := Vector3(-.15,.965,.21).normalized()
        segment(grip+axis*.195,axis*1.83,.026,.023,WOOD)
        segment(grip+axis*1.05,axis*.142,.074,.038,"b94a3d")
        segment(grip+axis*1.245,axis*.263,.078,.003,INK)
        segment(grip+axis*1.245+Vector3.FORWARD*.012,axis*.263,.066,.002,PAPER)
    else:
        attach(rig, skin, "WristL")
        var grip := Vector3(.267,.79,.05)
        for side in [-1.,1.]:
            var elbow := Vector3(.14,side*.37,.035)
            var tip := Vector3(.085,side*.61,-.22)
            segment(grip+elbow*.5,elbow,.042,.038,WOOD)
            segment(grip+(tip+elbow)*.5,tip-elbow,.04,.015,INK)
        segment(grip+Vector3(.085,0,-.22),Vector3.UP*1.22,.009,.009,PAPER)
        attach(rig,skin,"Chest")
        segment(Vector3(0,1.28,-.195),Vector3(.44,.66,0),.094,.111,WOOD)
        segment(Vector3(.26,1.67,-.195),Vector3(.15,.225,0),.06,.087,PAPER)


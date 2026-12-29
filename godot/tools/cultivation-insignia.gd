extends RefCounted

const WOOD := "a26a43"
const PAPER := "d4bd8b"
const INK := "263334"
const RED := "b9433d"
var output := ArrayMesh.new()
var sides := 8
var bind := -1
var colors := PackedStringArray()

func segment(center: Vector3, axis: Vector3, bottom: float, top: float, color: String, depth := 1., rounded := false) -> void:
    var cylinder := CylinderMesh.new()
    cylinder.radial_segments = sides
    cylinder.rings = 4 if rounded else 0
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
        if rounded and absf(normals[index].y) < .8:
            var height := 2. * vertices[index].y / cylinder.height
            var taper := sqrt(1. - .84 * height * height)
            vertices[index].x *= taper
            vertices[index].z *= taper
            normals[index] = Vector3(normals[index].x * taper, height * .56, normals[index].z * taper).normalized()
        elif rounded:
            vertices[index].x *= .4
            vertices[index].z *= .4
        vertices[index].z *= depth
        normals[index].z /= depth
        normals[index] = normals[index].normalized()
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
    var center := Vector3(-.263,1.029,.243)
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
    var growth := Vector3(.099,.275,.018)
    segment(stem+growth*.5,growth,.006,.003,"436842")
    for index in (5 if level == "near" else 2):
        var axis := Vector3(.073 if index%2 else -.071,.061,.022)
        var base := stem + growth*(.22+.145*index)
        segment(base+axis*.25,axis*.5,.004,.034,"286f48")
        segment(base+axis*.75,axis*.5,.034,.002,"a8c758")

func equip(actor: Node3D, rig: Skeleton3D, skin: Skin, job: String, level: String) -> void:
    if actor.has_meta("trade_palette"):
        trade(rig,skin,job,level,actor.get_meta("trade_palette"))
        actor.remove_meta("trade_palette")
    elif job.begins_with("npc_"):
        sides = 5 if level == "far" else 12
        if level == "near":
            attach(rig,skin,"Chest")
            if job in ["npc_guard","npc_archer"]:
                segment(Vector3(0,1.218,.16),Vector3.BACK*.033,.059,.046,PAPER)
                segment(Vector3(0,1.218,.18),Vector3.BACK*.022,.034,.031,RED)
            elif job == "npc_merchant":
                for side in [-1.,1.]:
                    segment(Vector3(side*.165,1.21,.127),Vector3(side*.052,.39,-.072),.023,.031,WOOD)
            else:
                segment(Vector3(0,1.39,0),Vector3.UP*.08,.163,.136,PAPER)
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
    match "" if actor.has_meta("field_style") else job:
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

func trade(rig: Skeleton3D, skin: Skin, job: String, level: String, dye: Dictionary) -> void:
    sides = 4 if level == "far" else 10
    attach(rig,skin,"Chest")
    for direction in [-1.,1.]:
        var lapel := Vector3(direction*.162,.242,-.088)
        var crossing := Vector3(direction*.045,1.322,.132 + direction*.009)
        segment(crossing,lapel,.031,.033,dye.trim,.36)
        segment(crossing+Vector3(-direction*.024,.0,.011),lapel,.008,.009,PAPER,.5)
    if job in ["disciple_healer","disciple_scholar"]:
        var healer := job == "disciple_healer"
        for signum in [-1.,1.]:
            if level == "near":
                segment(Vector3(signum*.079,.655,.159),Vector3(-signum*.062,.805,-.09),.027,.021,dye.trim,.34)
                segment(Vector3(signum*.104,.246,.198),Vector3.UP*.08,.011,.006,dye.accent)
        segment(Vector3(0,1.054,.008),Vector3.UP*.093,.194,.184,dye.pants if healer else dye.trim,.84)
    if job == "disciple_scholar":
        var axis := Vector3(.405,.76,0)
        var center := Vector3(.07,1.265,-.196)
        segment(center,axis,.087,.087,PAPER)
        for end in [-.43,.43]:
            segment(center+axis*end,axis*.068,.093,.093,dye.hair)
        segment(center,axis*.122,.095,.095,dye.belt)
        attach(rig,skin,"Head")
        sides = 6 if level == "far" else 10
        segment(Vector3(0,1.765,-.025),Vector3.UP*.165,.142,.107,dye.hair,.84)
        segment(Vector3(0,1.703,-.025),Vector3.UP*.034,.15,.145,dye.trim,.88)
        segment(Vector3(0,1.792,-.028),Vector3.RIGHT*.345,.013,.017,PAPER)
    elif job == "disciple_healer":
        segment(Vector3(-.078,1.216,.167),Vector3(.29,.476,-.072),.016,.016,dye.leather,.48)
        attach(rig,skin,"Hips")
        segment(Vector3(-.252,.947,.201),Vector3.UP*.238,.122,.1,dye.leather,1.,true)
        segment(Vector3(-.252,1.026,.201),Vector3.UP*.035,.089,.077,dye.belt)
        segment(Vector3(-.252,1.091,.201),Vector3.UP*.12,.078,.055,"c78946",1.,true)
        segment(Vector3(-.252,1.151,.201),Vector3.UP*.046,.036,.038,dye.accent)
        segment(Vector3(-.252,1.,.31),Vector3.BACK*.022,.039,.038,dye.accent)
        segment(Vector3(-.252,.931,.307),Vector3.UP*.09,.014,.014,dye.cloth)
    else:
        var smith := job == "disciple_smith"
        for side in [-1.,1.]:
            segment(Vector3(.126*side,1.31,.127),Vector3(.062*side,.255,-.117),.025,.031,dye.leather)
        attach(rig,skin,"Hips")
        sides = 4 if level == "far" else 12
        attach(rig,skin,"Chest")
        segment(Vector3(0,1.146,.157),Vector3.UP*.265,.179,.142,dye.trim,.31)
        attach(rig,skin,"Hips")
        var apron := Vector3(0,.805,.201)
        segment(apron,Vector3.UP*.424,.208,.168,dye.trim,.27)
        segment(apron-Vector3.UP*.204,Vector3.UP*.035,.211,.211,dye.accent,.27)
        sides = 4 if level == "far" else 8
        segment(Vector3(0,1.012,.018),Vector3.UP*.108,.224,.213,dye.belt,.94)
        if level == "near":
            segment(Vector3(.094,.846,.267),Vector3(.035,-.302,0),.035,.048,dye.belt,.37)
            segment(Vector3(.09,1.015,.217),Vector3.BACK*.082,.046,.038,dye.belt)
            segment(Vector3(-.09,.87,.261),Vector3.UP*.132,.073,.082,dye.leather,.22)
            segment(Vector3(-.09,.924,.269),Vector3.UP*.023,.086,.085,dye.accent,.22)
            if not smith:
                attach(rig,skin,"Head")
                segment(Vector3(0,1.49,.071),Vector3.UP*.046,.023,.059,dye.hair,.39)
                for signum in [-1.,1.]:
                    segment(Vector3(signum*.022,1.528,.092),Vector3(signum*.056,-.021,0),.009,.004,dye.hair,.58)
        for suffix in ["L","R"]:
            var knee := rig.find_bone("Knee"+suffix)
            var hip := rig.get_bone_parent(knee)
            var joint := rig.get_bone_global_rest(knee).origin
            var thigh := rig.get_bone_global_rest(hip).origin - joint
            attach(rig,skin,rig.get_bone_name(hip))
            segment(joint+thigh*.46,thigh*1.14,.105,.136,dye.pants)
            attach(rig,skin,"Knee"+suffix)
            segment(joint-Vector3.UP*.063,Vector3.UP*.208,.079,.118,dye.pants)
            if level == "near":
                segment(joint-Vector3.UP*.155,Vector3.UP*.041,.083,.09,dye.belt)
                attach(rig,skin,"Elbow"+suffix)
                var elbow := rig.find_bone("Elbow"+suffix)
                var shoulder := rig.get_bone_parent(elbow)
                var upper := rig.get_bone_global_rest(shoulder).origin-rig.get_bone_global_rest(elbow).origin
                attach(rig,skin,rig.get_bone_name(shoulder))
                segment(rig.get_bone_global_rest(elbow).origin+upper*.57,upper*1.19,.083,.108,dye.skin if smith else dye.cloth,1.,true)
                attach(rig,skin,"Elbow"+suffix)
                var wrist := rig.get_bone_global_rest(rig.find_bone("Wrist"+suffix)).origin
                var forearm := rig.get_bone_global_rest(rig.find_bone("Elbow"+suffix)).origin-wrist
                segment(wrist+forearm*.48,forearm*.94,.054,.078,dye.hair if smith else dye.leather,1.,true)
                segment(wrist+forearm*.86,forearm*.11,.073,.074,dye.accent)
        attach(rig,skin,"WristR")
        var grip := rig.get_bone_global_rest(rig.find_bone("WristR")) * Vector3(0,-.084,.018)
        var axis := Vector3(-.137,-.458,.089)
        grip += axis*.18
        segment(grip,axis,.024,.028,dye.leather)
        segment(grip+axis*.405,Vector3(.268,-.075,0),.077 if smith else .064,.068 if smith else .06,dye.hair if smith else dye.accent)
        segment(grip+axis*.405,Vector3(.064,.015,0),.093 if smith else .069,.091 if smith else .069,dye.belt)
        if smith:
            attach(rig,skin,"Head")
            segment(Vector3(0,1.665,0),Vector3(.004,.035,.006),.133,.131,dye.accent,.96)
            if level == "near":
                segment(Vector3(.146,1.61,-.119),Vector3(.167,-.132,-.077),.025,.012,dye.accent)

func npc(rig: Skeleton3D, skin: Skin, job: String) -> void:
    if job == "npc_visitor":
        attach(rig, skin, "Chest")
        segment(Vector3(-.172,1.18,.137),Vector3(.042,.46,-.086),.046,.065,INK)
        attach(rig,skin,"Head")
        segment(Vector3(0,1.791,0),Vector3.UP*.255,.327,.086,WOOD)
        attach(rig,skin,"Chest")
        segment(Vector3(0,1.376,0),Vector3.UP*.084,.187,.123,"40605d")
        segment(Vector3(.127,1.29,.115),Vector3(.025,.19,0),.034,.049,"40605d")
        return
    if job == "npc_merchant":
        attach(rig, skin, "Chest")
        segment(Vector3(0,1.16,-.175),Vector3.UP*.31,.141,.151,WOOD)
        for height in [1.04,1.29]:
            var width: float = .15 + (height-1.)*.02
            segment(Vector3(0,height,-.175),Vector3.UP*.04,width,width,INK)
        segment(Vector3(0,1.19,.203),Vector3.RIGHT*.41,.076,.076,PAPER)
        segment(Vector3(0,.824,0),Vector3.UP*.312,.292,.19,RED,.77)
        segment(Vector3(0,.968,0),Vector3.UP*.039,.253,.241,INK,.84)
        for side in [-1.,1.]:
            segment(Vector3(side*.226,.916,.124),Vector3.UP*.196,.102,.071,WOOD)
            segment(Vector3(side*.226,.997,.124),Vector3.UP*.035,.082,.08,PAPER)
        for side in [-1.,1.]:
            segment(Vector3(side*.14,1.19,.203),Vector3.RIGHT*.046,.081,.081,RED)
        return
    var guard := job == "npc_guard"
    attach(rig, skin, "Head")
    var brim := .248 if guard else .335
    segment(Vector3(0,1.694,0),Vector3.UP*.036,brim,brim,INK)
    segment(Vector3(0,1.768,0),Vector3.UP*.124,brim,.122 if guard else .028,"40605d" if guard else PAPER)
    segment(Vector3(0,1.837,0),Vector3.UP*.04,.08,.04,"b94a3d")
    attach(rig, skin, "Chest")
    for side in [-1.,1.]:
        var point := Vector3(.205*side,1.36,0)
        segment(point,Vector3(-side*.055,.109,0),.127 if guard else .096,.059,INK)
        segment(point-Vector3.UP*.048,Vector3.UP*.024,.13 if guard else .1,.118 if guard else .094,PAPER)
    if guard:
        segment(Vector3(0,1.272,0),Vector3.UP*.218,.19,.238,INK,.81)
        segment(Vector3(0,1.167,0),Vector3.UP*.033,.211,.207,RED,.81)
        segment(Vector3(0,1.23,.184),Vector3.BACK*.03,.077,.062,PAPER)
        attach(rig, skin, "WristR")
        var grip := rig.get_bone_global_rest(rig.find_bone("WristR")) * Vector3(0,-.084,.018)
        var axis := Vector3(-.15,.965,.21).normalized()
        segment(grip+axis*.195,axis*1.83,.026,.023,WOOD)
        segment(grip+axis*1.05,axis*.142,.074,.038,"b94a3d")
        segment(grip+axis*1.245,axis*.263,.078,.003,INK)
        segment(grip+axis*1.245+Vector3.FORWARD*.012,axis*.263,.066,.002,PAPER)
    else:
        segment(Vector3(0,1.222,.157),Vector3(.378,.396,-.035),.044,.049,WOOD,.49)
        attach(rig, skin, "WristL")
        var grip := rig.get_bone_global_rest(rig.find_bone("WristL")) * Vector3(0,-.084,.018)
        segment(grip,Vector3.UP*.204,.034,.034,RED)
        for side in [-1.,1.]:
            var elbow := Vector3(.264,side*.397,.143)
            var tip := Vector3(.085,side*.67,-.12)
            segment(grip+elbow*.5,elbow,.042,.038,WOOD)
            segment(grip+(tip+elbow)*.5,tip-elbow,.04,.015,INK)
        segment(grip+Vector3(.085,0,-.12),Vector3.UP*1.34,.009,.009,PAPER)
        attach(rig,skin,"Chest")
        segment(Vector3(0,1.28,-.195),Vector3(.34,.54,0),.061,.073,WOOD)
        segment(Vector3(.19,1.59,-.195),Vector3(.095,.15,0),.042,.053,PAPER)


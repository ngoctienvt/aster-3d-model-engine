extends RefCounted
# A personal mesh replaces a catalog piece only while that piece is equipped.
# Never load a path supplied by a recipe. All ids and resource basenames are bounded.
const Slots=preload("res://character/slots.gd")
const ROOT="res://character/designs/"
const PARTS={"hair":["anime-bob","anime-buns","anime-cascade","anime-mist","anime-plait","anime-swept"],
    "jewels":["anime-pin"],"top":["anime-coat"],"skirt":["anime-flare"],"train":["anime-streamers"]}
const REGIONS={
    "eyes":["Eyes","EyeTilt","IrisSize","Almond","Spacing","Sockets","Brows","iris"],
    "nose":["Bridge"],"jaw":["Jaw","Chin","Cheeks","Taper"],"mouth":["Mouth","Smile"],
    "body":["Frame","Build","Waist","Height","NeckLength","NeckWidth","Legs","Cranium","Junior","Elder"],
    "face":["head","skin"],"hair":["hair","fringe"],"jewels":["jewels"],"colors":["fabric","gold"],
    "outfit":["top","skirt","boots","arms","train","belt","neck","pouch","shoulders","back","tail","facewear"],
    "equipment":["weapon","offhand"]}
const FACE=["eyes","nose","jaw","mouth","face"]
const MAPS={"face_sdf":"anime-sdf","brocade":"brocade"}

static func valid(data: Variant) -> bool:
    if not data is Dictionary:
        return false
    if data.is_empty():
        return true
    if data.get("version")!=1 or not data.get("assets") is Dictionary or not data.get("locks") is Array:
        return false
    if typeof(data.get("seed")) not in [TYPE_FLOAT,TYPE_INT] or data.seed!=int(data.seed) or data.seed<0 or data.seed>2147483647:
        return false
    for region in data.locks:
        if not region is String or (region not in REGIONS and region not in Slots.OPTIONS):
            return false
    var token:=RegEx.create_from_string("^[0-9a-f]{24}$")
    for slot in data.assets:
        var record=data.assets[slot]
        if not record is Dictionary or not record.get("id") is String or not record.get("rev") is String:
            return false
        if record.rev.length()!=24 or token.search(record.rev)==null:
            return false
        if slot in PARTS:
            if record.id not in PARTS[slot] or not ResourceLoader.exists(path(record),"ArrayMesh"):
                return false
        elif slot in MAPS:
            if record.id!=MAPS[slot] or not ResourceLoader.exists(path(record),"Texture2D"):
                return false
        else:
            return false
    var art=data.get("art",{})
    if not art is Dictionary:
        return false
    for key in art:
        if key=="tips":
            if not art[key] is String or art[key].length()!=6 or not Color.html_is_valid(art[key]):
                return false
        elif key in ["gloss","iris","shine"]:
            if typeof(art[key]) not in [TYPE_FLOAT,TYPE_INT] or not is_finite(art[key]) or art[key]<0 or art[key]>1:
                return false
        else:
            return false
    return true

static func path(record: Dictionary) -> String:
    return ROOT+record.rev+"/"+record.id+".res"

static func mesh_path(data: Dictionary,slot: String,piece: String) -> String:
    var record: Dictionary=data.get("assets",{}).get(slot,{})
    if record.get("id")==piece:
        return path(record)
    return "res://character/parts/"+piece+".res"

static func frozen(data: Dictionary, key: String) -> bool:
    var locks: Array=data.get("locks",[])
    for region in locks:
        if region==key or key in REGIONS.get(region,[]) or (region=="face" and FACE.any(
                func(k): return key in REGIONS[k])):
            return true
    return false

static func allows(data: Dictionary, previous: Dictionary, next: Dictionary) -> bool:
    if data.is_empty():
        return true
    for key in previous.keys()+next.keys():
        if previous.get(key)!=next.get(key) and frozen(data,key):
            return false
    return true

static func paint(actor) -> void:
    var data: Dictionary=actor.design
    var assets: Dictionary=data.get("assets",{})
    var art: Dictionary=data.get("art",{})
    for kind in actor.materials:
        var material: ShaderMaterial=actor.materials[kind]
        if kind=="anime-skin" or kind=="tide-brocade":
            var key:="face_sdf" if kind=="anime-skin" else "brocade"
            var file:="res://character/complexion/"+("anime-sdf" if key=="face_sdf" else "tide-brocade")+".res"
            if key in assets:
                file=path(assets[key])
            material.set_shader_parameter(key,load(file))
        if kind=="anime-hair":
            material.set_shader_parameter("tip_color",Color(art.tips) if "tips" in art else Color.TRANSPARENT)
            material.set_shader_parameter("sheen",.5+float(art.get("gloss",.5)))
        if kind=="anime-eye":
            material.set_shader_parameter("iris_pattern",float(art.get("iris",0.)))
            material.set_shader_parameter("catchlight",float(art.get("shine",.5)))

static func install(actor, data: Dictionary) -> bool:
    if not valid(data):
        return false
    var changes:={}
    for slot in PARTS:
        if slot not in actor.worn:
            continue
        var part: MeshInstance3D=actor.worn[slot]
        var file:=mesh_path(data,slot,part.name)
        if part.mesh.resource_path==file:
            continue
        var replacement:=load(file) as ArrayMesh
        if not replacement or replacement.resource_name!=part.name:
            return false
        changes[slot]=replacement
    actor.design=data.duplicate(true)
    for slot in changes:
        var part: MeshInstance3D=actor.worn[slot]
        part.mesh=changes[slot]
        for i in part.mesh.get_surface_count():
            part.set_surface_override_material(i,actor.material_for(part.mesh.surface_get_name(i)))
        actor.fit_piece(part)
    actor._update_fringe()
    paint(actor)
    return true

extends RefCounted
const Slots := preload("res://character/slots.gd")
const Describe := preload("res://agent/describe.gd")
const Recognise := preload("res://agent/recognise.gd")
const Design := preload("res://character/design.gd")

static func safe_label(label: String) -> bool:
    var valid := RegEx.create_from_string("^[a-z][a-z0-9-]{0,47}$")
    var reserved := RegEx.create_from_string("^(aux|con|prn|nul|com[0-9]|lpt[0-9])$")
    return valid.search(label)!=null and reserved.search(label)==null and not label.contains("\n")

static func from_file(path: String) -> Dictionary:
    if not path.is_absolute_path() or path.get_extension()!="json" or path.begins_with("//") or path.begins_with("\\\\"):
        return {}
    var file := FileAccess.open(path,FileAccess.READ)
    if file==null or file.get_length()>32768:
        return {}
    var data = JSON.parse_string(file.get_as_text())
    if not data is Dictionary or not data.get("outfit") is Dictionary or not data.get("dyes",{}) is Dictionary:
        return {}
    if not data.get("proportions",{}) is Dictionary:
        return {}
    var spec:={"outfit":Slots.complete(data.outfit),"dyes":data.get("dyes",{}),"input":"recipe","proportions":data.get("proportions",{})}
    if data.has("design"):
        if not Design.valid(data.design):
            return {}
        spec.design=data.design
    if data.has("identity_seed"):
        if typeof(data.identity_seed) not in [TYPE_INT,TYPE_FLOAT] or data.identity_seed!=int(data.identity_seed) or data.identity_seed<0 or data.identity_seed>2147483647:
            return {}
        spec.identity_seed=int(data.identity_seed)
    return spec

static func resolve(kind: String, value: String) -> Dictionary:
    var request := {}
    match kind:
        "--text": request = Describe.make(value)
        "--image": request = Recognise.make(value)
        "--recipe": request = from_file(value)
        "--preset": request = {"outfit":Slots.outfit(value),"dyes":Slots.palette(value),"input":"preset","proportions":Slots.profile(value)}
    if request.is_empty() or not Slots.valid(request.outfit):
        return {}
    return request

static func apply(actor, spec: Dictionary) -> bool:
    if not spec.get("outfit") is Dictionary or not Slots.valid(spec.outfit):
        return false
    var dyes = spec.get("dyes",{})
    var shape = spec.get("proportions",{})
    if not dyes is Dictionary or not shape is Dictionary:
        return false
    if not preload("res://character/stature.gd").compatible(shape) or Slots.fitted(spec.outfit,shape)!=spec.outfit:
        return false
    for id in spec.outfit.values():
        if id!="" and not ResourceLoader.exists(actor.ASSETS+id+".res"):
            return false
    var design=spec.get("design",{})
    if not Design.valid(design):
        return false
    var old_design: Dictionary=actor.design
    var previous: Dictionary = actor.proportions
    var old_outfit: Dictionary = actor.equipment()
    var old_dyes: Dictionary = actor.dyes
    # Replacing an entire recipe starts a new identity. Local edits still honour its locks.
    actor.design={}
    if not actor.fit(shape):
        actor.design=old_design
        return false
    if not actor.set_dyes(dyes) or not actor.dress(spec.outfit) or not Design.install(actor,design):
        actor.design={}
        actor.fit(previous)
        actor.dress(old_outfit)
        actor.set_dyes(old_dyes)
        Design.install(actor,old_design)
        return false
    return true

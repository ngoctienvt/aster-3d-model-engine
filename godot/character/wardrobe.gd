extends Node3D

const Slots = preload("res://character/slots.gd")
const Paint = preload("res://character/paint.gd")
const Stature = preload("res://character/stature.gd")
const STOOP := {"Spine":.105,"Chest":.091,"Neck":-.048,"Head":-.089}
const ASSETS = "res://character/parts/"
signal changed(slot: String, piece: String)

var rig: Skeleton3D
var player: AnimationPlayer
var materials := {}
var worn := {}
var dyes := {}
var proportions := {}
var _skin: Skin
var _sun := Vector3(-0.48,0.64,0.58)
var _blink := 0.0
var _elapsed := 0.0
var _follow := preload("res://character/dynamics.gd").new()

func _ready() -> void:
    process_priority=8
    rig = get_node("Rig")
    player = get_node("Motion")
    _skin = load(ASSETS+"bind.res")
    dyes = get_meta("dyes",{}).duplicate()
    proportions = get_meta("proportions",{}).duplicate()
    for item in rig.get_children():
        if item is MeshInstance3D and item.has_meta("slot"):
            worn[item.get_meta("slot")] = item
            for i in item.mesh.get_surface_count():
                var mat: ShaderMaterial = item.get_surface_override_material(i)
                materials[mat.resource_name] = mat
    fit(proportions)
    player.mixer_applied.connect(_adjust_pose)

# The built-in clips key these joints every frame. Offsets never accumulate.
func _adjust_pose() -> void:
    if not player.assigned_animation in ["Idle","Walk","Salute"]:
        return
    if not is_equal_approx(Stature.leg_ratio(proportions),1.):
        # Scale the animated hip drop just like the leg reach, keeping the stance foot planted.
        var hips := rig.find_bone("Hips")
        var position_in_rig := rig.get_bone_pose_position(hips)
        position_in_rig.y = lerpf(rig.get_bone_rest(hips).origin.y,position_in_rig.y,Stature.leg_ratio(proportions))
        rig.set_bone_pose_position(hips,position_in_rig)
    if Stature.age(proportions)=="elder":
        for key in STOOP:
            var index := rig.find_bone(key)
            var angle: float = STOOP[key]
            rig.set_bone_pose_rotation(index,Quaternion(Vector3.RIGHT,angle)*rig.get_bone_pose_rotation(index))

func _process(delta: float) -> void:
    if ("tail" in worn or "neck" in worn) and player.is_playing() and player.speed_scale!=0. and player.assigned_animation in ["Idle","Walk","Salute"]:
        _follow.sample(rig,worn,delta)
    _elapsed += delta
    var t := fmod(_elapsed,4.73)
    var close := 1.0 - smoothstep(.024,.111,absf(t-2.83))
    if close != _blink:
        blink(close)

func blink(amount: float) -> void:
    _blink = clampf(amount,0.,1.)
    if "head" in worn:
        var face: MeshInstance3D = worn.head
        face.set_blend_shape_value(face.find_blend_shape_by_name("Blink"),_blink)
        face.set_blend_shape_value(face.find_blend_shape_by_name("BlinkEyes"),_blink*proportions.get("Eyes",0.))

func material_for(label: String) -> ShaderMaterial:
    if label not in materials:
        var mat := Paint.make(label)
        mat.set_shader_parameter("sunshine",_sun)
        Paint.apply(mat,dyes)
        materials[label] = mat
    return materials[label]

func set_key_light(direction: Vector3) -> void:
    _sun = direction.normalized()
    for mat in materials.values():
        mat.set_shader_parameter("sunshine",_sun)

func set_dyes(values: Dictionary) -> bool:
    for key in values:
        if key not in Slots.DYES or not values[key] is String:
            return false
        if not Color.html_is_valid(values[key]) or values[key].trim_prefix("#").length()!=6:
            return false
    dyes = values.duplicate()
    for mat in materials.values():
        Paint.apply(mat,dyes)
    return true

func fit_piece(piece: MeshInstance3D) -> void:
    Stature.fit_piece(piece,proportions,worn)
    if piece==worn.get("head"):
        blink(_blink)

func fit(values: Dictionary) -> bool:
    if not Stature.compatible(values):
        return false
    var adjustment := Slots.fitted(equipment(),values)
    var previous := proportions
    proportions = values.duplicate()
    if adjustment!=equipment() and not dress(adjustment):
        proportions = previous
        return false
    Stature.apply(rig,proportions)
    for slot in worn:
        fit_piece(worn[slot])
    return true

func equipment() -> Dictionary:
    var result := {}
    for slot: String in Slots.OPTIONS:
        result[slot] = String(worn[slot].name) if slot in worn else ""
    return result

func equip(slot: String, piece: String) -> bool:
    if slot not in Slots.OPTIONS or piece not in Slots.choices(slot,proportions):
        return false
    if equipment()[slot] == piece:
        return true
    var item: MeshInstance3D
    if piece != "":
        var mesh := load(ASSETS+piece+".res") as ArrayMesh
        if mesh == null:
            return false
        item = MeshInstance3D.new()
        item.name = piece
        item.mesh = mesh
        item.skin = _skin
        item.skeleton = NodePath("..")
        item.set_meta("slot",slot)
        for i in mesh.get_surface_count():
            item.set_surface_override_material(i,material_for(mesh.surface_get_name(i)))
    if slot in worn:
        var previous: MeshInstance3D = worn[slot]
        worn.erase(slot)
        previous.free()
    if item:
        rig.add_child(item)
        item.owner = self
        worn[slot] = item
        fit_piece(item)
    if slot=="back" and "hair" in worn:
        fit_piece(worn.hair)
    if slot=="hair" and "back" in worn:
        fit_piece(worn.back)
    if slot in ["weapon","offhand"]:
        for hand in ["body","arms"]:
            if hand in worn:
                fit_piece(worn[hand])
    if slot in ["tail","neck"]:
        _follow.discard()
    changed.emit(slot,piece)
    return true

func dress(outfit: Dictionary) -> bool:
    if not Slots.valid(outfit) or Slots.fitted(outfit,proportions)!=outfit:
        return false
    for id in outfit.values():
        if id != "" and not ResourceLoader.exists(ASSETS+id+".res"):
            return false
    for slot: String in outfit:
        if not equip(slot,outfit[slot]):
            return false
    return true

func play_clip(clip: String) -> bool:
    if not player.has_animation(clip):
        return false
    player.play(clip,.21)
    return true

extends Node3D

const Slots = preload("res://character/slots.gd")
const AnimeLight = preload("res://character/anime-light.gd")
const Paint = preload("res://character/paint.gd")
const Stature = preload("res://character/stature.gd")
const Humanoid = preload("res://character/humanoid.gd")
const Design = preload("res://character/design.gd")
var design := {}
const STOOP := {"Spine":.105,"Chest":.091,"Neck":-.048,"Head":-.089}
const ASSETS = "res://character/parts/"
signal changed(slot: String, piece: String)

var rig: Skeleton3D
var player: AnimationPlayer
const Actions = preload("res://character/actions.gd")
var contacts := preload("res://character/contacts.gd").new()
signal motion_event(clip: String, event: String)
var prop := preload("res://character/prop-contact.gd").new()
var _blend := preload("res://character/pose-blend.gd").new()
var _last_clip := ""
var _last_time := -1.
var materials := {}
var worn := {}
var dyes := {}
var proportions := {}
var _skin: Skin
var _sun := AnimeLight.DEFAULT
var _manual_key := false
var _tilt := 0.
var _anime_pose := Vector4.ZERO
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
    if has_meta("design") and not Design.install(self,get_meta("design")):
        push_error("Missing or invalid character design")
    player.mixer_applied.connect(_adjust_pose)
    rig.skeleton_updated.connect(_update_face_axes)
    _update_face_axes()
    _update_fringe()
    _sync_anime_light()

func _update_fringe() -> void:
    var hooded: bool = "jewels" in worn and worn.jewels.mesh.has_meta("hood")
    for kind in Slots.ANIME+["anime-hair"]:
        if kind in materials:
            materials[kind].set_shader_parameter("hooded",hooded)
    if "anime-hair" in materials:
        var edge: ShaderMaterial = materials["anime-hair"].next_pass
        if edge:
            edge.set_shader_parameter("width_px",.44 if hooded else .86)
    if not "anime-skin" in materials:
        return
    var mask: Texture2D
    if "hair" in worn and worn.hair.mesh.has_meta("bang_sdf"):
        mask = worn.hair.mesh.get_meta("bang_sdf")
    for label in ["anime-skin","anime-eye"]:
        materials[label].set_shader_parameter("bang_sdf",mask)

func _update_face_axes() -> void:
    if not "head" in worn or worn.head.name!=&"anime":
        return
    var axes := AnimeLight.head_axes(rig)
    for key in ["anime-skin","anime-eye"]:
        materials[key].set_shader_parameter("head_axes",axes)

# The built-in clips key these joints every frame. Offsets never accumulate.
func _adjust_pose() -> void:
    var key := String(player.assigned_animation)
    if key.is_empty() or not player.has_animation(key):
        return
    if not is_equal_approx(Stature.leg_ratio(proportions),1.):
        # Scale the animated hip drop just like the leg reach, keeping the stance foot planted.
        var hips := rig.find_bone("Hips")
        var position_in_rig := rig.get_bone_pose_position(hips)
        position_in_rig.y = lerpf(rig.get_bone_rest(hips).origin.y,position_in_rig.y,Stature.leg_ratio(proportions))
        rig.set_bone_pose_position(hips,position_in_rig)
    if Stature.age(proportions)=="elder":
        for joint in STOOP:
            var index := rig.find_bone(joint)
            var angle: float = STOOP[joint]
            rig.set_bone_pose_rotation(index,Quaternion(Vector3.RIGHT,angle)*rig.get_bone_pose_rotation(index))

    var phase := player.current_animation_position/player.current_animation_length
    if key not in ["Idle","Walk","Salute"]:
        contacts.solve(rig,worn,key,phase)
        if key in Actions.FREE:
            _follow.clear_floor(rig,worn)
    var clip:=player.get_animation(key)
    Humanoid.fill_fingers(rig,clip,key,phase)
    Humanoid.solve_toes(rig,clip,key,phase)
    var weight:=_blend.apply(rig,player,contacts,worn)
    if key=="StaffGuard" or _last_clip=="StaffGuard" or _blend.grip>0.:
        var grip: bool = key=="StaffGuard" and "weapon" in worn and worn.weapon.name in ["staff","halberd"]
        for slot in ["body","arms"]:
            if slot in worn and not "offhand" in worn:
                var part: MeshInstance3D=worn[slot]
                var blend := part.find_blend_shape_by_name("GripL")
                if blend>=0:
                    part.set_blend_shape_value(blend,lerpf(_blend.grip,1. if grip else 0.,weight))
    if prop.active:
        prop.sample(self,key,phase)
    Humanoid.apply_grips(rig,worn.get("body"))
    Humanoid.solve_twist(rig)
    if key!=_last_clip or phase<_last_time:
        _last_time=-1.
    if player.is_playing() and player.speed_scale>0.:
        var events: Dictionary=Actions.EVENTS.get(key,{})
        for event in events:
            if weight<.8 and event.begins_with("step_"):
                continue
            for t in events[event]:
                if _last_time<t and phase>=t:
                    motion_event.emit(key,event)
    _last_time=phase
    _last_clip=key

func _exit_tree() -> void:
    if prop.active:
        prop.cancel(self)

func _process(delta: float) -> void:
    if ("tail" in worn or "neck" in worn) and player.is_playing() and player.speed_scale!=0.:
        _follow.sample(rig,worn,delta)
        if player.assigned_animation in Actions.FREE:
            _follow.clear_floor(rig,worn)
    _elapsed += delta
    var t := fmod(_elapsed,4.73)
    var close := 1.0 - smoothstep(.024,.111,absf(t-2.83))
    if close != _blink:
        blink(close)

func blink(amount: float) -> void:
    _blink = clampf(amount,0.,1.)
    if "head" in worn:
        var face: MeshInstance3D = worn.head
        if face.name==&"anime":
            _anime_eyes(face)
            return
        face.set_blend_shape_value(face.find_blend_shape_by_name("Blink"),_blink)
        face.set_blend_shape_value(face.find_blend_shape_by_name("BlinkEyes"),_blink*proportions.get("Eyes",0.))
        if face.name==&"ink-head" and "ink-face" in materials:
            materials["ink-face"].set_shader_parameter("blink",_blink)

func _anime_eyes(face: MeshInstance3D) -> void:
    var joy := _anime_pose.z
    var left := maxf(_blink,_anime_pose.x)*(1.-joy)
    var right := maxf(_blink,_anime_pose.y)*(1.-joy)
    var wide := _anime_pose.w*(1.-maxf(left,right))*(1.-joy)
    var tilt := clampf(float(proportions.get("EyeTilt",0.))+_tilt*(1.-maxf(left,right))*(1.-joy),-1.,1.)
    materials["anime-eye"].set_shader_parameter("iris_scale",1.+.24*float(proportions.get("IrisSize",0.)))
    var almond := float(proportions.get("Almond",0.))
    var scale_y := float(proportions.get("Eyes",0.))+wide*.31/.34-tilt*.23/.34-almond*.18/.34
    materials["anime-eye"].set_shader_parameter("aperture",1.+scale_y*.34)
    materials["anime-eye"].set_shader_parameter("closure",Vector2(joy+left,joy+right))
    var common := minf(left,right)
    var weights := {"Blink":common,"BlinkLeft":left-common,"BlinkRight":right-common,
        "Wide":wide,"Tilt":tilt,"Joy":joy,"ScaleLeft":scale_y*(joy+left),"ScaleRight":scale_y*(joy+right)}
    for key in weights:
        face.set_blend_shape_value(face.find_blend_shape_by_name(key),weights[key])

# Mix user controls without accumulating offsets on the stored facial identity.
func mix_expression(values: Dictionary, gaze: Vector2 = Vector2.ZERO) -> bool:
    if not "head" in worn or worn.head.name!=&"anime" or not gaze.is_finite() or gaze.length()>1.:
        return false
    var weights := {"Smile":0.,"Happy":0.,"Sad":0.,"Angry":0.,"Surprised":0.,
        "BlinkLeft":0.,"BlinkRight":0.,"JoyfulEyes":0.,"MouthOpen":0.}
    for key in values:
        if key not in weights or typeof(values[key]) not in [TYPE_INT,TYPE_FLOAT]:
            return false
        if not is_finite(values[key]) or values[key]<0. or values[key]>1.:
            return false
        weights[key] = float(values[key])
    var smile := clampf(weights.Smile+weights.Happy-weights.Sad-.54*weights.Angry,-1.,1.)
    var brow := clampf(weights.Angry-weights.Sad-.38*weights.Happy,-1.,1.)
    if not set_expression(smile,brow,gaze):
        return false
    var face: MeshInstance3D = worn.head
    var opening := maxf(weights.MouthOpen,maxf(.43*weights.Happy,.82*weights.Surprised))
    face.set_blend_shape_value(face.find_blend_shape_by_name("Open"),opening)
    materials["anime-mouth"].set_shader_parameter("opening",opening)
    _tilt = weights.Angry-.68*weights.Sad
    _anime_pose = Vector4(weights.BlinkLeft,weights.BlinkRight,weights.JoyfulEyes,weights.Surprised)
    _anime_eyes(face)
    return true

func set_expression(smile: float, brows: float, gaze: Vector2 = Vector2.ZERO) -> bool:
    if not "head" in worn or worn.head.name not in [&"lian",&"anime"] or not gaze.is_finite():
        return false
    if not is_finite(smile) or not is_finite(brows) or maxf(absf(smile),absf(brows))>1. or gaze.length()>1.:
        return false
    var face: MeshInstance3D = worn.head
    for key in ["Smile","Brows"]:
        var amount := smile if key=="Smile" else brows
        var base := float(proportions.get(key,0.))
        face.set_blend_shape_value(face.find_blend_shape_by_name(key),clampf(base+amount,-1.,1.))
    materials["anime-eye" if face.name==&"anime" else "cornea"].set_shader_parameter("gaze",gaze)
    return true

func material_for(label: String) -> ShaderMaterial:
    if label not in materials:
        var mat := Paint.make(label)
        mat.set_shader_parameter("sunshine",_sun)
        if mat.shader==Paint.PAINT and "head" in worn and worn.head.name==&"anime":
            mat.set_shader_parameter("anime_style",true)
        Paint.apply(mat,dyes)
        materials[label] = mat
    return materials[label]

func _match_complexion() -> void:
    if not "body" in worn:
        return
    var body: MeshInstance3D = worn.body
    var label := "skin"
    if "head" in worn and worn.head.name==&"lian":
        label = "auricle"
    elif "head" in worn and worn.head.name==&"xian":
        label = "chibi-skin"
    elif "head" in worn and worn.head.name==&"ink-head":
        label = "ink-skin"
    for i in body.mesh.get_surface_count():
        if body.mesh.surface_get_name(i)=="skin":
            body.set_surface_override_material(i,material_for(label))

func _sync_anime_light() -> void:
    var tracker := get_node_or_null("AnimeLight") as AnimeLight
    var anime_head: bool = "head" in worn and worn.head.name==&"anime"
    var anime_hair: bool = "hair" in worn and String(worn.hair.name).begins_with("anime-")
    for mat: ShaderMaterial in materials.values():
        if mat.shader==Paint.PAINT:
            mat.set_shader_parameter("anime_style",anime_head)
    if not anime_head and not anime_hair:
        if tracker:
            tracker.free()
            if not _manual_key:
                _apply_key_direction(AnimeLight.DEFAULT)
        return
    if not tracker:
        tracker = AnimeLight.new()
        tracker.name = "AnimeLight"
        add_child(tracker)
        tracker.owner=self
    tracker.set_process(not _manual_key)
    if not _manual_key:
        tracker.refresh()

func _apply_key_direction(direction: Vector3) -> void:
    _sun=direction
    for mat in materials.values():
        mat.set_shader_parameter("sunshine",_sun)

func set_key_light(direction: Vector3) -> void:
    if not direction.is_finite() or direction.is_zero_approx():
        return
    _manual_key=true
    var tracker := get_node_or_null("AnimeLight") as AnimeLight
    if tracker:
        tracker.set_process(false)
    _apply_key_direction(direction.normalized())

func follow_key_light(source: DirectionalLight3D = null) -> bool:
    var tracker := get_node_or_null("AnimeLight") as AnimeLight
    if not tracker or (source and (not source.is_inside_tree() or source.get_world_3d()!=get_world_3d())):
        return false
    _manual_key=false
    tracker.source=source
    tracker.set_process(true)
    tracker.refresh()
    return true

func set_dyes(values: Dictionary) -> bool:
    if not Design.allows(design,dyes,values):
        return false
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
        if piece.name==&"anime":
            for label in Slots.ANIME:
                materials[label].set_shader_parameter("almond",float(proportions.get("Almond",0.)))
            mix_expression({})
            _update_face_axes()
        if piece.name==&"lian":
            set_expression(0.,0.)

func fit(values: Dictionary) -> bool:
    if not Stature.compatible(values) or not Design.allows(design,proportions,values):
        return false
    prop.cancel(self)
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
    if Design.frozen(design,slot):
        return false
    if slot=="offhand":
        prop.cancel(self)
    var item: MeshInstance3D
    if piece != "":
        var mesh := load(Design.mesh_path(design,slot,piece)) as ArrayMesh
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
    if slot in ["hair","head","jewels"]:
        _update_fringe()
    if slot in ["hair","head"]:
        _sync_anime_light()
    if slot in ["body","head"]:
        _match_complexion()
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
    if not design.is_empty():
        Design.paint(self)
    changed.emit(slot,piece)
    return true

func dress(outfit: Dictionary) -> bool:
    if not Slots.valid(outfit) or Slots.fitted(outfit,proportions)!=outfit or not Design.allows(design,equipment(),outfit):
        return false
    for id in outfit.values():
        if id != "" and not ResourceLoader.exists(ASSETS+id+".res"):
            return false
    for slot: String in outfit:
        if not equip(slot,outfit[slot]):
            return false
    return true

# Distance between the two heel strikes, including the yaw of the hips.
func walk_speed() -> float:
    return movement_speed("Walk")

func movement_speed(clip: String) -> float:
    return contacts.Footwork.speed(clip,rig,proportions,player)

# Ready-to-use Godot SkeletonProfileHumanoid BoneMap for external animation retargeting.
func humanoid_bone_map() -> BoneMap:
    return Humanoid.bone_map()

# World-space grip for props owned by the game. +Y follows the handle.
func grip_transform(left: bool) -> Transform3D:
    var hand := rig.find_bone("WristL" if left else "WristR")
    var wrist := rig.global_transform*rig.get_bone_global_pose(hand)
    var axis := contacts.PALM if left else contacts.BLADE
    if not left and "weapon" in worn and worn.weapon.name in ["staff","halberd","bow"]:
        axis=contacts.SHAFT
    return wrist*Transform3D(Basis(Quaternion(Vector3.UP,axis.normalized())),contacts.LEFT if left else contacts.RIGHT)

func begin_prop(item: Node3D,rim_height: float) -> bool:
    if not player.has_animation("PickUp") or not prop.start(self,item,rim_height):
        return false
    return play_clip("PickUp")

func play_clip(clip: String) -> bool:
    if clip.is_empty() or not player.has_animation(clip):
        return false
    if prop.active and clip not in prop.KEYS:
        prop.cancel(self)
    _blend.begin(rig,player.get_animation(clip),clip,worn.get("body"),player.assigned_animation)
    if player.assigned_animation==clip:
        player.stop(true)
    _last_time=-1.
    player.play(clip,0.)
    return true

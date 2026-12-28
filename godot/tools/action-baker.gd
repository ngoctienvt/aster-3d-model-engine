extends RefCounted
const Actions = preload("res://character/actions.gd")

static func load_data(path: String) -> Dictionary:
    var bytes := FileAccess.get_file_as_bytes(ProjectSettings.globalize_path(path).simplify_path())
    var data = JSON.parse_string(bytes.decompress_dynamic(64000000,FileAccess.COMPRESSION_GZIP).get_string_from_utf8())
    return data if data is Dictionary else {}

static func valid(data: Variant) -> bool:
    if not data is Dictionary or not data.get("tracks") is Dictionary or not data.get("length") is float:
        return false
    var tracks: Dictionary=data.tracks
    if not tracks.get("offset") is Array or not data.length>0. or data.length>120.:
        return false
    var count: int=tracks.offset.size()
    var expected := ["offset","Hips","Spine","Chest","Neck","Head"]
    var optional := []
    for part in ["Clavicle","Arm","Elbow","Wrist","Thigh","Knee","Foot"]:
        expected.append(part+"L")
        expected.append(part+"R")
    for side in ["L","R"]:
        optional.append("Toe"+side)
        for finger in ["Thumb","Index","Middle","Ring","Little"]:
            for k in [1,2,3]:
                optional.append(finger+str(k)+side)
    if count<2 or count>3600 or tracks.size()<expected.size():
        return false
    for bone in expected:
        if not tracks.has(bone):
            return false
    for bone: String in tracks:
        if bone not in expected and bone not in optional:
            return false
        if not tracks.get(bone) is Array or tracks[bone].size()!=count:
            return false
        for row in tracks[bone]:
            if not row is Array or row.size()!=(3 if bone=="offset" else 4):
                return false
            var norm := 0.
            for x in row:
                if not x is float or not is_finite(x) or absf(x)>26.:
                    return false
                norm+=x*x
            if bone!="offset" and absf(norm-1.)>.001:
                return false
    return true

static func build(src: String, data: Dictionary, official: bool) -> Animation:
    var clip := Animation.new()
    var key: String = Actions.NAMES.get(src,src) if official else src
    clip.resource_name = key
    clip.set_meta("source","Quaternius/"+src if official else "Local/"+src)
    clip.length = data.length
    var loop := src.ends_with("_Loop") or key=="Guard"
    if loop:
        clip.loop_mode=Animation.LOOP_LINEAR
    var tracks: Dictionary = data.tracks
    var count: int = tracks.offset.size()
    for bone: String in tracks:
        var position := bone=="offset"
        var i := clip.add_track(Animation.TYPE_POSITION_3D if position else Animation.TYPE_ROTATION_3D)
        clip.track_set_path(i,NodePath("Rig:"+("Hips" if position else bone)))
        var values: Array = tracks[bone]
        for j in count:
            var t := j/float(count-1)
            var fade := smoothstep(.83,1.,t) if key=="Guard" else float(loop and j==count-1)
            var locked := key in Actions.PLANTED and (position or bone=="Hips" or bone.begins_with("Thigh") or bone.begins_with("Knee") or bone.begins_with("Foot"))
            var v: Array = values[0 if locked else j]
            var a: Array = values[0]
            if position:
                var p := Vector3(v[0],v[1],v[2]).lerp(Vector3(a[0],a[1],a[2]),fade)
                clip.position_track_insert_key(i,clip.length*t,p)
            else:
                var q := Quaternion(v[0],v[1],v[2],v[3]).normalized()
                if fade>0:
                    q=q.slerp(Quaternion(a[0],a[1],a[2],a[3]).normalized(),fade)
                clip.rotation_track_insert_key(i,clip.length*t,q)
    # Dynamics applies a delta after each mix. Reset all accessory chains before the next solve.
    var extras := ["Mane","Ends","HemL","HemR","TailL","TailR","PendantL","PendantR"]
    for j in 9:
        extras.append("Brush"+str(j))
        if j<7:
            extras.append("Silk"+str(j))
    for bone in extras:
        var idx := clip.add_track(Animation.TYPE_ROTATION_3D)
        clip.track_set_path(idx,NodePath("Rig:"+bone))
        clip.rotation_track_insert_key(idx,0.,Quaternion.IDENTITY)
    return clip

static func combine(lib: AnimationLibrary, key: String, legs: String, upper: String, reverse:=false) -> void:
    var base := lib.get_animation(legs)
    var top := lib.get_animation(upper)
    var clip := Animation.new()
    clip.resource_name=key
    clip.length=top.length if reverse or top.loop_mode==Animation.LOOP_NONE else base.length
    clip.loop_mode=top.loop_mode
    clip.set_meta("source",legs+" + "+upper)
    var count := ceili(clip.length*48)
    for i in base.get_track_count():
        var path := base.track_get_path(i)
        var bone := String(path.get_subname(0))
        var kind := base.track_get_type(i)
        var k := top.find_track(path,kind)
        var use_top := k>=0 and (reverse or not (bone=="Hips" or bone.begins_with("Thigh") or bone.begins_with("Knee") or bone.begins_with("Foot")))
        var from := top if use_top else base
        var track := k if use_top else i
        var idx := clip.add_track(kind)
        clip.track_set_path(idx,path)
        for j in count+1:
            var t := j/float(count)
            var sample := t*from.length
            if reverse:
                sample=from.length-sample
            elif not clip.loop_mode and from.loop_mode:
                sample=fmod(t*clip.length,from.length)
            if kind==Animation.TYPE_ROTATION_3D:
                clip.rotation_track_insert_key(idx,t*clip.length,from.rotation_track_interpolate(track,sample))
            else:
                clip.position_track_insert_key(idx,t*clip.length,from.position_track_interpolate(track,sample))
    lib.add_animation(key,clip)

static func append(lib: AnimationLibrary) -> void:
    var data := load_data("res://../forge/actions.json.gz")
    for src in data:
        var clip := build(src,data[src],true)
        preload("res://tools/motion-refine.gd").refine(clip)
        lib.add_animation(clip.resource_name,clip)
    if not lib.has_animation("Guard"):
        return
    for key in ["Guard","Charge","Cast","Idle_Shield_Loop","Idle_Torch_Loop","Idle_Lantern_Loop","Idle_Talking_Loop"]:
        combine(lib,"Walk"+key.trim_prefix("Idle_").trim_suffix("_Loop"),"Walk",key)
    combine(lib,"SetDown","PickUp","PickUp",true)
    combine(lib,"StaffGuard","Guard","Charge")
    preload("res://tools/gestures.gd").append(lib)

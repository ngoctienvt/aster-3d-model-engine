extends RefCounted
# Godot SkeletonProfileHumanoid bridge, arm twist distribution, toe roll and anime finger poses.

const FINGERS := ["Index", "Middle", "Ring", "Little"]
const PROFILE_MAP := {
    "Root": "Root", "Hips": "Hips", "Spine": "Spine", "Chest": "Chest",
    "Neck": "Neck", "Head": "Head",
    "LeftShoulder": "ClavicleL", "LeftUpperArm": "ArmL", "LeftLowerArm": "ElbowL", "LeftHand": "WristL",
    "LeftUpperLeg": "ThighL", "LeftLowerLeg": "KneeL", "LeftFoot": "FootL", "LeftToes": "ToeL",
    "RightShoulder": "ClavicleR", "RightUpperArm": "ArmR", "RightLowerArm": "ElbowR", "RightHand": "WristR",
    "RightUpperLeg": "ThighR", "RightLowerLeg": "KneeR", "RightFoot": "FootR", "RightToes": "ToeR",
    "LeftThumbMetacarpal": "Thumb1L", "LeftThumbProximal": "Thumb2L", "LeftThumbDistal": "Thumb3L",
    "RightThumbMetacarpal": "Thumb1R", "RightThumbProximal": "Thumb2R", "RightThumbDistal": "Thumb3R",
    "LeftIndexProximal": "Index1L", "LeftIndexIntermediate": "Index2L", "LeftIndexDistal": "Index3L",
    "LeftMiddleProximal": "Middle1L", "LeftMiddleIntermediate": "Middle2L", "LeftMiddleDistal": "Middle3L",
    "LeftRingProximal": "Ring1L", "LeftRingIntermediate": "Ring2L", "LeftRingDistal": "Ring3L",
    "LeftLittleProximal": "Little1L", "LeftLittleIntermediate": "Little2L", "LeftLittleDistal": "Little3L",
    "RightIndexProximal": "Index1R", "RightIndexIntermediate": "Index2R", "RightIndexDistal": "Index3R",
    "RightMiddleProximal": "Middle1R", "RightMiddleIntermediate": "Middle2R", "RightMiddleDistal": "Middle3R",
    "RightRingProximal": "Ring1R", "RightRingIntermediate": "Ring2R", "RightRingDistal": "Ring3R",
    "RightLittleProximal": "Little1R", "RightLittleIntermediate": "Little2R", "RightLittleDistal": "Little3R",
}

const THUMB_AXIS := Vector3(0.0, 0.55, 0.835)

static func bone_map() -> BoneMap:
    var map := BoneMap.new()
    map.profile = SkeletonProfileHumanoid.new()
    for target: String in PROFILE_MAP:
        map.set_skeleton_bone_name(target, PROFILE_MAP[target])
    return map

static func _twist_around(q: Quaternion, axis: Vector3) -> Quaternion:
    var n := axis.normalized()
    var proj := n * Vector3(q.x, q.y, q.z).dot(n)
    var t := Quaternion(proj.x, proj.y, proj.z, q.w)
    if t.length_squared() < 1e-8:
        return Quaternion.IDENTITY
    t = t.normalized()
    if t.w < 0.0:
        t = -t
    return t

static func solve_twist(rig: Skeleton3D) -> void:
    for side in ["L", "R"]:
        var forearm := rig.find_bone("ForearmTwist" + side)
        var upper := rig.find_bone("UpperArmTwist" + side)
        if forearm < 0 or upper < 0:
            return
        var wrist := rig.find_bone("Wrist" + side)
        var elbow := rig.find_bone("Elbow" + side)
        var arm := rig.find_bone("Arm" + side)
        if wrist < 0 or elbow < 0 or arm < 0:
            continue
        var wrist_axis := rig.get_bone_rest(wrist).origin
        if wrist_axis.length_squared() > 1e-6:
            var wt := _twist_around(rig.get_bone_pose_rotation(wrist), wrist_axis)
            rig.set_bone_pose_rotation(forearm, Quaternion.IDENTITY.slerp(wt, 0.52))
        var arm_axis := rig.get_bone_rest(elbow).origin
        if arm_axis.length_squared() > 1e-6:
            var at := _twist_around(rig.get_bone_pose_rotation(arm), arm_axis)
            rig.set_bone_pose_rotation(upper, Quaternion.IDENTITY.slerp(at.inverse(), 0.34))

static func _has_track(anim: Animation, bone: String) -> bool:
    if not anim:
        return false
    var id := anim.find_track(NodePath("Rig:" + bone), Animation.TYPE_ROTATION_3D)
    return id >= 0 and anim.track_is_enabled(id) and anim.track_get_key_count(id)>0

static func _fill(rig: Skeleton3D, anim: Animation, bone: String, pose: Quaternion) -> void:
    var idx := rig.find_bone(bone)
    if idx >= 0 and not _has_track(anim,bone):
        rig.set_bone_pose_rotation(idx,pose)

# The morph already closes the whole hand. Sample its actual value after prop IK
# so the fingers open gradually on release and the opposite hand is unaffected.
static func apply_grips(rig: Skeleton3D, body: MeshInstance3D) -> void:
    if not body:
        return
    for side in ["L","R"]:
        var shape := body.find_blend_shape_by_name("Grip"+side)
        var amount := clampf(body.get_blend_shape_value(shape),0.,1.) if shape>=0 else 0.
        if amount<=0.:
            continue
        for prefix in ["Thumb","Index","Middle","Ring","Little"]:
            for k in [1,2,3]:
                var idx:=rig.find_bone(prefix+str(k)+side)
                if idx>=0:
                    var q:=rig.get_bone_pose_rotation(idx)
                    rig.set_bone_pose_rotation(idx,q.slerp(Quaternion.IDENTITY,amount).normalized())

static func _finger_preset(key: String) -> Dictionary:
    if key == "Salute":
        return {"p": [0.04, 0.06, 0.08, 0.10], "m": [0.04, 0.06, 0.08, 0.10], "d": [0.03, 0.04, 0.05, 0.06],
                "splay": [-0.04, -0.01, 0.02, 0.05], "thumb": [0.10, 0.10, 0.06]}
    if key in ["Cast", "Charge", "Focus", "WalkCast", "WalkCharge"]:
        return {"p": [0.06, 0.24, 0.34, 0.14], "m": [0.10, 0.30, 0.42, 0.18], "d": [0.06, 0.18, 0.26, 0.12],
                "splay": [-0.11, -0.03, 0.04, 0.13], "thumb": [0.14, 0.16, 0.08]}
    if key in ["Guard", "Block", "Dodge", "Punch_Jab", "Punch_Cross", "Melee_Hook", "Melee_Hook_Rec"]:
        return {"p": [0.82, 0.92, 0.98, 1.02], "m": [0.92, 0.98, 1.02, 1.04], "d": [0.58, 0.64, 0.68, 0.70],
                "splay": [0.0, 0.0, 0.0, 0.0], "thumb": [0.44, 0.48, 0.34]}
    if key in ["Run", "Jog", "Dash", "Jump_Start", "Jump_Loop", "Jump_Land", "Fall"]:
        return {"p": [0.46, 0.56, 0.66, 0.74], "m": [0.54, 0.64, 0.72, 0.78], "d": [0.34, 0.40, 0.46, 0.50],
                "splay": [-0.02, 0.0, 0.02, 0.04], "thumb": [0.28, 0.32, 0.22]}
    # Default graceful anime relaxed curl (Idle, Walk, Talk, etc.).
    return {"p": [0.14, 0.26, 0.40, 0.54], "m": [0.20, 0.34, 0.48, 0.60], "d": [0.12, 0.22, 0.32, 0.40],
            "splay": [-0.07, -0.02, 0.03, 0.09], "thumb": [0.18, 0.22, 0.14]}

static func fill_fingers(rig: Skeleton3D, anim: Animation, key: String, phase: float) -> void:
    var preset := _finger_preset(key)
    var breath := 0.03 * sin(TAU * phase)
    for side in ["L","R"]:
        var s := 1. if side=="L" else -1.
        var thumb: Array = preset.thumb
        for k in 3:
            _fill(rig,anim,"Thumb"+str(k+1)+side,Quaternion(THUMB_AXIS.normalized(),-(float(thumb[k])+breath*.5)*s))
        for i in 4:
            var fname: String = FINGERS[i]
            var c1 := float(preset.p[i]) + breath
            var c2 := float(preset.m[i]) + breath * 1.1
            var c3 := float(preset.d[i]) + breath * 0.7
            var splay := float(preset.splay[i])
            _fill(rig,anim,fname+"1"+side,Quaternion(Vector3.RIGHT,splay)*Quaternion(Vector3.BACK,-c1*s))
            _fill(rig,anim,fname+"2"+side,Quaternion(Vector3.BACK,-c2*s))
            _fill(rig,anim,fname+"3"+side,Quaternion(Vector3.BACK,-c3*s))

static func solve_toes(rig: Skeleton3D, anim: Animation, key: String, phase: float) -> void:
    var moving := key in ["Walk", "Run", "Jog", "WalkGuard", "WalkCast", "WalkCharge"]
    for i in 2:
        var side := "L" if i == 0 else "R"
        var tid := rig.find_bone("Toe" + side)
        if tid < 0 or _has_track(anim,"Toe"+side):
            continue
        if not moving:
            rig.set_bone_pose_rotation(tid, Quaternion.IDENTITY)
            continue
        # Gentle upward toe dorsiflexion during swing/push-off only; stays flat on stance.
        var f := fposmod(phase + (0.0 if i == 0 else 0.5), 1.0)
        var push := smoothstep(0.42, 0.56, f) * (1.0 - smoothstep(0.64, 0.82, f))
        var max_bend := 0.28 if key in ["Run", "Jog"] else 0.18
        rig.set_bone_pose_rotation(tid, Quaternion(Vector3.RIGHT, -push * max_bend))

static func solve_fingers(rig: Skeleton3D, worn: Dictionary, anim: Animation, key: String, phase: float, _prop_active: bool) -> void:
    fill_fingers(rig,anim,key,phase)
    apply_grips(rig,worn.get("body"))

static func apply(rig: Skeleton3D, worn: Dictionary, player: AnimationPlayer, key: String, phase: float, prop_active: bool) -> void:
    if rig:
        var anim: Animation = player.get_animation(key) if player and player.has_animation(key) else null
        solve_twist(rig)
        solve_fingers(rig,worn,anim,key,phase,prop_active)
        solve_toes(rig,anim,key,phase)

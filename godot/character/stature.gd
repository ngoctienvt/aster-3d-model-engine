extends RefCounted
const MIN_CM := 60.
const MAX_CM := 225.
const FACE_FIELDS := ["Bridge","Sockets","Spacing","Mouth","Chin","Brows","Smile"]
const ANIME_FIELDS := ["EyeTilt","IrisSize","Taper","Almond"]
const KEYS := ["Frame","Cheeks","Build","Waist","Eyes","Jaw","Junior","Elder","Height","Cranium","Legs","NeckLength","NeckWidth"]+FACE_FIELDS+ANIME_FIELDS
const AGES := ["adult","child","elder"]

static func age(profile: Dictionary) -> String:
    if profile.get("Junior",0.)>.5:
        return "child"
    return "elder" if profile.get("Elder",0.)>.5 else "adult"

static func compatible(values: Dictionary) -> bool:
    for key in values:
        if key not in KEYS or typeof(values[key]) not in [TYPE_INT,TYPE_FLOAT]:
            return false
        var v := float(values[key])
        if not is_finite(v):
            return false
        if key=="Height":
            if v<MIN_CM or v>MAX_CM:
                return false
        elif key=="Almond" and v<0.:
            return false
        elif key in ["Junior","Elder"]:
            if v not in [0.,1.]:
                return false
        elif absf(v)>1.:
            return false
    return values.get("Junior",0.)+values.get("Elder",0.)<=1.

static func height(p: Dictionary) -> float:
    var defaults := {"child":127.,"adult":173.3,"elder":158.}
    return float(p.get("Height",defaults[age(p)]))

static func head_ratio(p: Dictionary) -> float:
    var scale := 1.+.39*float(p.get("Cranium",0.))
    if age(p)=="child":
        return lerpf(1.78,1.18,clampf((height(p)-MIN_CM)/100.,0.,1.))*scale
    return (1.027 if age(p)=="elder" else 1.)*scale

static func leg_ratio(p: Dictionary) -> float:
    var scale := 1.+.18*float(p.get("Legs",0.))
    if age(p)=="child":
        return lerpf(.694,.963,clampf((height(p)-MIN_CM)/100.,0.,1.))*scale
    return scale

static func bone(rig: Skeleton3D,key: String, scale: Vector3) -> void:
    rig.set_bone_pose_scale(rig.find_bone(key),scale)

static func apply(rig: Skeleton3D,p: Dictionary) -> void:
    var leg := leg_ratio(p)
    var head := head_ratio(p)
    var arm := lerpf(leg,1.,.24)
    # Shorten the bone offsets, preserving the transverse scale of hanging locks and veils.
    var neck := .037*float(p.get("NeckLength",0.))
    var height_factor := 1.51+neck+.223*head-.81*(1.-leg)
    # Apply uniform world scale to the skeleton, never the character's navigation root.
    rig.scale = Vector3.ONE*(height(p)*.01/height_factor)
    for joint in ["Neck","Head"]:
        var idx := rig.find_bone(joint)
        var offset := neck*(.32 if joint=="Neck" else .68)
        rig.set_bone_pose_position(idx,rig.get_bone_rest(idx).origin+Vector3.UP*offset)
    bone(rig,"Head",Vector3.ONE*head)
    bone(rig,"Mane",Vector3.ONE/pow(head,.77))
    for side in ["L","R"]:
        bone(rig,"Thigh"+side,Vector3.ONE*leg)
        bone(rig,"Foot"+side,Vector3.ONE/leg)
        bone(rig,"Arm"+side,Vector3.ONE*arm)
        bone(rig,"Wrist"+side,Vector3.ONE/arm)
    rig.position.y = -.81*(1.-leg)*rig.scale.y
    rig.position.z = 0.
    rig.rotation.x = 0.

static func fit_piece(piece: MeshInstance3D,p: Dictionary,held: Dictionary) -> void:
    for i in piece.get_blend_shape_count():
        var key := String(piece.mesh.get_blend_shape_name(i))
        var v := float(p.get(key,0.))
        if key=="Wings":
            v = 1. if "back" in held and held.back.name=="wings" else 0.
        if key=="Quiver":
            v = 1. if "back" in held and held.back.name=="quiver" else 0.
        if key=="ManeRoom":
            if "hair" in held and held.hair.name in ["cascade","anime-cascade"]:
                v=1.
            elif "hair" in held and held.hair.name=="ponytail" and piece.mesh.resource_name=="wings":
                v=.82
        if key=="GripR":
            v = 1. if "weapon" in held else 0.
        if key=="GripL":
            v = 1. if "offhand" in held else 0.
        if key=="GripFan":
            v = 1. if "offhand" in held and held.offhand.name=="fan" else 0.
        if key=="GripPole":
            v = 1. if "weapon" in held and held.weapon.name in ["staff","halberd","bow"] else 0.
        piece.set_blend_shape_value(i,v)

extends RefCounted
# Endpoints in metres from the gripping hand, matching forge/weapons.py.
const REACH := {"staff":Vector2(-.66,1.06),"halberd":Vector2(-.66,1.14),
    "saber":Vector2(-.16,.79),"dagger":Vector2(-.16,.39),"bow":Vector2(-.67,.67)}

static func markers(actor) -> PackedVector3Array:
    var rig: Skeleton3D=actor.rig
    var points:=PackedVector3Array()
    for bone in ["Head","Hips","KneeL","KneeR","WristL","WristR","FootL","FootR"]:
        var pose:=rig.global_transform*rig.get_bone_global_pose(rig.find_bone(bone))
        points.append(pose.origin)
        if bone=="Head":
            points.append(pose*Vector3(0,.36,0))
        elif bone.begins_with("Foot"):
            points.append(pose*Vector3(0,-.09,.12))
    if "weapon" in actor.worn:
        var grip: Transform3D=actor.grip_transform(false)
        var ends: Vector2=REACH[actor.worn.weapon.name]
        points.append(grip*Vector3(0,ends.x,0))
        points.append(grip*Vector3(0,ends.y,0))
    return points

static func measure(actor, clip: Animation) -> void:
    var span: Vector2=clip.get_meta("view_span",Vector2.ZERO)
    var scale_y: float=actor.Stature.height(actor.proportions)/173.3
    for p in markers(actor):
        span.x=maxf(span.x,Vector2(p.x,p.z).length()/scale_y)
        span.y=maxf(span.y,p.y/scale_y)
    clip.set_meta("view_span",span)

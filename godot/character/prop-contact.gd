extends RefCounted
# A prop's origin is the grip centre. Local +Y points to its rim.
const KEYS := ["PickUp","Drink","SetDown"]
const Contacts = preload("res://character/contacts.gd")
var item: Node3D

var rim := .06
var held := false
var original := Transform3D.IDENTITY
var anchor: Node3D
var local_rest := Transform3D.IDENTITY
var active := false
var last_error := ""

func start(actor,prop: Node3D,radius_to_rim: float) -> bool:
    if active or not is_instance_valid(prop) or not prop.is_inside_tree() or prop is PhysicsBody3D:
        return false
    if "offhand" in actor.worn or prop==actor or prop.is_ancestor_of(actor) or actor.rig.is_ancestor_of(prop):
        return false
    var rig: Skeleton3D=actor.rig
    var local:=rig.global_transform.affine_inverse()*prop.global_transform
    if not local.is_finite() or local.basis.determinant()<=.000001 or not is_finite(radius_to_rim) or radius_to_rim<=0. or radius_to_rim>.2:
        return false
    var shoulder:=rig.get_bone_global_pose(rig.find_bone("ArmL")).origin
    var reach:=rig.get_bone_pose_scale(rig.find_bone("ArmL")).x*.515
    if (local.origin-Contacts.LEFT).distance_to(shoulder)>reach or local.origin.z<.06:
        last_error="outside reach"
        return false
    item=prop
    original=prop.global_transform
    anchor=prop.get_parent_node_3d() if not prop.top_level else null
    local_rest=prop.transform

    rim=radius_to_rim
    active=true
    last_error=""
    held=false
    return true

func placement() -> Transform3D:
    return anchor.global_transform*local_rest if is_instance_valid(anchor) and anchor.is_inside_tree() else original

func cancel(actor) -> void:
    if not active:
        return
    if is_instance_valid(item) and item.is_inside_tree():
        item.global_transform=placement()
    for slot in ["body","arms"]:
        if slot in actor.worn:
            actor.fit_piece(actor.worn[slot])
    item=null
    active=false
    held=false

func sample(actor,key: String,t: float) -> void:
    if not active:
        return
    if key not in KEYS or "offhand" in actor.worn or not is_instance_valid(item) or not item.is_inside_tree():
        cancel(actor)
        return
    var rig: Skeleton3D=actor.rig
    var target:=rig.global_transform.affine_inverse()*placement()
    var shoulder:=rig.get_bone_global_pose(rig.find_bone("ArmL")).origin
    var arm:=rig.get_bone_pose_scale(rig.find_bone("ArmL")).x
    var carry:=shoulder+Vector3(-.025,-.197,.32)*arm
    var face:=rig.get_bone_global_pose(rig.find_bone("Head"))
    var mouth:=face*Vector3(.012,.026,.205 if actor.worn.head.name=="wolf" else .125)
    var lift:=smoothstep(.34,.84,t) if key=="PickUp" else 1.-smoothstep(.13,.66,t) if key=="SetDown" else 1.
    var sip:=smoothstep(.05,.43,t)*(1.-smoothstep(.61,.95,t)) if key=="Drink" else 0.
    var basis:=target.basis.orthonormalized().slerp(Basis(Vector3.RIGHT,-.91),sip)
    var centre:=target.origin.lerp(carry,lift)
    var scale:=target.basis.get_scale()
    centre=centre.lerp(mouth-basis.y*rim*scale.y,sip)
    var palm:=basis*Basis(Quaternion(Contacts.PALM.normalized(),Vector3.UP))
    var close:=smoothstep(.21,.32,t) if key=="PickUp" else 1.-smoothstep(.68,.79,t) if key=="SetDown" else 1.
    var amount:=smoothstep(.0,.29,t) if key=="PickUp" else 1.-smoothstep(.73,1.,t) if key=="SetDown" else 1.
    var wrist:=rig.get_bone_global_pose(rig.find_bone("WristL"))
    var goal:=centre-palm*Contacts.LEFT
    if goal.distance_to(shoulder)>.526*arm and amount>.98:
        last_error="unreachable contact"
        cancel(actor)
        return
    var hand:=wrist.basis.orthonormalized().slerp(palm,amount)
    if amount>0.:
        Contacts.reach(rig,"L",wrist.origin.lerp(goal,amount),hand)
    for slot in ["body","arms"]:
        if slot in actor.worn:
            var piece: MeshInstance3D=actor.worn[slot]
            var index:=piece.find_blend_shape_by_name("GripL")
            if index>=0:
                piece.set_blend_shape_value(index,close)
    held=key=="Drink" or (key=="PickUp" and t>=.32) or (key=="SetDown" and t<.68)
    if held:
        var grip: Transform3D=actor.grip_transform(true)
        grip.basis=grip.basis.orthonormalized().scaled_local(original.basis.get_scale())
        item.global_transform=grip
    else:
        item.global_transform=placement()
    if key=="SetDown" and t>=.9999:
        cancel(actor)

extends Node3D
# Separate render instances use the real meshes, skin and current pose from the live rig.
const OFFSETS := {
    "facewear":Vector3(.43,.48,.21), "hair":Vector3(-.88,.39,0.), "jewels":Vector3(.87,.31,0.),
    "shoulders":Vector3(.865,.014,0.),"arms":Vector3(-.90,-.212,0.),
    "top":Vector3(.84,-.245,0.),"belt":Vector3(.84,-.464,0.),
    "skirt":Vector3(-.93,-.681,0.),"boots":Vector3(.90,-.355,0.),
    "train":Vector3(1.797,.126,-.065), "weapon":Vector3(-1.31,.16,0.),
    "offhand":Vector3(1.23,.14,0.),"pouch":Vector3(.69,-.34,0.),
    "back":Vector3(-1.46,.36,-.075), "tail":Vector3(.77,.33,.045), "neck":Vector3(-1.12,.04,0.)
}
var copies := {}
var actor: Node3D
var blend := 0.
var expanded := false

func setup(body: Node3D) -> void:
    actor = body
    actor.changed.connect(sync)
    set_process(false)

func toggle(open: bool) -> void:
    expanded = open
    if expanded:
        for slot in actor.worn:
            sync(slot,actor.worn[slot].name)
    set_process(true)

func sync(slot: String, _part: String) -> void:
    if slot in copies:
        copies[slot].free()
        copies.erase(slot)
    if not expanded or slot not in OFFSETS or not actor.worn.has(slot):
        return
    var original: MeshInstance3D = actor.worn[slot]
    # A translated skeleton is required because skinned meshes ignore local transforms.
    var shadow := Skeleton3D.new()
    var copy := MeshInstance3D.new()
    add_child(shadow)
    for i in actor.rig.get_bone_count():
        shadow.add_bone(actor.rig.get_bone_name(i))
        shadow.set_bone_parent(i,actor.rig.get_bone_parent(i))
        shadow.set_bone_rest(i,actor.rig.get_bone_rest(i))
    copy.mesh = original.mesh
    copy.skin = original.skin
    actor.fit_piece(copy)
    for i in copy.mesh.get_surface_count():
        copy.set_surface_override_material(i,original.get_surface_override_material(i))
    shadow.add_child(copy)
    copy.skeleton = NodePath("..")
    original.visible = keep_base(slot)
    copies[slot] = shadow

func keep_base(slot: String) -> bool:
    return actor.Stature.age(actor.proportions)=="child" and slot in actor.Slots.CHILD_OPTIONS

func _process(dt: float) -> void:
    blend = move_toward(blend,1. if expanded else 0.,dt*2.45)
    var t := smoothstep(0.,1.,blend)
    for slot in copies:
        var clone: Skeleton3D = copies[slot]
        actor.fit_piece(clone.get_child(0))
        actor.worn[slot].visible = keep_base(slot)
        clone.transform = actor.transform*actor.rig.transform
        var ratio: float = actor.Stature.height(actor.proportions)/173.3
        clone.position += OFFSETS[slot]*t*ratio
        if slot=="skirt" and actor.worn.skirt.name=="lotus":
            clone.position.y += .058*t*ratio
        for i in actor.rig.get_bone_count():
            clone.set_bone_pose(i,actor.rig.get_bone_pose(i))
    if not expanded and blend<=0.:
        for s in copies:
            copies[s].free()
        copies.clear()
        for item in actor.worn.values():
            item.visible = true
        set_process(false)

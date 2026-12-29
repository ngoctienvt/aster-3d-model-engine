extends RefCounted

const POINTS := {"hand_r":["WristR",Vector3(0,-.084,.018)],"hand_l":["WristL",Vector3(0,-.084,.018)],"shoulder":["Chest",Vector3(.24,.35,0)],"hip":["Hips",Vector3(-.31,.09,.14)],"back":["Chest",Vector3(0,.06,-.38)]}

static func attach(actor: Node3D, piece: Node3D, socket: String) -> Node3D:
    if not POINTS.has(socket): return null
    var rig: Skeleton3D = actor.get_node("Rig")
    var mount := BoneAttachment3D.new()
    mount.name = socket
    mount.bone_name = POINTS[socket][0]
    rig.add_child(mount,true)
    mount.add_child(piece)
    piece.position = POINTS[socket][1]
    if socket.begins_with("hand") and piece.name not in ["bucket","bell"]:
        piece.rotation_degrees.x = 77
    return mount

static func dress(actor: Node3D, layer: MeshInstance3D) -> void:
    var rig: Skeleton3D = actor.get_node("Rig")
    for node in rig.get_children():
        if node.name.begins_with("ink-top-"): node.hide()
    rig.add_child(layer)
    layer.skeleton = NodePath("..")
    layer.skin = load("res://assets/cultivation-together/characters/shared/bind.res")
    var material := layer.mesh.surface_get_material(1).duplicate() as StandardMaterial3D
    material.albedo_color = actor.get("phong_color")
    layer.set_surface_override_material(1,material)


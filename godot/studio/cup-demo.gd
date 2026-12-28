extends Node3D
# The game-facing contact API accepts any upright prop with a centred grip.
var cup:=Node3D.new()
var actor
var playing:=false
var step:=0
const SEQUENCE := ["PickUp","Drink","SetDown"]

func cylinder(parent: Node3D,r: float,h: float,y: float,color: Color) -> void:
    var mesh:=CylinderMesh.new()
    mesh.top_radius=r
    mesh.bottom_radius=r*.91
    mesh.height=h
    var mat:=StandardMaterial3D.new()
    mat.albedo_color=color
    mat.metallic=.35
    mat.roughness=.31
    var part:=MeshInstance3D.new()
    part.mesh=mesh
    part.material_override=mat
    part.position.y=y
    parent.add_child(part)

func setup(subject) -> void:
    actor=subject
    actor.add_child(self)
    add_child(cup)
    var gold:=Color("e8b66d")
    var jade:=Color("147d80")
    cylinder(cup,.026,.081,-.012,jade)
    cylinder(cup,.034,.03,.041,jade)
    cylinder(cup,.035,.006,.057,gold)
    cylinder(cup,.026,.005,-.052,gold)
    cylinder(cup,.029,.002,.0605,Color("351f1a"))
    var table:=Node3D.new()
    add_child(table)
    cylinder(table,.155,.028,-.0685,Color("693f31"))
    cylinder(table,.157,.008,-.063,gold)
    var h: float=actor.rig.get_bone_global_rest(actor.rig.find_bone("ArmL")).origin.y
    var span: float=actor.rig.get_bone_pose_scale(actor.rig.find_bone("ArmL")).x
    var centre:=Vector3(.225,h-.33*span,.315*span)
    var leg: float=centre.y+actor.rig.position.y/actor.rig.scale.y-.0825
    cylinder(table,.038,leg,-.0825-leg*.5,Color("452e29"))
    cylinder(table,.126,.03,-.0825-leg+.015,gold)
    transform=actor.rig.transform*Transform3D(Basis.IDENTITY,centre)
    actor.player.animation_finished.connect(next)

func play() -> bool:
    step=0
    playing=actor.begin_prop(cup,.06)
    return playing

func next(key: StringName) -> void:
    if not playing or key!=StringName(SEQUENCE[step]):
        return
    step+=1
    if step==SEQUENCE.size() or not actor.prop.active:
        playing=false
        return
    actor.play_clip(SEQUENCE[step])

func stop() -> void:
    playing=false
    actor.prop.cancel(actor)
    actor.player.animation_finished.disconnect(next)
    queue_free()

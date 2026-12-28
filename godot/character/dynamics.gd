extends RefCounted
# Inertial follow-through in world space. Each segment keeps its bind length.
# The animation is sampled again before every solve, so poses never accumulate.
const CHAINS := {"tail":["Brush",8,.115,.055],"neck":["Silk",6,.153,.029]}
var chains := {}
var previous_origin := Vector3.ZERO
var last_scale := 0.

func discard() -> void:
    chains.clear()
    last_scale=0.

func sample(rig: Skeleton3D, worn: Dictionary, delta: float) -> void:
    if not worn.has("tail") and not worn.has("neck"):
        discard()
        return
    if delta<=0. or not is_finite(delta):
        return
    var world:=rig.global_transform
    var scale_y:=world.basis.y.length()
    if scale_y<.00001:
        discard()
        return
    if delta>.125 or previous_origin.distance_to(world.origin)>.67*scale_y or not is_equal_approx(scale_y,last_scale):
        discard()
    previous_origin=world.origin
    last_scale=scale_y
    for slot in CHAINS:
        if not slot in worn:
            chains.erase(slot)
            continue
        var params: Array=CHAINS[slot]
        if slot not in chains:
            var state:=[]
            for j in int(params[1]):
                var a:=rig.find_bone(params[0]+str(j))
                var b:=rig.find_bone(params[0]+str(j+1))
                if a<0 or b<0:
                    return
                var end: Vector3=world*rig.get_bone_global_pose(b).origin
                state.append({"bone":a,"span":rig.get_bone_rest(b).origin,"tip":end,"velocity":Vector3.ZERO})
            chains[slot]=state
        solve(rig,chains[slot],world,params,minf(delta,.05))

func solve(rig: Skeleton3D, chain: Array, world: Transform3D, params: Array, dt: float) -> void:
    var first: int=chain[0].bone
    var parent:=world*rig.get_bone_global_pose(rig.get_bone_parent(first))
    var inverse:=world.affine_inverse()
    var hips:=rig.get_bone_global_pose(rig.find_bone("Hips")).origin
    var chest:=rig.get_bone_global_pose(rig.find_bone("Chest")).origin
    var steps:=ceili(dt*120.)
    var h:=dt/steps
    for joint in chain:
        var bone: int=joint.bone
        var span: Vector3=joint.span
        var transform:=parent*rig.get_bone_pose(bone)
        var target:=transform*span
        var axis:=target-transform.origin
        var pos: Vector3=joint.tip
        var v: Vector3=joint.velocity
        var spring:=42. if params[0]=="Brush" else 31.
        for substep in steps:
            v+=((target-pos)*spring*spring-v*(1.48*spring))*h
            pos+=v*h
        # Keep simulated tips outside the hip-to-chest capsule in bind units.
        var local:=inverse*pos
        var nearest:=Geometry3D.get_closest_point_to_segment(local,hips,chest)
        var away:=local-nearest
        if away.length()<.127+float(params[3]) and away.length_squared()>.000001:
            pos=world*(nearest+away.normalized()*(.127+float(params[3])))
        var dir: Vector3=(pos-transform.origin).normalized()
        var move:=Quaternion.IDENTITY
        if dir.length_squared()>.99 and axis.normalized().dot(dir)>-.999:
            move=Quaternion(axis.normalized(),dir)
            var limit: float=params[2]
            if move.get_angle()>limit:
                move=Quaternion.IDENTITY.slerp(move,limit/move.get_angle())
        var basis:=parent.basis.orthonormalized().get_rotation_quaternion()
        var rotation:=basis.inverse()*move*basis*rig.get_bone_pose_rotation(bone)
        rig.set_bone_pose_rotation(bone,rotation.normalized())
        parent=parent*rig.get_bone_pose(bone)
        joint.tip=parent*span
        joint.velocity=v.slide((joint.tip-parent.origin).normalized()).limit_length(2.1*last_scale)

# Project low chain segments along the actor's support plane without stretching them.
static func clear_floor(rig: Skeleton3D,worn: Dictionary) -> void:
    for slot in CHAINS:
        if slot not in worn:
            continue
        var cfg: Array=CHAINS[slot]
        var floor_y := float(cfg[3])+.02-rig.position.y/rig.scale.y
        for j in int(cfg[1]):
            var idx := rig.find_bone(cfg[0]+str(j))
            var next := rig.find_bone(cfg[0]+str(j+1))
            var parent := rig.get_bone_global_pose(idx)
            var segment := rig.get_bone_global_pose(next).origin-parent.origin
            if parent.origin.y+segment.y>=floor_y:
                continue
            var height := clampf(floor_y-parent.origin.y,-segment.length(),segment.length())
            var planar := Vector3(segment.x,0,segment.z).normalized()
            if planar.length_squared()<.9:
                planar=Vector3.FORWARD
            var dir := Vector3.UP*height+planar*sqrt(maxf(0.,segment.length_squared()-height*height))
            var delta := Basis(Quaternion(segment.normalized(),dir.normalized()))
            var base := rig.get_bone_global_pose(rig.get_bone_parent(idx)).basis
            var local := base.inverse()*delta*parent.basis
            rig.set_bone_pose_rotation(idx,local.orthonormalized().get_rotation_quaternion())

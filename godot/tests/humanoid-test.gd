extends SceneTree
# Verify 80-bone Humanoid rig, SkeletonProfileHumanoid BoneMap, twist distribution, fingers and toes.
const Hero = preload("res://character/lyra.tscn")
const Recipe = preload("res://agent/recipe.gd")
const Humanoid = preload("res://character/humanoid.gd")
var failures := 0
var checks := 0

func _initialize() -> void:
    run.call_deferred()

func expect(ok: bool, label: String) -> void:
    checks += 1
    if not ok:
        failures += 1
        push_error(label)

func run() -> void:
    var actor = Hero.instantiate()
    root.add_child(actor)
    var rig: Skeleton3D = actor.rig
    expect(rig.get_bone_count() == 80, "expected 80 bones, got " + str(rig.get_bone_count()))
    expect(rig.get_bone_name(0) == "Root", "root bone at index 0")
    expect(rig.find_bone("Hips") >= 0 and rig.find_bone("Silk6") >= 0 and rig.find_bone("Brush8") >= 0, "legacy bones present")
    expect(rig.find_bone("ToeL") >= 0 and rig.find_bone("ToeR") >= 0, "toe bones present")
    expect(rig.find_bone("ForearmTwistL") >= 0 and rig.find_bone("UpperArmTwistR") >= 0, "twist bones present")

    # Verify Godot SkeletonProfileHumanoid BoneMap completeness and hierarchy.
    var map: BoneMap = actor.humanoid_bone_map()
    expect(map != null and map.profile is SkeletonProfileHumanoid, "SkeletonProfileHumanoid profile")
    expect(Humanoid.PROFILE_MAP.size() == 52, "52 mapped standard humanoid bones")
    for target: String in Humanoid.PROFILE_MAP:
        var mapped := map.get_skeleton_bone_name(target)
        var idx := rig.find_bone(mapped)
        expect(idx >= 0, "mapped bone exists: " + target + " -> " + mapped)
        var prof_idx := map.profile.find_bone(target)
        expect(prof_idx >= 0, "valid Godot SkeletonProfileHumanoid bone: " + target)
    expect(rig.get_bone_parent(rig.find_bone("ToeL")) == rig.find_bone("FootL"), "ToeL child of FootL")
    expect(rig.get_bone_parent(rig.find_bone("ForearmTwistL")) == rig.find_bone("ElbowL"), "ForearmTwistL child of ElbowL")
    expect(rig.get_bone_parent(rig.find_bone("WristL")) == rig.find_bone("ElbowL"), "WristL direct child of ElbowL")
    expect(rig.get_bone_parent(rig.find_bone("Index2L")) == rig.find_bone("Index1L"), "Index2L child of Index1L")
    expect(rig.get_bone_parent(rig.find_bone("Index3L")) == rig.find_bone("Index2L"), "Index3L child of Index2L")

    # Verify arm twist distribution stays finite and proportional.
    expect(Recipe.apply(actor, Recipe.resolve("--preset", "shorekeeper")), "apply shorekeeper")
    rig.reset_bone_poses()
    var wrist_l := rig.find_bone("WristL")
    var arm_l := rig.find_bone("ArmL")
    var twist_axis := rig.get_bone_rest(wrist_l).origin.normalized()
    rig.set_bone_pose_rotation(wrist_l, Quaternion(twist_axis, PI * 0.5))
    var upper_axis := rig.get_bone_rest(rig.find_bone("ElbowL")).origin.normalized()
    rig.set_bone_pose_rotation(arm_l, Quaternion(upper_axis, PI * 0.35))
    Humanoid.solve_twist(rig)
    var ft := rig.get_bone_pose_rotation(rig.find_bone("ForearmTwistL"))
    var ut := rig.get_bone_pose_rotation(rig.find_bone("UpperArmTwistL"))
    expect(ft.is_normalized() and absf(ft.get_angle() - PI * 0.26) < 0.04, "forearm twist ~52% of wrist")
    expect(ut.is_normalized() and absf(ut.get_angle() - PI * 0.119) < 0.04, "upper arm counter-twist ~34%")

    # Verify expressive finger poses when free and IDENTITY reset when holding gear.
    actor.player.play("Idle")
    actor.player.pause()
    actor.player.seek(0.4, true)
    var idx_l := rig.get_bone_pose_rotation(rig.find_bone("Index1L")).get_angle()
    var lit_l := rig.get_bone_pose_rotation(rig.find_bone("Little1L")).get_angle()
    expect(idx_l > 0.08 and lit_l > idx_l, "Idle relaxed finger cascade curl")

    actor.player.play("Cast")
    actor.player.pause()
    actor.player.seek(0.4, true)
    var cast_idx := rig.get_bone_pose_rotation(rig.find_bone("Index1L")).get_angle()
    var cast_ring := rig.get_bone_pose_rotation(rig.find_bone("Ring1L")).get_angle()
    expect(cast_ring > cast_idx + 0.1, "Cast expressive arched finger spread")

    # Equip weapon (right) and offhand (left) -> finger bones must yield to Grip morphs cleanly.
    expect(actor.equip("weapon", "saber"), "equip saber")
    actor.player.play("Idle")
    actor.player.pause()
    actor.player.seek(0.5, true)
    expect(rig.get_bone_pose_rotation(rig.find_bone("Index1R")).get_angle() < 0.001, "right hand yields to weapon GripR")
    expect(rig.get_bone_pose_rotation(rig.find_bone("Index1L")).get_angle() > 0.08, "free left hand still posed")
    expect(actor.equip("offhand", "shield"), "equip shield")
    actor.player.seek(0.6, true)
    expect(rig.get_bone_pose_rotation(rig.find_bone("Index1L")).get_angle() < 0.001, "left hand yields to offhand GripL")

    # Verify toe flex during Walk push-off stays upward (never dipping into floor).
    actor.player.play("Walk")
    actor.player.pause()
    var max_toe := 0.0
    for i in 24:
        actor.player.seek(actor.player.current_animation_length * i / 24.0, true)
        var q := rig.get_bone_pose_rotation(rig.find_bone("ToeL"))
        expect(q.is_normalized(), "toe quat valid")
        var tip_y := (Basis(q) * Vector3(0.0, 0.0, 1.0)).y
        expect(tip_y >= -0.001, "toe never bends downward below floor")
        max_toe = maxf(max_toe, q.get_angle())
    expect(max_toe > 0.10, "toe flexes during Walk push-off")

    print("HUMANOID_TEST bones=", rig.get_bone_count(), " mapped=", Humanoid.PROFILE_MAP.size(), " checked=", checks, " failed=", failures)
    actor.free()
    quit(1 if failures else 0)

extends SceneTree
# One light GLB for a game that loads models at run time: proportions baked, one mesh, few clips.
#   --script res://tools/export_game.gd -- out.glb [preset=ink] [weapon=jian] [sheath=ink-sheath]
# The sword rests in the scabbard for stand/walk and is in the hand for attack/spell/death.
const Slots = preload("res://character/slots.gd")
const InkRecipe = preload("res://character/ink_recipe.gd")
# Third value: how much of the clip is kept over the resting pose. A long robe runs upright with a shorter stride.
const CLIPS := {"stand":["Idle",false,1.],"walk":["Jog",false,.62],"attack":["Slash",true,1.],"spell":["Cast",true,1.],"death":["Death",true,1.]}
const FPS := 30.
# Triangles kept per material. The rest falls back to `other`.
const BUDGET := {"ink-face":11000,"ink-hair":15000,"ink-cloth":64000,"ink-prop":5000,"other":4500}
const HIDDEN := .001
# The GLB importer drops a track that equals the rest pose, and the last clip's value would then stay. Keep it just off 1.
const VISIBLE := 1.002
const EXTRA := {"Stowed":"Chest","Sheath":"Chest","Drawn":"WristR"}
# Body triangles under the clothes are dropped. Only these joints can show skin.
const SHOWN := ["Head","Neck","WristL","WristR"]

var opt := {"preset":"ink","weapon":"jian","sheath":"ink-sheath","recipe":""}
var recipe_data := {}

func _initialize() -> void:
    run.call_deferred()

func fail(text: String) -> void:
    push_error(text)
    quit(1)

func actor(armed: bool) -> Node3D:
    var hero = load("res://character/lyra.tscn").instantiate()
    root.add_child(hero)
    if not recipe_data.is_empty():
        if not InkRecipe.apply(hero, recipe_data, armed):
            return null
        hero.set_process(false)
        return hero
    if not hero.fit(Slots.profile(opt.preset)) or not hero.dress(Slots.outfit(opt.preset)) or not hero.set_dyes(Slots.palette(opt.preset)):
        return null
    if armed and not hero.equip("weapon",opt.weapon):
        return null
    hero.set_process(false)
    return hero

# Current blend shape values applied to the arrays, leaving out `keep`.
func shaped(part: MeshInstance3D,surface: int,keep: String,only: String="") -> Array:
    var mesh: ArrayMesh = part.mesh
    var arrays := mesh.surface_get_arrays(surface)
    var v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
    var n: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
    var base_v := v.duplicate()
    var base_n := n.duplicate()
    var relative := mesh.blend_shape_mode==Mesh.BLEND_SHAPE_MODE_RELATIVE
    var shapes := mesh.surface_get_blend_shape_arrays(surface)
    for k in shapes.size():
        var key := String(mesh.get_blend_shape_name(k))
        var w := part.get_blend_shape_value(k)
        if key==keep:
            w = 0.
        if key==only:
            w = 1.
        if w==0.:
            continue
        var sv: PackedVector3Array = shapes[k][Mesh.ARRAY_VERTEX]
        var sn: PackedVector3Array = shapes[k][Mesh.ARRAY_NORMAL]
        for i in v.size():
            v[i] += w*(sv[i] if relative else sv[i]-base_v[i])
            n[i] += w*(sn[i] if relative else sn[i]-base_n[i])
    for i in n.size():
        n[i] = n[i].normalized()
    arrays[Mesh.ARRAY_VERTEX] = v
    arrays[Mesh.ARRAY_NORMAL] = n
    return arrays

func blank() -> Dictionary:
    return {"v":PackedVector3Array(),"n":PackedVector3Array(),"c":PackedColorArray(),"u":PackedVector2Array(),
        "b":PackedInt32Array(),"w":PackedFloat32Array(),"i":PackedInt32Array()}

func append(to: Dictionary,arrays: Array,rename: Dictionary,faces: PackedInt32Array) -> void:
    var offset: int = to.v.size()
    to.v.append_array(arrays[Mesh.ARRAY_VERTEX])
    to.n.append_array(arrays[Mesh.ARRAY_NORMAL])
    to.c.append_array(arrays[Mesh.ARRAY_COLOR])
    to.u.append_array(arrays[Mesh.ARRAY_TEX_UV])
    for b in arrays[Mesh.ARRAY_BONES]:
        to.b.append(rename.get(b,b))
    to.w.append_array(arrays[Mesh.ARRAY_WEIGHTS])
    for i in faces:
        to.i.append(i+offset)

func packed(data: Dictionary,faces: PackedInt32Array) -> Array:
    # Compact to the vertices that survive.
    var map := {}
    var out := blank()
    var four := 4
    for i in faces:
        if i not in map:
            map[i] = out.v.size()
            out.v.append(data.v[i]); out.n.append(data.n[i]); out.c.append(data.c[i]); out.u.append(data.u[i])
            for k in four:
                out.b.append(data.b[i*four+k]); out.w.append(data.w[i*four+k])
        out.i.append(map[i])
    return arrays_of(out)

func arrays_of(d: Dictionary) -> Array:
    var a := []
    a.resize(Mesh.ARRAY_MAX)
    a[Mesh.ARRAY_VERTEX]=d.v; a[Mesh.ARRAY_NORMAL]=d.n; a[Mesh.ARRAY_COLOR]=d.c; a[Mesh.ARRAY_TEX_UV]=d.u
    a[Mesh.ARRAY_BONES]=d.b; a[Mesh.ARRAY_WEIGHTS]=d.w; a[Mesh.ARRAY_INDEX]=d.i
    return a

func light(data: Dictionary,budget: int) -> Array:
    var work := ImporterMesh.new()
    work.add_surface(Mesh.PRIMITIVE_TRIANGLES,arrays_of(data))
    work.generate_lods(60.,25.,[])
    var best: PackedInt32Array = data.i
    for k in work.get_surface_lod_count(0):
        if best.size()/3<=budget:
            break
        best = work.get_surface_lod_indices(0,k)
    return packed(data,best)

func named(label: String) -> StandardMaterial3D:
    var mat := StandardMaterial3D.new()
    mat.resource_name = label
    mat.vertex_color_use_as_albedo = true
    return mat

func run() -> void:
    var args := OS.get_cmdline_user_args()
    for a in args:
        if "=" in a:
            opt[a.get_slice("=",0)] = a.get_slice("=",1)
    if opt.has("profile"):
        if opt.profile != "cultivation-together" or args[0].get_extension() != "scn" or opt.get("lod", "") not in ["near", "far"] or opt.recipe == "":
            return fail("Expected output.scn profile=cultivation-together lod=near|far recipe=path")
        var profile := preload("res://tools/cultivation-export.gd").new()
        quit(profile.save(root, args[0], opt.recipe, opt.lod))
        return
    if opt.recipe != "":
        recipe_data = InkRecipe.load_json(opt.recipe)
        if recipe_data.is_empty():
            return fail("Recipe load failed: " + opt.recipe)
        opt.weapon = String(recipe_data.get("props", {}).get("weapon", ""))
        opt.sheath = String(recipe_data.get("props", {}).get("sheath", ""))
    await process_frame
    var hero = actor(true)
    if hero==null:
        return fail("Preset failed")
    var source: Skeleton3D = hero.rig
    var skin: Skin = hero.worn.body.skin
    var rig := Skeleton3D.new()
    rig.name = "Rig"
    var binds := Skin.new()
    for i in source.get_bone_count():
        rig.add_bone(source.get_bone_name(i))
        rig.set_bone_parent(i,source.get_bone_parent(i))
        rig.set_bone_rest(i,source.get_bone_rest(i))
    # Vertices store bind numbers, which need not match joint numbers.
    var joint_of := []
    for i in skin.get_bind_count():
        var joint := skin.get_bind_bone(i)
        if String(skin.get_bind_name(i))!="":
            joint = source.find_bone(skin.get_bind_name(i))
        if joint<0:
            return fail("Unknown joint in the skin")
        joint_of.append(joint)
        binds.add_bind(joint,skin.get_bind_pose(i))
    var extra := {}
    for key: String in EXTRA:
        var parent := source.find_bone(EXTRA[key])
        var id := rig.add_bone(key)
        rig.set_bone_parent(id,parent)
        rig.set_bone_rest(id,Transform3D.IDENTITY)
        var bind := joint_of.find(parent)
        extra[key] = {"id":binds.get_bind_count(),"from":bind}
        binds.add_bind(id,skin.get_bind_pose(bind))
    rig.reset_bone_poses()

    # The empty sheath is a second piece in the same slot, so it comes from a second actor.
    var parts := []
    for slot in hero.worn:
        parts.append([hero.worn[slot],{"back":"Stowed","weapon":"Drawn"}.get(slot,"")])
    if opt.sheath != "":
        var other = actor(true)
        if other != null and other.equip("back", opt.sheath):
            parts.append([other.worn.back,"Sheath"])
    var shown_joints := SHOWN.duplicate()
    if "arms" in hero.worn and String(hero.worn.arms.name) == "ink-arms-dan-lang":
        shown_joints.append_array(["ElbowL", "ElbowR"])
    var solid := {}
    var hands := []
    for entry in parts:
        var part: MeshInstance3D = entry[0]
        var rename := {}
        if entry[1]!="":
            rename[extra[entry[1]].from] = extra[entry[1]].id
        for s in part.mesh.get_surface_count():
            var label: String = part.get_surface_override_material(s).resource_name
            var is_body: bool = part==hero.worn.body
            var arrays := shaped(part,s,"GripR" if is_body else "")
            var faces: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
            if is_body:
                var kept := PackedInt32Array()
                var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
                var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
                for t in range(0,faces.size(),3):
                    var show := 0.
                    for c in 3:
                        for k in 4:
                            if source.get_bone_name(joint_of[bones[faces[t+c]*4+k]]) in shown_joints:
                                show += weights[faces[t+c]*4+k]
                    if show>.6:
                        for c in 3:
                            kept.append(faces[t+c])
                if kept.is_empty():
                    continue
                var open := blank()
                append(open,arrays,{},kept)
                var closed := blank()
                append(closed,shaped(part,s,"","GripR"),{},kept)
                hands.append([label,packed(open,kept),packed(closed,kept)])
                continue
            if label not in solid:
                solid[label] = blank()
            arrays = InkRecipe.recolor_arrays(label, arrays, recipe_data)
            append(solid[label],arrays,rename,faces)

    var scene := Node3D.new()
    scene.name = "Character"
    root.add_child(scene)
    scene.add_child(rig)
    rig.scale = source.scale
    var total := 0
    var mesh := ArrayMesh.new()
    var budget: Dictionary = BUDGET if recipe_data.is_empty() else InkRecipe.TIER_BUDGET.get(recipe_data.get("tier", "hero"), BUDGET)
    for label: String in solid:
        var arrays := light(solid[label],budget.get(label,budget.other))
        mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
        mesh.surface_set_material(mesh.get_surface_count()-1,named(label))
        print("  ",label," ",solid[label].i.size()/3," -> ",arrays[Mesh.ARRAY_INDEX].size()/3)
        total += arrays[Mesh.ARRAY_INDEX].size()/3
    var hand := ArrayMesh.new()
    hand.add_blend_shape("GripR")
    hand.blend_shape_mode = Mesh.BLEND_SHAPE_MODE_NORMALIZED
    for item in hands:
        var target := []
        target.resize(Mesh.ARRAY_MAX)
        target[Mesh.ARRAY_VERTEX] = item[2][Mesh.ARRAY_VERTEX]
        target[Mesh.ARRAY_NORMAL] = item[2][Mesh.ARRAY_NORMAL]
        hand.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,item[1],[target.slice(0,3)])
        hand.surface_set_material(hand.get_surface_count()-1,named(item[0]))
        total += item[1][Mesh.ARRAY_INDEX].size()/3
    for pair in [["Clothes",mesh],["Hands",hand]]:
        var node := MeshInstance3D.new()
        node.name = pair[0]
        node.mesh = pair[1]
        node.skin = binds
        rig.add_child(node)
        node.skeleton = NodePath("..")
        node.owner = scene
    rig.owner = scene

    var library := AnimationLibrary.new()
    for clip: String in CLIPS:
        var anim: Animation = await sample(clip,CLIPS[clip][0],CLIPS[clip][1],CLIPS[clip][2],rig,extra)
        if anim==null:
            return
        library.add_animation(clip,anim)
    var player := AnimationPlayer.new()
    player.name = "Motion"
    scene.add_child(player)
    player.owner = scene
    player.add_animation_library("",library)

    var document := GLTFDocument.new()
    var state := GLTFState.new()
    if document.append_from_scene(scene,state)!=OK or document.write_to_filesystem(state,args[0])!=OK:
        return fail("GLB export failed")
    var box := mesh.get_aabb()
    var face_out := []
    if not recipe_data.is_empty():
        var src_faces := InkRecipe.face_paths(recipe_data)
        var out_dir := String(args[0]).get_base_dir() + "/ink"
        DirAccess.make_dir_recursive_absolute(out_dir)
        for i in 2:
            if FileAccess.file_exists(src_faces[i]):
                var dst := out_dir + "/" + String(recipe_data.id) + ("-open.png" if i == 0 else "-closed.png")
                DirAccess.copy_absolute(src_faces[i], dst)
                face_out.append(dst)
    print("GAME_EXPORT ",JSON.stringify({"file":args[0],"triangles":total,"bind_height":box.size.y*rig.scale.y,"bind_low":box.position.y*rig.scale.y,"faces":face_out}))
    quit()

func sample(label: String,clip: String,armed: bool,keep: float,rig: Skeleton3D,extra: Dictionary) -> Animation:
    var hero = actor(armed)
    if hero==null or not hero.player.has_animation(clip):
        fail("Missing clip "+clip)
        return null
    var from: Skeleton3D = hero.rig
    var length: float = hero.player.get_animation(clip).length
    var steps := ceili(length*FPS)
    var out := Animation.new()
    out.length = length
    out.loop_mode = Animation.LOOP_LINEAR if label in ["stand","walk"] else Animation.LOOP_NONE
    var count := from.get_bone_count()
    for b in count:
        for type in [Animation.TYPE_POSITION_3D,Animation.TYPE_ROTATION_3D,Animation.TYPE_SCALE_3D]:
            out.track_set_path(out.add_track(type),"Rig:"+from.get_bone_name(b))
    hero.player.play("Idle")
    hero.player.pause()
    hero.player.seek(0.,true)
    var rest := []
    for b in count:
        rest.append(from.get_bone_pose(b))
    hero.player.play(clip)
    hero.player.pause()
    var lift := from.position/from.scale.y      # Stature moves the rig node. Here the root joint carries it.
    for s in steps+1:
        var t := minf(length*s/steps,length)
        hero.player.seek(minf(t,length-.0001),true)
        for b in count:
            var calm: Transform3D = rest[b]
            var move := calm.origin.lerp(from.get_bone_pose_position(b),keep)
            if from.get_bone_parent(b)<0:
                move += lift
            out.position_track_insert_key(b*3,t,move)
            out.rotation_track_insert_key(b*3+1,t,calm.basis.get_rotation_quaternion().slerp(from.get_bone_pose_rotation(b),keep))
            if s==0:
                out.scale_track_insert_key(b*3+2,0.,from.get_bone_pose_scale(b))
    for key: String in extra:
        var track := out.add_track(Animation.TYPE_SCALE_3D)
        out.track_set_path(track,"Rig:"+key)
        out.scale_track_insert_key(track,0.,Vector3.ONE*(VISIBLE if (key=="Stowed")!=armed else HIDDEN))
    var grip := out.add_track(Animation.TYPE_BLEND_SHAPE)
    out.track_set_path(grip,"Rig/Hands:GripR")
    out.blend_shape_track_insert_key(grip,0.,1. if armed else 0.)
    out.blend_shape_track_insert_key(grip,length,1. if armed else 0.)
    hero.queue_free()
    return out

extends SceneTree

const BASE = "res://assets/cultivation-together/creatures/"

func _initialize():
    build.call_deferred()

func build():
    for id in OS.get_cmdline_user_args():
        for lod in ['near','far']:
            bake(id,lod)
    quit()

func jade_ridge(mesh,arrays):
    var facets = SurfaceTool.new()
    facets.begin(Mesh.PRIMITIVE_TRIANGLES)
    var vertices = arrays[Mesh.ARRAY_VERTEX]
    for depth in [-.29,-.15,-.01,.13,.27]:
        var best = -INF
        var source = 0
        for index in vertices.size():
            var point = vertices[index]
            if point.y>1.02: continue
            var score = point.y-2.5*abs(point.z-depth)-1.8*abs(point.x)
            if score>best:
                best = score
                source = index
        var base = vertices[source]-Vector3.UP*.055
        var tip = base+Vector3(.035,.24+depth*.19,-.095)
        for side in 5:
            var first = base+Vector3.RIGHT.rotated(Vector3.UP,TAU*side/5.)*.092
            var second = base+Vector3.RIGHT.rotated(Vector3.UP,TAU*(side+1)/5.)*.092
            for position in [first,tip,second]:
                facets.set_bones(arrays[Mesh.ARRAY_BONES].slice(source*4,source*4+4))
                facets.set_weights(arrays[Mesh.ARRAY_WEIGHTS].slice(source*4,source*4+4))
                facets.set_color(Color('B1FFDC') if position==tip else Color('207461'))
                facets.add_vertex(position)
    facets.generate_normals()
    var jade = StandardMaterial3D.new()
    jade.vertex_color_use_as_albedo = true
    jade.cull_mode = BaseMaterial3D.CULL_DISABLED
    jade.roughness = .82
    facets.set_material(jade)
    facets.commit(mesh)

func bake(id,lod):
    var document = GLTFDocument.new()
    var state = GLTFState.new()
    var status = document.append_from_file('res://'+id+'_'+lod+'.glb',state)
    assert(status == OK)
    var actor = document.generate_scene(state)
    actor.name = id
    root.add_child(actor)
    var rig = actor.find_child('Skeleton3D',true,false)
    var player = actor.find_child('AnimationPlayer',true,false)
    assert(rig and player)
    print(id,lod,player.get_animation_list(),rig.get_path())
    var wolf = id == 'beast_wolf'
    var scale_factor = .9/.79 if wolf else 2.6/.82
    actor.scale = Vector3.ONE * scale_factor
    actor.rotation.y = PI
    if id=='boss_stone_deer' and FileAccess.file_exists('res://turnaround_pack.gd'):
        var packer = load('res://turnaround_pack.gd')
        var piece = rig.find_children('*','MeshInstance3D',true,false)[0]
        var carved = ArrayMesh.new()
        for surface in piece.mesh.get_surface_count():
            var arrays = piece.mesh.surface_get_arrays(surface)
            var vertices = arrays[Mesh.ARRAY_VERTEX]
            for index in vertices.size():
                var point = vertices[index]
                var lift = smoothstep(.59,.93,point.y)*smoothstep(.02,.38,point.z)
                point.y += .085*lift
                point.z -= .034*lift
                vertices[index] = point
            arrays[Mesh.ARRAY_VERTEX] = vertices
            carved.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
            var path = BASE+id+('/hide' if surface==0 else '/hide_2')+('_near' if lod=='near' else '')+'.png'
            carved.surface_set_material(surface,packer.make_paint(actor,load(path),false))
        jade_ridge(carved,carved.surface_get_arrays(0))
        piece.mesh = carved
    var originals = {}
    for source in player.get_animation_list():
        originals[str(source).to_lower().trim_suffix('-loop').trim_suffix('_loop')] = player.get_animation(source)
    player.remove_animation_library('')
    var library = AnimationLibrary.new()
    var recipe = JSON.parse_string(FileAccess.get_file_as_string('res://'+id+'.json'))
    for clip in recipe.clips:
        var key = {'carry':'walk','charge':'run','stunned':'idle','summon':'idle','sleep':'idle','hit':'hurt'}.get(clip,clip)
        var action = originals.get(key, originals['idle']).duplicate(true)
        var duration = recipe.clips[clip][-1][0]
        if clip in ['sweep','stomp']:
            assert(originals.has(clip))
        var ratio = duration/action.length
        for track in action.get_track_count():
            var total = action.track_get_key_count(track)
            for step in total:
                var index = total-1-step if ratio>1 else step
                action.track_set_key_time(track,index,action.track_get_key_time(track,index)*ratio)
        action.length = duration
        action.loop_mode = Animation.LOOP_LINEAR if clip in ['idle','walk','run','sleep','carry'] else Animation.LOOP_NONE
        for label in recipe.markers.get(clip,{}):action.add_marker(label,recipe.markers[clip][label])
        if clip in ['charge','summon','stunned','sleep','death','hit']:
            var bone = 'hips' if clip == 'death' else 'neck'
            for track in action.get_track_count():
                if action.track_get_type(track) != Animation.TYPE_ROTATION_3D or not str(action.track_get_path(track)).ends_with(':'+bone):continue
                var axis = Vector3.UP if clip=='sweep' else (Vector3.FORWARD if clip=='death' else Vector3.RIGHT)
                var peak = {'sweep':.8,'stomp':1.4,'charge':1.2}.get(clip,duration*.55)
                var angle = {'sweep':1.15,'charge':-.68,'stomp':-.48,'summon':.51,'stunned':-.43,'death':1.52,'hit':.24,'sleep':-.6}[clip]
                var original = action.track_get_key_value(track,0)
                while action.track_get_key_count(track):action.track_remove_key(track,0)
                var rest = angle if clip in ['sleep','stunned'] else 0.
                action.rotation_track_insert_key(track,0,original*Quaternion(axis,rest))
                action.rotation_track_insert_key(track,peak*.72,original*Quaternion(axis,-angle*.5 if clip=='sweep' else rest))
                action.rotation_track_insert_key(track,peak,original*Quaternion(axis,angle))
                action.rotation_track_insert_key(track,duration,original*Quaternion(axis,angle if clip=='death' else rest))
        library.add_animation(clip,action)
    player.add_animation_library('',library)
    if wolf:
        var anchor = BoneAttachment3D.new()
        rig.add_child(anchor)
        anchor.owner = actor
        anchor.bone_name = 'neck'
        var band = MeshInstance3D.new()
        band.name = 'PhongMask'
        anchor.add_child(band)
        band.owner = actor
        var ring = CylinderMesh.new()
        ring.top_radius = .169
        ring.bottom_radius = .18
        ring.height = .053
        ring.radial_segments = 16
        ring.rings = 0
        ring.cap_top = false
        ring.cap_bottom = false
        band.mesh = ring
        band.position.y = .07
        band.visible = false
        band.material_override = StandardMaterial3D.new()
        band.material_override.resource_local_to_scene = true
    var prefix = BASE+id+'/'
    DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(prefix))
    rig.reset_bone_poses()
    player.play('idle')
    player.seek(0.0,true)
    player.pause()
    var packed = PackedScene.new()
    assert(packed.pack(actor)==OK)
    assert(ResourceSaver.save(packed,prefix+lod+'.scn',ResourceSaver.FLAG_COMPRESS)==OK)
    actor.free()
    var sample = ResourceLoader.load(prefix+lod+'.scn','',ResourceLoader.CACHE_MODE_IGNORE).instantiate()
    root.add_child(sample)
    player = sample.get_node('AnimationPlayer')
    rig = sample.find_child('Skeleton3D',true,false)
    if wolf:
        var mask = sample.find_child('PhongMask',true,false)
        assert(mask and not mask.visible)
        mask.visible = true
        mask.material_override.albedo_color = Color('277568')
        assert(mask.visible and mask.material_override.albedo_color.is_equal_approx(Color('277568')))
        print('MASK ',lod,' ',mask.material_override.albedo_color)
    for limb in ['hand.L','hand.R','foot.L','foot.R']:
        var joint = rig.find_bone(limb)
        if joint >= 0: print('STANCE ',id,' ',lod,' ',limb,' ',rig.to_global(rig.get_bone_global_pose(joint).origin))
    var triangles = 0
    for piece in sample.find_children('*','MeshInstance3D',true,false):triangles += piece.mesh.get_faces().size()/3
    for clip in player.get_animation_list():
        var action = player.get_animation(clip)
        for label in recipe.markers.get(clip,{}):assert(is_equal_approx(action.get_marker_time(label),recipe.markers[clip][label]))
        player.play(clip)
        for phase in [0,.15,.35,.5,.6,.8,1]:
            player.seek(action.length*phase,true)
            for index in rig.get_bone_count():assert(rig.get_bone_global_pose(index).is_finite())
        player.stop()
    print('CHECK ',id,' ',lod,' ',triangles,' ',rig.get_bone_count(),' ',player.get_animation_list())
    sample.free()

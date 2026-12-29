extends SceneTree

func vec(values):
    return Vector3(values[0],values[1],values[2])

func _initialize():
    main.call_deferred()

func pack_model(id,lod):
    var folder = 'res://'+id+'_lod_'+lod+'/'
    var recipe = JSON.parse_string(FileAccess.get_file_as_string(folder+'recipe.json'))
    var actor = Node3D.new()
    actor.name = id
    var nodes = {}
    for key in recipe.joints:
        var joint = Node3D.new()
        joint.name = key.replace('.','_')
        var parent = recipe.joints[key][0]
        nodes.get(parent,actor).add_child(joint)
        joint.owner = actor
        joint.position = vec(recipe.joints[key][1])
        if parent: joint.position -= vec(recipe.joints[parent][1])
        else: joint.rotation.y = PI
        nodes[key] = joint
    var data = {'points':[], 'faces':[], 'original':[], 'original_faces':[], 'uv':[]}
    var builders = {}
    for part in recipe.parts:
        var key = part[0]
        var label = 'PhongMask' if part[4] else key
        if not builders.has(label):
            var builder = SurfaceTool.new()
            builder.begin(Mesh.PRIMITIVE_TRIANGLES)
            builders[label] = builder
        var surface = builders[label]
        var offset = data.original.size()
        data.original.append_array(part[2])
        var pivot = vec(recipe.joints[key][1])
        for face in part[3]:
            var index = data.faces.size()
            var origin = Vector2(index%80,floor(index/80.0))/80.0
            var tri = []
            var coords = []
            var verts = []
            for corner in [0,2,1]:
                var local = vec(part[2][face[corner]])-pivot
                var world = local+pivot
                var uv = origin+[Vector2(.1,.1),Vector2(.88,.1),Vector2(.1,.88)][corner]/80.0
                var pigment = Color(part[1])
                if not part[4]:
                    var height = float(world.y) / recipe.size
                    var grain = sin(world.x*39.0 + world.z*23.0 + height*17.0)
                    var shade = clampf(.81 + .16*height + .046*grain, .72, 1.06)
                    pigment = Color(pigment.r*shade,pigment.g*shade,pigment.b*shade)
                surface.set_color(pigment)
                surface.set_uv(uv)
                surface.add_vertex(local)
                tri.append(offset+int(face[corner]))
                coords.append([uv.x,uv.y])
                verts.append([world.x,world.y,world.z])
            data.original_faces.append(tri)
            data.faces.append(tri)
            data.uv.append(coords)
        for vertex in part[2]:
            var actual = (vec(vertex)-pivot)+pivot
            data.points.append([actual.x,actual.y,actual.z])
    FileAccess.open(folder+'mesh.json',FileAccess.WRITE).store_string(JSON.stringify(data,'',false,true))
    var material = StandardMaterial3D.new()
    material.vertex_color_use_as_albedo = true
    material.vertex_color_is_srgb = true
    material.roughness = .94
    material.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
    material.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
    var contour = StandardMaterial3D.new()
    contour.cull_mode = BaseMaterial3D.CULL_FRONT
    contour.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
    contour.albedo_color = Color('263334')
    contour.grow = true
    contour.grow_amount = .004 * recipe.size
    material.next_pass = contour
    for key in builders:
        var mesh_node = MeshInstance3D.new()
        var mask = key=='PhongMask'
        mesh_node.name = 'PhongMask' if mask else 'Shell'
        nodes['neck' if mask else key].add_child(mesh_node)
        mesh_node.owner = actor
        builders[key].generate_normals()
        mesh_node.mesh = builders[key].commit()
        mesh_node.material_override = material.duplicate() if mask else material
        if mask:
            mesh_node.visible = false
            mesh_node.material_override.resource_local_to_scene = true
    var player = AnimationPlayer.new()
    player.name = 'AnimationPlayer'
    actor.add_child(player)
    player.owner = actor
    var library = AnimationLibrary.new()
    for clip in recipe.clips:
        var anim = Animation.new()
        anim.length = recipe.clips[clip][-1][0]
        if clip in ['walk','run','idle','carry','sleep']:anim.loop_mode=Animation.LOOP_LINEAR
        for key in nodes:
            var pos = anim.add_track(Animation.TYPE_POSITION_3D)
            var rot = anim.add_track(Animation.TYPE_ROTATION_3D)
            anim.track_set_path(pos,actor.get_path_to(nodes[key]))
            anim.track_set_path(rot,actor.get_path_to(nodes[key]))
            for frame in recipe.clips[clip]:
                var time = frame[0]
                var values = frame[1][key]
                var loc = vec(values[0])
                var quat = values[1]
                var orient = Quaternion(quat[0],quat[1],quat[2],quat[3]).normalized()
                var phase = time/anim.length
                var pulse = sin(phase*PI)
                var tilt = 0.0
                var yaw = 0.0
                if key=='neck':
                    match clip:
                        'sweep':
                            tilt = 26*pulse
                            yaw = -35*smoothstep(0,.58,time)+70*smoothstep(.58,.8,time)-35*smoothstep(.8,1.13,time)
                        'charge':tilt = 42*smoothstep(0,1.2,time)
                        'stomp':tilt = -26*smoothstep(0,1.15,time)+57*smoothstep(1.15,1.4,time)-31*smoothstep(1.4,1.83,time)
                        'summon':tilt = -48*pulse
                        'stunned':
                            tilt = 38*pulse
                            yaw = 11*sin(phase*TAU*3)*pulse
                        'carry':tilt = 17
                if key=='jaw' and clip=='summon':tilt=27*pulse
                if clip=='stomp' and key in ['arm.L','arm.R','hand.R','hand.L','chest']:
                    loc.y += recipe.size*(.19 if key.begins_with('hand') else .09)*(smoothstep(.15,1.12,time)-smoothstep(1.12,1.4,time))
                orient = orient*Quaternion(Vector3.UP,deg_to_rad(yaw))*Quaternion(Vector3.RIGHT,deg_to_rad(tilt))
                if key=='root':
                    orient=Quaternion(Vector3.UP,PI)*orient
                    loc=loc.rotated(Vector3.UP,PI)
                anim.position_track_insert_key(pos,time,loc)
                anim.rotation_track_insert_key(rot,time,orient.normalized())
        if clip=='sweep':anim.add_marker('impact',.8)
        if clip=='stomp':anim.add_marker('impact',1.4)
        if clip=='charge':
            anim.add_marker('launch',1.2)
            anim.add_marker('end',1.6)
        for label in recipe.get('markers',{}).get(clip,{}):
            anim.add_marker(label,recipe.markers[clip][label])
        library.add_animation(clip,anim)
    player.add_animation_library('',library)
    var packed=PackedScene.new()
    var path='res://assets/cultivation-together/creatures/'+id+'/'
    DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(path))
    assert(packed.pack(actor)==OK)
    assert(ResourceSaver.save(packed,path+lod+'.scn')==OK)
    actor.free()

func main():
    var build=OS.get_cmdline_user_args()[0]=='build'
    var camera=Camera3D.new()
    root.add_child(camera)
    camera.projection=Camera3D.PROJECTION_ORTHOGONAL
    var light=DirectionalLight3D.new()
    root.add_child(light)
    light.rotation_degrees=Vector3(-55,-35,0)
    var env=Environment.new()
    env.background_mode=Environment.BG_COLOR
    env.background_color=Color('cbd3b8')
    env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color=Color(.94,.96,1)
    env.ambient_light_energy=.87
    camera.environment=env
    for id in ['beast_wolf','boss_stone_deer']:
        var deer=id.begins_with('boss')
        for lod in ['near','far']:
            if build:pack_model(id,lod)
            var actor=load('res://assets/cultivation-together/creatures/'+id+'/'+lod+'.scn').instantiate()
            root.add_child(actor)
            if lod=='near':
                var markers=actor.get_node('AnimationPlayer')
                if deer:
                    for attack in ['sweep','charge','stomp','stunned']:
                        var action=markers.get_animation(attack)
                        print(attack,action.length,Array(action.get_marker_names()).map(func(label):return action.get_marker_time(label)))
            var count=0
            for shell in actor.find_children('*','MeshInstance3D'):
                count+=shell.mesh.get_faces().size()/3
            var player=actor.get_node('AnimationPlayer')
            print(id,lod,count,player.get_animation_list())
            for clip in player.get_animation_list():
                player.play(clip)
                player.seek(player.get_animation(clip).length*.5,true)
                player.pause()
            if not build and lod=='near':
                var shots=[['idle',0],['sweep',.58],['sweep',.8],['charge',1.2],['charge',1.37],['stomp',1.1],['stomp',1.4],['summon',.75],['stunned',.9],['death',1.6]] if deer else [['idle',0],['walk',.28],['run',.24],['bite',.22],['bite',.33],['hit',.16],['sleep',1],['carry',.32],['idle',1],['death',1.6]]
                for index in shots.size():
                    if not deer and index==8:
                        var band=actor.find_child('PhongMask')
                        band.show()
                        band.material_override.albedo_color=Color('277568')
                    player.play(shots[index][0])
                    player.seek(shots[index][1],true)
                    player.pause()
                    camera.size=8.8 if deer else 3.3
                    var target=Vector3(0,2.35 if deer else .72,0)
                    camera.position=target+Vector3(6,5,-7)
                    camera.look_at(target)
                    await process_frame
                    await RenderingServer.frame_post_draw
                    root.get_texture().get_image().save_png('res://'+id+str(index)+'.png')
            actor.free()
    quit()

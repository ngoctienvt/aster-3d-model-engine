extends SceneTree

const SPIRITS = {
    'acs_boss_long':['7CE8FF',Vector2(4.8,12.0),true],
    'acs_boss_feng':['FF9A3C',Vector2(9.2,5.5),true],
    'acs_boss_zhulong':['F5C45E',Vector2(4.6,11.6),true],
    'boss_ember_tiger':['FF7E3A',Vector2(2.25,4.4),false],
    'boss_rain_crane':['8ED4E6',Vector2(1.9,2.9),true],
    'boss_stone_deer':['7ED6A8',Vector2(3.1,5.0),false]
}

static func add_presence(actor,paint,outline):
    var profile = SPIRITS[actor.name]
    paint.resource_local_to_scene = true
    paint.shader.code = paint.shader.code.replace('uniform int layer', 'uniform vec4 sun_color : source_color;\nuniform int layer').replace('pigment = color;', """
        float dorsal = smoothstep(-.55,.8,n.y);
        color = max(vec3(0.),(color-.12)*1.12+.12)*mix(.63,1.12,dorsal);
        pigment = color;
    """).replace('EMISSION=color*', """
        float rim = pow(clamp(1.-f,0.,1.),2.6)*(.17+.32*dorsal);
        EMISSION=sun_color.rgb*(rim+.065*dorsal*smoothstep(.25,.8,max(color.r,color.g)))+color*""")
    paint.set_shader_parameter('sun_color',Color(profile[0]))
    if actor.name=='acs_boss_zhulong':
        paint.shader.code = paint.shader.code.replace('rim+.065','rim*1.55+.18')
    outline.set_shader_parameter('ink',Color('431F20' if actor.name=='boss_ember_tiger' else '152631'))
    outline.set_shader_parameter('thickness',.016 if profile[1].length()>8 else .010)
    if actor.has_node('BossShadow'): return
    var shadow = MeshInstance3D.new()
    shadow.name = 'BossShadow'
    shadow.mesh = PlaneMesh.new()
    shadow.mesh.size = profile[1]/actor.scale.x
    shadow.position = Vector3(.18,.03,.27) if profile[2] else Vector3(0,.03,0)
    shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    var wash = ShaderMaterial.new()
    wash.shader = Shader.new()
    wash.shader.code = """shader_type spatial;
        render_mode unshaded, depth_draw_never, cull_disabled;
        void fragment(){
            float radius=length(UV*2.-1.);
            ALBEDO=vec3(.018,.014,.025);
            ALPHA=.43*(1.-smoothstep(.05,1.,radius));
        }"""
    shadow.material_override = wash
    actor.add_child(shadow)
    shadow.owner = actor

func prepare(id, prefix):
    if DirAccess.make_dir_recursive_absolute(prefix) != OK:
        return false
    var near = Image.load_from_file(ProjectSettings.globalize_path('res://'+id+'_lod_near/paint.png'))
    var far = Image.load_from_file(ProjectSettings.globalize_path('res://'+id+'_lod_far/paint.png'))
    if not near or not far:
        return false
    var images = {'hide.png': near}
    if near.get_size() != far.get_size() or near.get_data() != far.get_data():
        images['hide_far.png'] = far
    for file in images:
        var path = prefix + ('MiniFeng_' if id=='MiniFeng' else '') + file
        if images[file].save_png(path) != OK:
            return false
        var config = ConfigFile.new()
        if FileAccess.file_exists(path+'.import') and config.load(path+'.import') != OK:
            return false
        config.set_value('remap','importer','texture')
        config.set_value('params','compress/mode',0)
        config.set_value('params','mipmaps/generate',true)
        config.set_value('params','process/fix_alpha_border',false)
        config.set_value('params','detect_3d/compress_to',0)
        if config.save(path+'.import') != OK:
            return false
    return true

func vec(values):
    return Vector3(values[0],values[1],values[2])

func _initialize():
    build.call_deferred()

func build():
    var args = OS.get_cmdline_user_args()
    var preparing = args.has('--prepare')
    if preparing:
        args.remove_at(args.find('--prepare'))
    for entry in args:
        var id = entry.get_slice('=',0)
        var group = entry.get_slice('=',1) if '=' in entry else id
        var prefix = 'res://assets/cultivation-together/creatures/'+group+'/'
        if not id.is_valid_filename() or Array(group.split('/')).any(func(part): return not part.is_valid_filename() or part in ['.','..']):
            quit(1)
            return
        if preparing:
            if not prepare(id,prefix):
                push_error('Cannot prepare '+id)
                quit(1)
                return
            continue
        for lod in ['near','far']:
            if not bake(id,lod,prefix):
                push_error('Check prepared textures and run --import for '+id)
                quit(1)
                return
    quit()

func make_surface(data,band):
    var surface=SurfaceTool.new()
    surface.begin(Mesh.PRIMITIVE_TRIANGLES)
    for face in data.faces.size():
        if (data.faces[face][0]>=data.get('collar',INF))!=band:continue
        for corner in [0,2,1]:
            var index=int(data.faces[face][corner])
            var pair=data.uv[face][corner]
            surface.set_uv(Vector2(pair[0],pair[1]))
            surface.set_normal(vec(data.normals[index]))
            var bones=PackedInt32Array([0,0,0,0])
            var weights=PackedFloat32Array([0,0,0,0])
            for slot in data.weights[index].size():
                bones[slot]=int(data.weights[index][slot][0])
                weights[slot]=data.weights[index][slot][1]
            surface.set_bones(bones)
            surface.set_weights(weights)
            surface.add_vertex(vec(data.points[index]))
    surface.index()
    surface.generate_tangents()
    return surface.commit()

func bake(id,lod,texture_folder):
    var folder='res://'+id+'_lod_'+lod+'/'
    var data=JSON.parse_string(FileAccess.get_file_as_string(folder+'skin.json'))
    var actor=Node3D.new()
    actor.name=id
    root.add_child(actor)
    var rig=Skeleton3D.new()
    rig.name='Skeleton3D'
    actor.add_child(rig)
    rig.owner=actor
    var names=data.joints.keys()
    for key in names:
        rig.add_bone(key)
    for key in names:
        var parent=data.joints[key][0]
        var index=rig.find_bone(key)
        var pos=vec(data.joints[key][1])
        if parent:
            rig.set_bone_parent(index,rig.find_bone(parent))
            pos-=vec(data.joints[parent][1])
        rig.set_bone_rest(index,Transform3D(Basis.IDENTITY,pos))
    rig.reset_bone_poses()
    var skin=rig.create_skin_from_rest_transforms()
    rig.set_bone_pose_rotation(rig.find_bone('root'),Quaternion(Vector3.UP,PI))
    var shell=MeshInstance3D.new()
    rig.add_child(shell)
    shell.owner=actor
    shell.skeleton=NodePath('..')
    shell.skin=skin
    shell.mesh=make_surface(data,false)
    if data.has('collar'):
        var band=MeshInstance3D.new()
        band.name='PhongMask'
        rig.add_child(band)
        band.owner=actor
        band.skeleton=NodePath('..')
        band.skin=skin
        band.mesh=make_surface(data,true)
        band.visible=false
        band.material_override=StandardMaterial3D.new()
        band.material_override.resource_local_to_scene=true
    var wolf=id=='beast_wolf'
    var prefix='res://assets/cultivation-together/creatures/'+id+'/'
    DirAccess.make_dir_recursive_absolute(prefix)
    var source=Image.load_from_file(ProjectSettings.globalize_path(folder+'paint.png'))
    source.generate_mipmaps()
    var texture_prefix=texture_folder+('MiniFeng_' if id=='MiniFeng' else '')
    var separate = SPIRITS.has(id) and FileAccess.file_exists(texture_prefix+'hide_near.png')
    var texture=ResourceLoader.load(texture_prefix+('hide_near.png' if separate and lod=='near' else 'hide.png')) as Texture2D
    if not separate and lod=='far' and texture and texture.get_image().get_data()!=source.get_data():
        texture=ResourceLoader.load(texture_prefix+'hide_far.png') as Texture2D
    if not texture or texture.get_size()!=Vector2(source.get_size()) or (not separate and texture.get_image().get_data()!=source.get_data()):
        actor.free()
        return false
    var paint = make_paint(actor,texture,wolf)
    shell.material_override=paint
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
        ring.top_radius = .247
        ring.bottom_radius = .25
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
    var player=AnimationPlayer.new()
    player.name='AnimationPlayer'
    actor.add_child(player)
    player.owner=actor
    var library=AnimationLibrary.new()
    for clip in data.clips:
        var action=Animation.new()
        action.length=data.clips[clip][-1][0]
        if clip in ['fly','idle','walk','run','sleep','carry']:action.loop_mode=Animation.LOOP_LINEAR
        for label in data.markers.get(clip,{}):action.add_marker(label,data.markers[clip][label])
        for key in names:
            var pos=action.add_track(Animation.TYPE_POSITION_3D)
            var rot=action.add_track(Animation.TYPE_ROTATION_3D)
            for track in [pos,rot]:action.track_set_path(track,'Skeleton3D:'+key)
            for frame in data.clips[clip]:
                var values=frame[1][key]
                var loc=vec(values[0])
                var quat=values[1]
                var orient=Quaternion(quat[0],quat[1],quat[2],quat[3]).normalized()
                if key=='root':
                    orient=Quaternion(Vector3.UP,PI)*orient
                    loc=loc.rotated(Vector3.UP,PI)
                action.position_track_insert_key(pos,frame[0],loc)
                action.rotation_track_insert_key(rot,frame[0],orient)
        if clip in ['day_shift','night_shift']:
            var track=action.add_track(Animation.TYPE_VALUE)
            action.track_set_path(track,str(actor.get_path_to(shell))+':material_override:shader_parameter/sun_color')
            var colors=[Color('F5C45E'),Color('6BD6CC')]
            if clip=='day_shift':colors.reverse()
            action.track_insert_key(track,.64,colors[0])
            action.track_insert_key(track,.8,colors[1])
        library.add_animation(clip,action)
    player.add_animation_library('',library)
    var packed=PackedScene.new()
    var result=packed.pack(actor)
    assert(result==OK)
    result=ResourceSaver.save(packed,prefix+lod+'.scn',ResourceSaver.FLAG_COMPRESS)
    assert(result==OK)
    actor.free()
    var sample=ResourceLoader.load(prefix+lod+'.scn','',ResourceLoader.CACHE_MODE_IGNORE).instantiate()
    root.add_child(sample)
    player=sample.get_node('AnimationPlayer')
    rig=sample.get_node('Skeleton3D')
    assert(player.get_animation_list().size()==data.clips.size())
    for clip in player.get_animation_list():
        var action=player.get_animation(clip)
        for label in data.markers.get(clip,{}):assert(is_equal_approx(action.get_marker_time(label),data.markers[clip][label]))
        player.play(clip)
        for phase in [0,.15,.35,.5,.6,.8,1]:
            player.seek(action.length*phase,true)
            for index in rig.get_bone_count():assert(rig.get_bone_global_pose(index).is_finite())
        player.stop()
    print(id,' ',lod,' ',rig.get_bone_count(),' bones ',player.get_animation_list())
    sample.free()
    return true

static func make_paint(actor,texture,wolf):
    var toon = Shader.new()
    toon.code = FileAccess.get_file_as_string('res://toon.gdshader').replace('uniform int layer', 'uniform sampler2D hide_map : source_color, filter_linear_mipmap;\nuniform int layer').replace('vec3 color = COLOR.rgb;', 'vec3 color = texture(hide_map, UV).rgb;')
    toon.code = toon.code.replace("EMISSION=fill;", "EMISSION=color*mix(vec3(.29,.32,.40),vec3(.49,.49,.48),step(.20,d)); ROUGHNESS=1.; SPECULAR=0.;")
    toon.code = toon.code.replace("DIFFUSE_LIGHT += painted*LIGHT_COLOR*mix(.31,1.,self_shadow);", "float tone=.055+.095*step(.05,ndl)+.115*step(.59,ndl); DIFFUSE_LIGHT += pigment*tone*LIGHT_COLOR*mix(.34,1.,step(.45,self_shadow));")
    var ink = Shader.new()
    ink.code = FileAccess.get_file_as_string('res://ink-line.gdshader')
    var paint = ShaderMaterial.new()
    paint.shader = toon
    paint.set_shader_parameter('hide_map',texture)
    paint.set_shader_parameter('anime_style',true)
    var outline = ShaderMaterial.new()
    outline.shader = ink
    outline.set_shader_parameter('thickness',.0038 if wolf else .0042)
    paint.next_pass = outline
    if SPIRITS.has(str(actor.name)): add_presence(actor,paint,outline)
    return paint

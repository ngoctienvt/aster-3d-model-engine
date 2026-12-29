extends SceneTree

const PACK_PNG = """
import json, sys
from PIL import Image
source, output = sys.argv[1:]
image = Image.open(source).convert('RGB')
width, height = image.size
cut = height // 3
best = []
for grid in range(2, 17):
    seen = {}
    copies = []
    for row in range(grid):
        for col in range(grid):
            left, right = col * width // grid, (col + 1) * width // grid
            top, bottom = [cut + index * (height - cut) // grid for index in (row, row + 1)]
            tile = image.crop((left, top, right, bottom))
            key = (tile.size, tile.tobytes())
            if key in seen:
                copies.append([*seen[key], *tile.size, left, top])
            else:
                seen[key] = (left, top)
    if sum(item[2]*item[3] for item in copies) > sum(item[2]*item[3] for item in best):
        best = copies
for _, _, wide, high, left, top in best:
    image.paste(0, (left, top, left + wide, top + high))
image.save(output, optimize=True)
print(json.dumps(best))
"""

const LOAD_MAPS = """
extends Node3D
func _notification(what):
    if what != NOTIFICATION_SCENE_INSTANTIATED:
        return
    var material = $Skeleton3D.get_child(0).material_override
    for key in get_meta('maps'):
        var entry = get_meta('maps')[key]
        var image = Image.load_from_file(entry[0]) if FileAccess.file_exists(entry[0]) else load(entry[0]).get_image()
        if image.has_mipmaps():
            image.clear_mipmaps()
        image.convert(Image.FORMAT_RGB8)
        var atlas = image.duplicate()
        for rect in entry[1]:
            atlas.blit_rect(image, Rect2i(rect[0],rect[1],rect[2],rect[3]),Vector2i(rect[4],rect[5]))
        if get_meta('far'):
            atlas.resize(atlas.get_width()/2,atlas.get_height()/2,Image.INTERPOLATE_LANCZOS)
        atlas.generate_mipmaps()
        material.set_shader_parameter(key,ImageTexture.create_from_image(atlas))
"""

var maps = {}

func vec(values):
    return Vector3(values[0],values[1],values[2])

func _initialize():
    build.call_deferred()

func build():
    for id in OS.get_cmdline_user_args():
        for lod in ['near','far']:
            bake(id,lod)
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

func bake(id,lod):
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
    var material=ShaderMaterial.new()
    material.shader=Shader.new()
    material.shader.code=FileAccess.get_file_as_string('res://creature_painterly.gdshader')
    material.resource_local_to_scene=true
    material.set_shader_parameter('aura',0.0 if id.begins_with('Mini') else 1.0)
    var mini = id in ['MiniLong','MiniFeng']
    var path = 'res://assets/cultivation-together/creatures/'+('acs_mini_beasts' if mini else id)+'/'
    if data.has('family'):
        path = 'res://assets/cultivation-together/creatures/'+data.family+'/'+id+'/'
        material.set_shader_parameter('aura',0.22 if id.begins_with('Ls') else 0.0)
    DirAccess.make_dir_recursive_absolute(path)
    var prefix = path+('MiniFeng_' if id=='MiniFeng' else '')
    var mesh_path = prefix+lod+'_mesh.res'
    var saved = ResourceSaver.save(shell.mesh,mesh_path,0 if data.has('family') else ResourceSaver.FLAG_COMPRESS)
    if saved != OK:
        push_error(mesh_path)
        quit(1)
        return
    shell.mesh = load(mesh_path)
    if lod == 'near':
        maps = {}
        for key in ['paint','relief','pigment']:
            var file = {'paint':'paint','relief':'normal','pigment':'mask'}[key]+'.png'
            var output = []
            var status = OS.execute('python',['-c',PACK_PNG,ProjectSettings.globalize_path(folder+file),ProjectSettings.globalize_path(prefix+file)],output,true)
            if status != 0:
                push_error(str(output))
                quit(1)
                return
            maps[key] = [prefix+file,JSON.parse_string(output[0])]
    var loader = GDScript.new()
    loader.source_code = LOAD_MAPS
    var compiled = loader.reload()
    assert(compiled == OK)
    actor.set_script(loader)
    actor.set_meta('maps',maps)
    actor.set_meta('far',lod=='far')
    shell.material_override=material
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
            var colors=[Color('DCB568'),Color('72ADA4')]
            if clip=='day_shift':colors.reverse()
            action.track_insert_key(track,.64,colors[0])
            action.track_insert_key(track,.8,colors[1])
        library.add_animation(clip,action)
    player.add_animation_library('',library)
    var packed=PackedScene.new()
    var result=packed.pack(actor)
    assert(result==OK)
    result=ResourceSaver.save(packed,prefix+lod+'.scn')
    assert(result==OK)
    actor.free()
    var sample=ResourceLoader.load(prefix+lod+'.scn','',ResourceLoader.CACHE_MODE_IGNORE).instantiate()
    root.add_child(sample)
    player=sample.get_node('AnimationPlayer')
    rig=sample.get_node('Skeleton3D')
    for key in maps:
        var source = Image.load_from_file(folder+maps[key][0].get_file().trim_prefix('MiniFeng_'))
        if lod=='far':source.resize(source.get_width()/2,source.get_height()/2,Image.INTERPOLATE_LANCZOS)
        source.generate_mipmaps()
        var restored = rig.get_child(0).material_override.get_shader_parameter(key).get_image()
        if restored.get_data() != source.get_data():
            push_error(id+' '+lod+' '+key+' pixels differ')
            quit(1)
            return
    if data.has('collar'):
        var band=rig.get_node('PhongMask')
        assert(not band.visible and band.mesh.get_surface_count()==1)
        band.material_override.albedo_color=Color('277568')
        band.visible=true
    print(id,' ',lod,' exact RGB + mipmaps')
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

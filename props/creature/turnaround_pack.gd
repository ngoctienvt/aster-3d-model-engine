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
    var wolf=id=='beast_wolf'
    var texture=Image.load_from_file(folder+'paint.png')
    texture.generate_mipmaps()
    var prefix='res://assets/cultivation-together/creatures/'+id+'/'
    DirAccess.make_dir_recursive_absolute(prefix)
    var toon = Shader.new()
    toon.code = FileAccess.get_file_as_string('res://toon.gdshader').replace('uniform int layer', 'uniform sampler2D hide_map : source_color, filter_linear_mipmap;\nuniform int layer').replace('vec3 color = COLOR.rgb;', 'vec3 color = texture(hide_map, UV).rgb;')
    toon.code = toon.code.replace("EMISSION=fill;", "EMISSION=color*mix(vec3(.29,.32,.40),vec3(.49,.49,.48),step(.20,d)); ROUGHNESS=1.; SPECULAR=0.;")
    toon.code = toon.code.replace("DIFFUSE_LIGHT += painted*LIGHT_COLOR*mix(.31,1.,self_shadow);", "float tone=.055+.095*step(.05,ndl)+.115*step(.59,ndl); DIFFUSE_LIGHT += pigment*tone*LIGHT_COLOR*mix(.34,1.,step(.45,self_shadow));")
    var ink = Shader.new()
    ink.code = FileAccess.get_file_as_string('res://ink-line.gdshader')
    var paint = ShaderMaterial.new()
    paint.shader = toon
    paint.set_shader_parameter('hide_map',ImageTexture.create_from_image(texture))
    paint.set_shader_parameter('anime_style',true)
    var outline = ShaderMaterial.new()
    outline.shader = ink
    outline.set_shader_parameter('thickness',.0038 if wolf else .0042)
    paint.next_pass = outline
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

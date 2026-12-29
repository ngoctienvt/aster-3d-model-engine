extends SceneTree

func _initialize():
    inspect.call_deferred()

func inspect():
    var args = OS.get_cmdline_user_args()
    var baseline = args.has('--baseline')
    for id in args:
        if id == '--baseline': continue
        for lod in ['near','far']:
            var actor = load('res://assets/cultivation-together/creatures/'+id+'/'+lod+'.scn').instantiate()
            root.add_child(actor)
            var rig = actor.find_children('*','Skeleton3D',true,false)[0]
            var player = actor.get_node('AnimationPlayer')
            var bones = []
            for index in rig.get_bone_count(): bones.append(rig.get_bone_name(index))
            var clips = {}
            for clip in player.get_animation_list():
                var action = player.get_animation(clip)
                var markers = {}
                for label in action.get_marker_names(): markers[label] = action.get_marker_time(label)
                clips[clip] = markers
                player.play(clip)
                for step in 13:
                    player.seek(action.length*step/12.0,true)
                    for index in bones.size():
                        if not rig.get_bone_global_pose(index).is_finite():
                            quit(1)
                            return
                player.stop()
            var mask = actor.find_child('PhongMask',true,false)
            print('CONTRACT ',JSON.stringify([id,lod,bones,clips,mask!=null]))
            if not baseline:
                var shadow = actor.get_node_or_null('BossShadow')
                var material = rig.find_children('*','MeshInstance3D',true,false)[0].get_active_material(0)
                var texture = material.get_shader_parameter('hide_map')
                if not shadow or not is_equal_approx(shadow.position.y,.03) or not texture or not texture.resource_path.ends_with('.png'):
                    quit(1)
                    return
                print('PASS ',id,' ',lod,' ',texture.resource_path,' ',texture.get_size())
            actor.free()
    quit()

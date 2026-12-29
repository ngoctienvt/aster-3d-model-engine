extends "res://reed_stone_pack.gd"

func main():
    for id in ['acs_boss_long','acs_boss_feng','acs_boss_zhulong','MiniLong','MiniFeng']:
        for lod in ['near','far']:
            pack_model(id,lod)
            var path='res://assets/cultivation-together/creatures/'+id+'/'+lod+'.scn'
            var actor=load(path).instantiate()
            root.add_child(actor)
            var player=actor.get_node('AnimationPlayer')
            player.get_animation('fly').loop_mode=Animation.LOOP_LINEAR
            var wash=StandardMaterial3D.new()
            wash.vertex_color_use_as_albedo=true
            wash.vertex_color_is_srgb=true
            wash.diffuse_mode=BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
            wash.specular_mode=BaseMaterial3D.SPECULAR_DISABLED
            wash.roughness=1.0
            for shell in actor.find_children('*','MeshInstance3D'):
                var label=String(shell.get_parent().name)
                if not label.begins_with('eye') and label!='halo':
                    if not wash.next_pass:
                        wash.next_pass=shell.material_override.next_pass.duplicate()
                        wash.next_pass.grow_amount*=.38 if lod=='near' else .23
                    shell.material_override=wash
                    continue
                shell.material_override=shell.material_override.duplicate()
                shell.material_override.resource_local_to_scene=true
                shell.material_override.next_pass=null
                shell.material_override.vertex_color_use_as_albedo=label=='halo'
                shell.material_override.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
                shell.material_override.albedo_color=Color('dcb568')
                if id.ends_with('zhulong'):
                    for clip in ['day_shift','night_shift']:
                        var action=player.get_animation(clip)
                        var track=action.add_track(Animation.TYPE_VALUE)
                        action.track_set_path(track,str(actor.get_path_to(shell))+':material_override:albedo_color')
                        var day=Color('dcb568')
                        var night=Color('72ada4')
                        action.track_insert_key(track,.64,day if clip=='night_shift' else night)
                        action.track_insert_key(track,.8,night if clip=='night_shift' else day)
            var packed=PackedScene.new()
            assert(packed.pack(actor)==OK)
            assert(ResourceSaver.save(packed,path)==OK)
            for clip in player.get_animation_list():
                player.play(clip)
                var action=player.get_animation(clip)
                if clip in ['sweep','wing_storm','night_shift','day_shift']:assert(is_equal_approx(action.get_marker_time('impact'),.8))
                for phase in [0,.15,.35,.5,.6,.8,1]:
                    player.seek(action.length*phase,true)
                    for mesh in actor.find_children('*','MeshInstance3D'):assert(mesh.global_transform.is_finite())
                player.stop()
            print(id,lod,player.get_animation_list())
            var twin=packed.instantiate()
            if id.ends_with('zhulong'):
                for key in ['halo','eye0','eye2']:
                    assert(twin.find_child(key).get_node('Shell').material_override!=actor.find_child(key).get_node('Shell').material_override)
            twin.free()
            actor.free()
    quit()

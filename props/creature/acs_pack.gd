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
            for eye in actor.find_children('eye*','Node3D'):
                var shell=eye.get_node('Shell')
                shell.material_override=shell.material_override.duplicate()
                shell.material_override.resource_local_to_scene=true
                shell.material_override.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
                shell.material_override.albedo_color=Color('dcb568')
                if id.ends_with('zhulong'):
                    for clip in ['day_shift','night_shift']:
                        var action=player.get_animation(clip)
                        var track=action.add_track(Animation.TYPE_VALUE)
                        action.track_set_path(track,str(actor.get_path_to(shell))+':material_override:albedo_color')
                        var day=Color('ffc154')
                        var night=Color('75daff')
                        action.track_insert_key(track,0,day if clip=='night_shift' else night)
                        action.track_insert_key(track,.8,night if clip=='night_shift' else day)
            var packed=PackedScene.new()
            assert(packed.pack(actor)==OK)
            assert(ResourceSaver.save(packed,path)==OK)
            for clip in player.get_animation_list():
                player.play(clip)
                player.seek(player.current_animation_length*.5,true)
                player.stop()
            print(id,lod,player.get_animation_list())
            actor.free()
    quit()

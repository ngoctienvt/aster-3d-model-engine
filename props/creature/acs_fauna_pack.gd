extends "res://reed_stone_pack.gd"

func main():
    for id in OS.get_cmdline_user_args():
        for lod in ['near','far']:
            pack_model(id,lod)
            var path='res://assets/cultivation-together/creatures/'+id+'/'+lod+'.scn'
            var actor=load(path).instantiate()
            root.add_child(actor)
            var player=actor.get_node('AnimationPlayer')
            var clips=['idle','walk','run','skill','sleep','eat'] if id.begins_with('Ls') else ['idle','walk','attack','hit','death']
            var count=0
            for piece in actor.find_children('*','MeshInstance3D'):
                count+=piece.mesh.get_faces().size()/3
                assert(piece.material_override!=null)
            for clip in clips:
                assert(player.has_animation(clip))
                player.play(clip)
                for step in 5:
                    player.seek(player.current_animation_length*step/4.0,true)
                player.stop()
            print(id,' ',lod,' ',count,' ',player.get_animation_list())
            actor.free()
    quit()

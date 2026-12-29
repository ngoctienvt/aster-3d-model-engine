extends "res://reed_stone_pack.gd"

func main():
    var build = OS.get_cmdline_user_args()[0]=='build'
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
    for id in ['boss_rain_crane','boss_ember_tiger']:
        var bird=id.ends_with('crane')
        for lod in ['near','far']:
            if build:pack_model(id,lod)
            var actor=load('res://assets/cultivation-together/creatures/'+id+'/'+lod+'.scn').instantiate()
            root.add_child(actor)
            var player=actor.get_node('AnimationPlayer')
            var count=0
            for shell in actor.find_children('*','MeshInstance3D'):
                count+=shell.mesh.get_faces().size()/3
            print(id,lod,count)
            for clip in player.get_animation_list():
                var action=player.get_animation(clip)
                print(clip,':',action.length,Array(action.get_marker_names()).map(func(label):return action.get_marker_time(label)))
                player.play(clip)
                player.seek(action.length*.5,true)
                player.pause()
            if not build and lod=='near':
                var shots=[['idle',0],['walk',.24],['shoot',.45],['rain_mark',1.34],['rain_mark',1.5],['shield',2.5],['stunned',1],['death',1.6]] if bird else [['idle',0],['walk',.25],['pounce',.72],['pounce',1],['roar',1.1],['roar',1.3],['recover',.5],['death',1.6]]
                for index in shots.size():
                    player.play(shots[index][0])
                    player.seek(shots[index][1],true)
                    player.pause()
                    camera.size=5.0 if bird else 4.5
                    var target=Vector3(0,1.44 if bird else 1.15,0)
                    camera.position=target+Vector3(6,7,-6)
                    camera.look_at(target)
                    await process_frame
                    await RenderingServer.frame_post_draw
                    root.get_texture().get_image().save_png('res://'+id+str(index)+'.png')
            actor.free()
    quit()

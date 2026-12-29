extends SceneTree

func _initialize():
    capture.call_deferred()

func capture():
    change_scene_to_file('res://main.tscn')
    for frame in 100: await process_frame
    var camera = root.get_camera_3d()
    var center = Plane(Vector3.UP,0).intersects_ray(camera.global_position,-camera.global_basis.z)
    camera.size = 48
    for canvas in current_scene.find_children('*','CanvasLayer',true,false): canvas.visible = false
    var args = OS.get_cmdline_user_args()
    var output = args[0]
    args.remove_at(0)
    var poses = ['fly','fly','day_shift','roar','walk','summon']
    for index in args.size():
        var id = args[index]
        var actor = load('res://assets/cultivation-together/creatures/'+id+'/near.scn').instantiate()
        current_scene.add_child(actor)
        actor.global_position = center + Vector3.UP*.12 + camera.global_basis.x*3.5
        actor.rotation.y = atan2(camera.global_basis.z.x,camera.global_basis.z.z)+(0. if index==5 else PI)+[.92,.33,.94,.81,1.28,1.12][index]
        var player = actor.get_node('AnimationPlayer')
        player.play(poses[index])
        player.seek(.91 if index==2 else .28,true)
        player.pause()
        for frame in 5: await RenderingServer.frame_post_draw
        var image = root.get_texture().get_image()
        var point = camera.unproject_position(actor.global_position+Vector3.UP*[3.2,4.1,3.6,1.,1.65,2.2][index])
        print('FRAME ',id,' ',camera.size,' ',image.get_size(),' ',point)
        point *= Vector2(image.get_size())/root.get_visible_rect().size
        if index==1: point.x -= 52
        var width = [620,620,620,216,216,302][index]
        var crop = image.get_region(Rect2(Vector2i(point)-Vector2i(width/2,width/2),Vector2i(width,width)))
        if crop.save_png(output.path_join(id+'.png')) != OK:
            quit(1)
            return
        actor.free()
    quit()

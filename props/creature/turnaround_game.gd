extends SceneTree
func _initialize():
    capture.call_deferred()
func capture():
    change_scene_to_file("res://main.tscn")
    for frame in 100:
        await process_frame
    var camera = root.get_camera_3d()
    if not camera:
        print('NO CAMERA')
        quit(1)
        return
    var center = Plane(Vector3.UP,0).intersects_ray(camera.global_position,-camera.global_basis.z)
    camera.size = 48
    print('CAMERA ',camera.get_path(),center,camera.size)
    for id in OS.get_cmdline_user_args():
        var actor = load('res://assets/cultivation-together/creatures/'+id+'/near.scn').instantiate()
        current_scene.add_child(actor)
        actor.global_position = center + camera.global_basis.x * (-5 if id==OS.get_cmdline_user_args()[0] else 3) + Vector3.UP * .12
        actor.rotate_y(PI)
        actor.get_node('AnimationPlayer').play('idle')
    for frame in 15:
        await RenderingServer.frame_post_draw
    print('CAPTURE SIZE ',camera.size)
    root.get_texture().get_image().save_png('res://turnaround.png')
    quit()

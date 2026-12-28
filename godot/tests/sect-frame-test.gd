extends SceneTree
# Project actual animated landmarks into the studio's unobscured region.
const Frame=preload("res://tools/sect-frame.gd")
var errors:=0
var frames:=0
var margin:=INF

func _initialize() -> void:
    run.call_deferred()

func run() -> void:
    var room=preload("res://atelier.tscn").instantiate()
    root.add_child(room)
    await process_frame
    await process_frame
    var actor=room.actor
    var player: AnimationPlayer=actor.player
    var cam: Camera3D=room.camera
    if not player.has_animation_library("sect"):
        push_error("Missing studio motion pack")
        quit(1)
        return
    player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    actor.set_process(false)
    var size:=root.get_visible_rect().size
    for preset in ["wolf","tiny"]:
        room.select(preset)
        for id in player.get_animation_library("sect").get_animation_list():
            var key: String="sect/"+id
            room.play(key)
            player.pause()
            var clip:=player.get_animation(key)
            var steps:=ceili(clip.length*30.)
            var edge:=INF
            for angle in [.21,1.78,3.35,4.92]:
                actor.rotation.y=angle
                room.stage.update_view()
                for j in steps+1:
                    player.seek(clip.length*j/steps,true)
                    for point in Frame.markers(actor):
                        var uv:=cam.unproject_position(point)
                        edge=minf(edge,minf(minf(uv.x,room.menu.panel.position.x-uv.x),minf(uv.y,size.y-uv.y)))
                    frames+=1
            margin=minf(margin,edge)
            if edge<0.:
                errors+=1
                print("CLIPPED ",preset," ",key," ",edge)
        print("SECT_VIEW ",preset," frames=",frames," margin=",margin," errors=",errors)
    room.free()
    quit(int(errors!=0))

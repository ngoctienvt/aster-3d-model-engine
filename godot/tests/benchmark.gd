extends SceneTree
const Hero = preload("res://character/lyra.tscn")
const Recipe=preload("res://agent/recipe.gd")

func _initialize() -> void:
    bench.call_deferred()

func bench() -> void:
    var world := Node3D.new()
    root.add_child(world)
    var cam := Camera3D.new()
    cam.fov=46.
    cam.current=true
    world.add_child(cam)
    var sun := DirectionalLight3D.new()
    world.add_child(sun)
    sun.look_at(Vector3(.44,-.63,-.88))
    var use_wolf: bool="wolf" in OS.get_cmdline_user_args()
    var use_anime: bool="anime" in OS.get_cmdline_user_args()
    var sets := ["anime-yen","anime","anime-mai"] if use_anime else ["tide","dawn","jade"]
    var actors := []
    for i in 12:
        var a = Hero.instantiate()
        world.add_child(a)
        a.position = Vector3(0 if i==0 else ((i%4)-1.5)*1.36,0,-floorf(i/4.)*1.7)
        var key: String="wolf" if use_wolf else sets[i%3]
        if not Recipe.apply(a,Recipe.resolve("--preset",key)):
            push_error("Cannot load benchmark fixture "+key)
            quit(1)
            return
        a.play_clip("Walk")
        a.player.advance(.06*i)
        a.visible = i==0
        actors.append(a)
    var measures := []
    for n in [1,12]:
        if n==12:
            for i in actors.size():
                actors[i].visible = true
                actors[i].position.x = ((i%4)-1.5)*1.36
        for dist in ([2.46,6.5,15.] if n==1 else [6.5]):
            for threshold in [0.,1.]:
                root.mesh_lod_threshold = threshold
                cam.position = Vector3(0,1.41 if n==1 else 3.18,dist)
                cam.look_at(Vector3(0,.87,-.84 if n>1 else 0))
                for i in 16:
                    await RenderingServer.frame_post_draw
                var started := Time.get_ticks_usec()
                var frames := 60
                for i in frames:
                    await RenderingServer.frame_post_draw
                var elapsed := Time.get_ticks_usec()-started
                var info := {"actors":n,"distance":dist,"threshold":threshold,
                    "ms":snappedf(elapsed/1000./frames,.01),
                    "primitives":int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)),
                    "draw_calls":int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))}
                print("RENDER ",JSON.stringify(info))
                measures.append(info)
                var dest := "res://../results/anime-studio" if use_anime else "res://../shots"
                var out := ProjectSettings.globalize_path(dest+"/bench-%d-%d-%d.png"%[n,int(dist),int(threshold)])
                if root.get_texture().get_image().save_png(out)!=OK:
                    quit(1)
                    return
    var label := "benchmark-anime" if use_anime else ("benchmark-wolf" if use_wolf else "benchmark")
    var file := FileAccess.open(ProjectSettings.globalize_path("res://../logs/"+label+".json"),FileAccess.WRITE)
    if not file:
        push_error("Cannot create "+label+" log")
        quit(1)
        return
    file.store_string(JSON.stringify(measures,"  "))
    file.close()
    world.free()
    quit()

extends SceneTree
const Bake = preload("cultivation-life-combat.gd")
const Kit = preload("cultivation-kit.gd")
const BASE = Bake.BASE
var libs = {}
var tools = {}
var specs = Bake.LIFE.merged(Bake.COMBAT)
var worst = 0.
var hits = {}
func record(event): hits[event]=hits.get(event,0)+1
func _initialize(): run.call_deferred()

func spawn(job,level):
    var actor = load(BASE+job+"/"+level+".scn").instantiate()
    var events = preload("cultivation-motion-events.gd").new()
    events.name = "MotionEvents"
    events.marked.connect(record)
    actor.add_child(events)
    root.add_child(actor)
    var player = actor.get_node("Motion")
    for group in libs: assert(player.add_animation_library(group,libs[group])==OK)
    return actor

func play_at(actor,key,phase):
    var player = actor.get_node("Motion")
    var full = ("life/" if Bake.LIFE.has(key) else "combat/")+key
    player.play(full,.15)
    player.advance(.15)
    player.pause()
    player.seek(phase*specs[key][1],true)
    actor.get_node("Rig").force_update_all_bone_transforms()

func run():
    var args = OS.get_cmdline_user_args()
    for group in ["life","combat"]: libs[group]=load(BASE+"anim_"+group+".res")
    for key in specs:
        var clip=libs["life" if Bake.LIFE.has(key) else "combat"].get_animation(key)
        assert(is_equal_approx(clip.length,specs[key][1]))
        assert((clip.loop_mode==Animation.LOOP_LINEAR)==specs[key][2])
        for track in clip.get_track_count():
            if clip.track_get_type(track)==Animation.TYPE_METHOD: continue
            if specs[key][2]:
                var first=clip.track_get_key_value(track,0)
                var last=clip.track_get_key_value(track,clip.track_get_key_count(track)-1)
                assert(first.is_equal_approx(last))
        if specs[key].size()>4:
            var track=clip.get_track_count()-1
            assert(clip.track_get_key_count(track)==specs[key].size()-5)
            for index in clip.track_get_key_count(track):
                assert(is_equal_approx(clip.track_get_key_time(track,index),specs[key][index+5]))
                assert(clip.track_get_key_value(track,index).method==specs[key][4])
    print("verified lengths, loops and method keys")
    for job in DirAccess.get_directories_at(BASE):
        if not (job.begins_with("disciple_") or job.begins_with("npc_")): continue
        for level in ["near","far"]:
            var actor=spawn(job,level)
            var rig=actor.get_node("Rig")
            for key in specs:
                for rate in [1,2,4]:
                    actor.get_node("Motion").speed_scale=rate
                    play_at(actor,key,.6)
                    actor.get_node("Motion").play()
                    actor.get_node("Motion").advance(specs[key][1]/rate)
                    actor.get_node("Motion").pause()
                for side in ["L","R"]:
                    if key=="quake" and side=="R":continue
                    var start=Vector3.ZERO
                    for frame in 31:
                        var phase=frame/30.
                        play_at(actor,key,phase)
                        var foot=rig.transform*rig.get_bone_global_pose(rig.find_bone("Foot"+side)).origin
                        assert(foot.is_finite())
                        if frame==0:start=foot
                        worst=maxf(worst,start.distance_to(foot))
            print(job," ",level," clips=",specs.size()," slip_m=",worst)
            await process_frame
            actor.free()
    assert(worst<.03)
    print("markers=",hits)
    var doc=GLTFDocument.new()
    var state=GLTFState.new()
    assert(doc.append_from_file(BASE+"hand_weapons.glb",state)==OK)
    var model=doc.generate_scene(state)
    for item in model.get_children():tools[str(item.name)]=item
    var furniture={}
    for prop in ["bed","seat"]:
        var furniture_state=GLTFState.new()
        assert(doc.append_from_file(BASE+"ct_"+prop+".glb",furniture_state)==OK)
        furniture[prop]=doc.generate_scene(furniture_state)
    var camera=Camera3D.new()
    camera.projection=Camera3D.PROJECTION_ORTHOGONAL
    camera.keep_aspect=Camera3D.KEEP_WIDTH
    camera.size=root.size.x/40.
    camera.environment=Environment.new()
    camera.environment.background_mode=Environment.BG_COLOR
    camera.environment.background_color=Color("d4bd8b")
    camera.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
    camera.environment.ambient_light_energy=.55
    root.add_child(camera)
    var sun=DirectionalLight3D.new()
    sun.rotation_degrees=Vector3(-55,-35,0)
    root.add_child(sun)
    var actors=[]
    for index in specs.size():
        var key=specs.keys()[index]
        for frame in 5:
            var actor=spawn("disciple_healer","near")
            var tool=specs[key][3]
            if tool!="": Kit.attach(actor,tools[tool].duplicate(),"hand_l" if tool=="bow" else "hand_r")
            if key in ["sleep","sit_eat","meditate"]: actor.add_child(furniture["bed" if key=="sleep" else "seat"].duplicate())
            var points=[.02,.25,.5,.75,.98]
            if key=="storm":points=[.12,.25,.38,.5,.75]
            if key=="quake":points=[.02,.46,2./3.,.79,.98]
            if key in ["vow","bow_shot"]:points=[.02,.4,.6,.72,.98]
            play_at(actor,key,points[frame])
            actors.append(actor)
    for yaw in ([45,135,225,315] if args[1]=="1" else [45]):
        camera.rotation_degrees=Vector3(-45,yaw,0)
        camera.position=camera.basis.z*48.
        for index in actors.size():
            var col=(index/55)*6+index%5
            var row=(index/5)%11
            actors[index].position=camera.basis*Vector3((col-5)*3.,(5-row)*2.15-.55,0)
        await process_frame
        await process_frame
        await RenderingServer.frame_post_draw
        root.get_texture().get_image().save_png(args[0]+"/"+str(yaw)+".png")
    for prop in furniture.values():prop.free()
    model.free()
    quit()



extends SceneTree
const Bake = preload("cultivation-labor.gd")
const Kit = preload("cultivation-kit.gd")
const BASE = Bake.BASE
var libs = {}
var tools = {}
var specs = Bake.STATE.merged(Bake.WORK)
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
    var full = ("state/" if Bake.STATE.has(key) else "work/")+key
    player.play(full,.15)
    player.advance(.15)
    player.pause()
    player.seek(phase*specs[key][1],true)
    actor.get_node("Rig").force_update_all_bone_transforms()

func run():
    var args = OS.get_cmdline_user_args()
    for group in ["state","work"]: libs[group]=load(BASE+"anim_"+group+".res")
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
                if key not in ["walk","run","carry_walk","carry_person"]:continue
                for side in ["L","R"]:
                    var start=Vector3.ZERO
                    for frame in 31:
                        var phase=frame/30.*(.32 if key=="run" else .5)
                        play_at(actor,key,phase+(.5 if side=="R" else 0.))
                        var foot=rig.transform*rig.get_bone_global_pose(rig.find_bone("Foot"+side)).origin
                        foot.z+=4.5*phase*specs[key][1]
                        if frame==0:start=foot
                        worst=maxf(worst,start.distance_to(foot))
            print(job," ",level," clips=",specs.size()," slip_m=",worst)
            await process_frame
            actor.free()
    print("markers=",hits)
    var doc=GLTFDocument.new()
    var state=GLTFState.new()
    assert(doc.append_from_file(BASE+"hand_tools.glb",state)==OK)
    var model=doc.generate_scene(state)
    for item in model.get_children():tools[str(item.name)]=item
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
            if tool!="": Kit.attach(actor,tools[tool].duplicate(),"hand_r")
            play_at(actor,key,[.04,.29,.46,.6,.84][frame])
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
    model.free()
    quit()


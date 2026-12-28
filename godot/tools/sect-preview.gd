extends SceneTree
const Sect = preload("res://studio/sect-motion.gd")
const STYLES := {
    "caibangbong2":"Cái Bang · Ô Y","caibangquyen-ride3":"Cái Bang · Tịnh Y",
    "conlonthiensu6":"Côn Lôn · Thiên Sư","duonggiacung5":"Dương Môn · Cung Kỵ",
    "duonggiathuong6":"Dương Môn · Thương Kỵ","duongmonamkhi3":"Đường Môn · Ám Khí",
    "minhgiaothanhchien2":"Minh Giáo · Thánh Chiến","minhgiaotranbinh4":"Minh Giáo · Trận Binh",
    "ngamydan5":"Nga My · Tục Gia","ngamykiem4":"Nga My · Phật Gia",
    "ngudoccosu-ride2":"Ngũ Độc · Cổ Sư","ngudoctahiep":"Ngũ Độc · Tà Hiệp",
    "thieulamdao5":"Thiếu Lâm · Tục Gia","thieulamquyennew6":"Thiếu Lâm · Võ Tông",
    "thieulamtruong-ride2":"Thiếu Lâm · Thiền Tông","thuyyenlinhnu4":"Thúy Yên · Linh Nữ",
    "thuyyenvutien5":"Thúy Yên · Vũ Tiên","vodangbut2":"Võ Đang · Tục Gia","vodangkiem2":"Võ Đang · Đạo Gia"
}
const LABELS := {
    "stand":"Đứng","stand 2":"Đứng 2","stand ready":"Thủ thế","stand walk alternate":"Đổi thế",
    "walk":"Đi bộ","walk fast":"Đi nhanh","attack":"Đánh","attack 1":"Đánh 1","attack 2":"Đánh 2",
    "attack 3":"Đánh 3","attack 4":"Đánh 4","attack alternate":"Đánh phụ","attack slam":"Đập mạnh",
    "attack walk stand spin":"Xoay đánh","spell":"Kỹ năng","spell one":"Kỹ năng 1","spell two":"Kỹ năng 2",
    "spell three":"Kỹ năng 3","spell four":"Kỹ năng 4","spell five":"Kỹ năng 5","spell six":"Kỹ năng 6",
    "spell ready":"Tụ lực","spell one ready":"Tụ lực 1","spell slam":"Giáng đòn",
    "spell channel":"Vận công","spell throw":"Phóng chiêu","death":"Gục ngã"
}
const Baker = preload("res://tools/action-baker.gd")
const Recipe = preload("res://agent/recipe.gd")
var dir := ProjectSettings.globalize_path("res://../.build/sect").simplify_path()
var library := AnimationLibrary.new()
var catalog: Dictionary

func _initialize() -> void:
    run.call_deferred()

func run() -> void:
    var args := OS.get_cmdline_user_args()
    var data := Baker.load_data(dir.path_join("motions.json.gz"))
    var rows = JSON.parse_string(FileAccess.get_file_as_string(dir.path_join("catalog.json")))
    if not rows is Dictionary or data.size()!=190:
        push_error("Run forge/sect-motion.py first")
        quit(2)
        return
    catalog=rows
    for key: String in data:
        if not key.is_valid_identifier() or not Baker.valid(data[key]) or not catalog.get(key) is Dictionary:
            push_error("Invalid local clip "+key)
            quit(2)
            return
        var row: Dictionary=catalog[key]
        if not row.get("weapon") in preload("res://character/slots.gd").OPTIONS.weapon or not row.get("name") is String or not row.get("style") is String:
            quit(2)
            return
        if row.has("lift"):
            if not row.lift is Array or row.lift.size()!=data[key].tracks.offset.size():
                quit(2)
                return
            for height in row.lift:
                if not height is float or not is_finite(height) or height<0. or height>.32:
                    quit(2)
                    return
        var action: String=row.name.strip_edges().to_lower().replace(" - "," ")
        if action not in LABELS or row.get("style") not in STYLES:
            push_error("Unknown sect motion "+key)
            quit(2)
            return
        var clip:=Baker.build(key,data[key],false)
        clip.set_meta("style",STYLES[row.style])
        clip.set_meta("label",LABELS[action])
        clip.set_meta("order",LABELS.keys().find(action))
        clip.set_meta("weapon",row.weapon)
        if row.has("lift"):
            clip.set_meta("lift",PackedFloat32Array(row.lift))
        if library.add_animation(key,clip)!=OK:
            quit(2)
            return
    data.clear()
    print("SECT_READY ",library.get_animation_list().size())
    if args==PackedStringArray(["audit-packed"]):
        library=Sect.packed()
        if not library or library.get_animation_list().size()!=190:
            push_error("Missing or incomplete baked sect library")
            quit(1)
            return
    if args.is_empty():
        var room=preload("res://atelier.tscn").instantiate()
        room.actor.ready.connect(Sect.attach.bind(room.actor,library))
        root.add_child(room)
        room.select("wolf")
        room.play("sect/thieulamquyennew6_06_Stand_Loop")
        print("SECT_SELECTED ",room.actor.player.assigned_animation)
        return
    var actor=preload("res://character/lyra.tscn").instantiate()
    root.add_child(actor)
    if not Sect.attach(actor,library):
        quit(1)
        return
    actor.set_process(false)
    actor.player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    if args==PackedStringArray(["bake"]):
        if audit(actor,true)!=0:
            quit(1)
            return
        var status:=ResourceSaver.save(library,Sect.PATH,ResourceSaver.FLAG_COMPRESS)
        if status!=OK:
            push_error("Cannot bake sect library: "+error_string(status))
            quit(1)
            return
        print("SECT_BAKED ",library.get_animation_list().size()," ",Sect.PATH)
        quit()
        return
    if args[0] in ["audit","audit-packed"]:
        quit(audit(actor))
    elif args[0]=="render" and DisplayServer.get_name()!="headless":
        quit(await render(actor))
    else:
        quit(2)

func prepare(actor, preset: String) -> bool:
    return Recipe.apply(actor,Recipe.resolve("--preset",preset)) and actor.equip("offhand","")

func start(actor,key: String) -> bool:
    if not actor.equip("weapon",catalog[key].weapon):
        push_error("Weapon "+key)
        return false
    actor.player.play("sect/"+key,0.)
    actor.player.pause()
    return true

func audit(actor, measure:=false) -> int:
    var rig: Skeleton3D=actor.rig
    var report:={}
    var errors:=0
    for preset in ["wolf","tiny"]:
        if not prepare(actor,preset):
            return 2
        report[preset]={}
        for key in library.get_animation_list():
            if not start(actor,key):
                return 2
            var clip:=library.get_animation(key)
            var steps:=ceili(clip.length*30.)
            var floor_error:=0.
            var previous:={}
            var first:={}
            var seam:=0.
            var jump:=0.
            for j in steps+1:
                actor.player.seek(clip.length*j/steps,true)
                if measure:
                    preload("res://tools/sect-frame.gd").measure(actor,clip)
                var floor_y: float=actor.contacts.floor_height(rig,actor.worn)*rig.scale.y+rig.position.y
                floor_error=maxf(floor_error,-floor_y)
                for id in rig.get_bone_count():
                    var pose:=rig.get_bone_global_pose(id)
                    if rig.get_bone_name(id) in ["Head","Chest","Hips"]:
                        floor_error=maxf(floor_error,-(pose.origin.y*rig.scale.y+rig.position.y))
                    if not pose.is_finite():
                        push_error("Nonfinite "+key)
                        return 1
                    if j==0:
                        first[id]=pose.origin
                    else:
                        jump=maxf(jump,pose.origin.distance_to(previous[id]))
                    if j==steps and clip.loop_mode:
                        seam=maxf(seam,pose.origin.distance_to(first[id]))
                    previous[id]=pose.origin
            if floor_error>.002 or seam>.002:
                errors+=1
            report[preset][key]=[floor_error,seam,jump]
        print("SECT_AUDIT ",preset," ",report[preset].size()," errors=",errors)
    var out:=FileAccess.open(dir.path_join("audit.json"),FileAccess.WRITE)
    if not out:
        return 1
    out.store_line(JSON.stringify(report))
    return int(errors>0)

func render(actor) -> int:
    if not prepare(actor,"wolf"):
        return 2
    var stage=preload("res://studio/stage.gd").new()
    root.add_child(stage)
    stage.setup(actor)
    stage.pivot=.5
    stage.pitch=.05
    stage.set_process(false)
    actor.rotation.y=.58
    var frames:=0
    for key in library.get_animation_list():
        if not start(actor,key):
            return 2
        var clip:=library.get_animation(key)
        var featured:=key in ["thieulamquyennew6_06_Stand_Loop","ngamykiem4_01_Walk_Loop","thieulamquyennew6_02_Attack","vodangkiem2_03_Attack","duonggiathuong6_10_Attack","ngamykiem4_07_Spell","caibangbong2_02_Spell","duongmonamkhi3_01_Spell"]
        var count:=ceili(clip.length*30.) if featured else 3
        for j in count:
            var phase: float=j/float(count) if featured else [.16,catalog[key].peak,.81][j]
            actor.player.seek(phase*clip.length,true)
            stage._process(1./30.)
            await RenderingServer.frame_post_draw
            var image:=root.get_texture().get_image()
            image.resize(480,300,Image.INTERPOLATE_LANCZOS)
            if image.save_jpg(dir.path_join("%s-%03d.jpg"%[key,j]),.96)!=OK:
                return 1
            frames+=1
        print("SECT_RENDER ",key," ",count)
    print("SECT_RENDER_OK ",frames)
    return 0

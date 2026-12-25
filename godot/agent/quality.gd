extends RefCounted
const Batch = preload("res://agent/batch.gd")
const Recipe = preload("res://agent/recipe.gd")
const Exporter = preload("res://agent/exporter.gd")
const Proof = preload("res://agent/proof.gd")
const Compare = preload("res://agent/compare.gd")
const Meter = preload("res://agent/pose-meter.gd")

static func folder(label: String) -> String:
    if OS.has_feature("editor"):
        return ProjectSettings.globalize_path("res://../logs/qa").simplify_path().path_join(label)
    return OS.get_user_data_dir().path_join("qa").path_join(label)

static func parse(raw: PackedStringArray) -> Dictionary:
    var args:=raw.duplicate()
    if args.size()<4 or args[0]!="--qa" or not Recipe.safe_label(args[1]):
        return {}
    var force:=args[-1]=="--force"
    if force:
        args.resize(args.size()-1)
    var area:="auto"
    if args[-2]=="--focus":
        area=args[-1]
        if area!="auto" and area not in Proof.VIEWS:
            return {}
        args.resize(args.size()-2)
    args[0]="--name"
    var recipe:=Batch.specification(args)
    if recipe.is_empty():
        return {}
    return {"spec":recipe,"label":args[1],"focus":area,"force":force}

static func run(room, args: PackedStringArray) -> int:
    var start:=Time.get_ticks_msec()
    var request:=parse(args)
    var actor=room.actor
    if request.is_empty() or not Recipe.apply(actor,request.spec):
        push_error("Invalid QA request. Use --qa id --preset tide [--height 160] [--seed 17] [--focus face] [--force]")
        return 2
    var dest:=folder(request.label)
    if DirAccess.make_dir_recursive_absolute(dest)!=OK:
        push_error("Could not create QA folder")
        return 1
    var headless:=DisplayServer.get_name()=="headless"
    var summary:={"case":request.label,"images":0,"pixels":0,"status":"measured"}
    var report:={"input":request.spec}
    if not Exporter.check(actor,request.spec.outfit):
        report.issues=["rig, equipment or material mismatch"]
    else:
        report.metrics=Meter.new().measure(actor)
        report.issues=report.metrics.issues
        summary.height_cm=report.metrics.height_cm
        if actor.worn.head.name=="wolf":
            summary.top_with_ears_cm=report.metrics.top_with_ears_cm
        summary.foot_mm=report.metrics.worst_foot_mm
        summary.samples=report.metrics.frames
        summary.triangles=0
        for item in actor.worn.values():
            summary.triangles+=item.mesh.get_meta("near_triangles",0)
    if report.issues.is_empty() and not headless:
        room.get_window().size=Vector2i(448,448)
        await room.get_tree().process_frame
        await visuals(room,request,report,summary,dest)
    if not report.issues.is_empty():
        summary.status="failed"
        summary.issues=report.issues
    summary.ms=Time.get_ticks_msec()-start
    report.summary=summary
    if not Compare.write(dest.path_join("report.json"),report):
        push_error("Cannot write QA report")
        return 1
    print("QA ",JSON.stringify(summary))
    return 0 if report.issues.is_empty() else 1

static func visuals(room, request: Dictionary, report: Dictionary, summary: Dictionary, dest: String) -> void:
    var now:=Compare.fingerprint(room.actor,room.get_viewport().get_texture().get_size())
    var index_path:=dest.path_join("render.json")
    var index:=Compare.read_index(index_path)
    var old: Dictionary=index.get("state",{}) if index.get("state") is Dictionary else {}
    var area: String=request.focus
    if area=="auto":
        area=Compare.area(old,now)
        if area=="":
            area=index.get("last","overview") if index.get("last") in Proof.VIEWS else "overview"
    var file:=dest.path_join(area+".png")
    var key:=JSON.stringify(now).sha256_text()
    var records: Dictionary=index.get("views",{}) if index.get("views") is Dictionary else {}
    var previous: Dictionary=records.get(area,{}) if records.get(area) is Dictionary else {}
    var available: bool=FileAccess.file_exists(file) and previous.get("sha") is String and previous.get("sha")==FileAccess.get_sha256(file)
    report.sheet=file
    report.views=Proof.VIEWS[area]
    summary.focus=area
    if not request.force and available and previous.get("key") is String and previous.get("key")==key:
        summary.status="cached"
    else:
        var current:=await Proof.render(room,area)
        if not current:
            report.issues.append("empty render")
            return
        var delta:={}
        if available:
            delta=Compare.difference(Image.load_from_file(file),current,dest.path_join(area+"-change.png"))
            report.comparison=delta
            summary.changed_pct=delta.get("changed_pct")
        if current.save_png(file)!=OK:
            report.issues.append("cannot save preview")
            return
        records[area]={"key":key,"sha":FileAccess.get_sha256(file)}
        if delta.get("changed_pixels",-1)==0:
            summary.status="unchanged"
        else:
            summary.status="review"
            summary.images=1
            var show_pair: bool=delta.has("pair") and delta.changed_pct<4.
            summary.image=delta.pair if show_pair else file
            summary.pixels=Proof.SIZE*Proof.SIZE*(2 if show_pair else 4)
            if show_pair:
                summary.tile=report.views[delta.tile]
    if not Compare.write(index_path,{"last":area,"state":now,"views":records}):
        report.issues.append("cannot save render index")

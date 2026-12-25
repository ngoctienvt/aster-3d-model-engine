extends SceneTree
const Recognise=preload("res://agent/recognise.gd")
const Vision=preload("res://agent/vision.gd")
const Slots=preload("res://character/slots.gd")

func _initialize() -> void:
    run.call_deferred()

func run() -> void:
    var failed:=false
    var tested:=0
    var correct:=0
    for label in ["reference","jade-full","warden-full","magus-full","page-full","tide-full","ranger-full","scout-full","tiny-full","dawn-full","sage-full"]:
        var file := ProjectSettings.globalize_path("res://../shots/"+label+".png")
        if not FileAccess.file_exists(file):
            push_error("Run --capture gallery quick first, missing "+label)
            failed=true
            continue
        var img:=Vision.load_image(file)
        if Vision.Reference.varied(img):
            img.resize(240,300,Image.INTERPOLATE_BILINEAR)
            Vision.Reference.matte(img).save_png(ProjectSettings.globalize_path("res://../shots/mask-"+label+".png"))
        var pred:=Recognise.make(file)
        if pred.is_empty():
            push_error("No result "+label)
            failed=true
            continue
        var gear: Dictionary=pred.outfit
        print("IMAGE ",label," top=",gear.top," hair=",gear.hair," weapon=",gear.weapon," offhand=",gear.offhand,
            " head=",snappedf(pred.image_cues.get("head_fill",0.),.01)," folds=",pred.image_cues.get("folding_fan",false)," mode=",pred.mode)
        if label.ends_with("-full"):
            var wanted:=Slots.outfit(label.trim_suffix("-full"))
            for slot in ["hair","top","weapon","offhand"]:
                tested+=1
                if gear[slot]==wanted[slot]:
                    correct+=1
                else:
                    print("DIFFERENCE ",label," ",slot," ",gear[slot]," vs ",wanted[slot])
        if not Slots.valid(gear) or (label not in ["jade-full"] and pred.image_cues.get("folding_fan",false)):
            failed=true
    for file in OS.get_cmdline_user_args():
        var pred:=Recognise.make(file)
        print("INPUT ",JSON.stringify(pred))
        var original:=Vision.load_image(file)
        original.resize(240,320,Image.INTERPOLATE_BILINEAR)
        Vision.Reference.matte(original).save_png(ProjectSettings.globalize_path("res://../shots/mask-external.png"))
        if pred.is_empty() or pred.outfit.offhand!="fan" or pred.outfit.weapon!="":
            failed=true
        if pred.outfit.hair!="buns" or pred.outfit.skirt!="lotus":
            failed=true
    if tested!=40 or correct<36:
        failed=true
    print("IMAGE_COMPLETE ",correct,"/",tested," failed=",failed)
    quit(1 if failed else 0)

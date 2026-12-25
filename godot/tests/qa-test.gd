extends SceneTree
const Quality:=preload("res://agent/quality.gd")
const Compare:=preload("res://agent/compare.gd")
const Recipe:=preload("res://agent/recipe.gd")
const Batch:=preload("res://agent/batch.gd")
const Hero:=preload("res://character/lyra.tscn")
var failures:=0
var count:=0

func expect(ok: bool, what: String) -> void:
    count+=1
    if not ok:
        push_error(what)
        failures+=1

func _initialize() -> void:
    run.call_deferred()

func run() -> void:
    for arg in ["--qa","--qa id --force","--qa id --focus face","--qa ../foo --preset wolf",
        "--qa con --preset wolf","--qa a --preset unknown","--qa id --preset wolf --focus neck",
        "--qa id --preset wolf --height 12","--qa id --preset wolf --height NaN",
        "--qa id --preset wolf --seed -1","--qa id --preset wolf --seed 2147483648",
        "--qa id --preset wolf --force --seed 2","--qa id --preset wolf --height 89 --height 82",
        "--qa id --preset wolf --seed 1 --seed 2","--qa id --preset wolf --focus face --focus hands"]:
        expect(Quality.parse(arg.split(" ")).is_empty(),"accepted invalid arguments "+arg)
    var args:=Quality.parse("--qa q01 --preset wolf --seed 42 --height 176 --focus face --force".split(" "))
    expect(args.get("force",false) and args.get("focus")=="face" and args.spec.identity_seed==42,"QA switches")
    var catalog:=Batch.catalog()
    expect("wolf" in catalog.presets and "back" in catalog.qa_focus,"catalog")
    expect(catalog.image_labels.has("hair"),"classifier hair choices")
    for item in catalog.image_labels.hair:
        expect(item in catalog.slots.hair,"image class missing from catalog")
    for key in ["tai","nho"]:
        var sample:=Recipe.resolve("--text","Sói con 8 tuổi cao 85 cm" if key=="nho" else "Sói cao tuổi")
        expect(sample.outfit.head=="wolf" and sample.outfit.hair=="mane","age lost species")
        if key=="nho":
            expect(sample.outfit.weapon=="" and sample.outfit.top!="" and sample.outfit.skirt!="","child outfit")
    var hero=Hero.instantiate()
    root.add_child(hero)
    expect(Recipe.apply(hero,args.spec),"apply")
    var size:=Vector2i(448,448)
    var old:=Compare.fingerprint(hero,size)
    expect(Compare.area({},old)=="overview","first run")
    expect(Compare.area(old,Compare.fingerprint(hero,size))=="","stable render")
    var regions:={"iris":"face","head":"face","Cranium":"body","Legs":"body","Build":"body",
            "gold":"outfit","fabric":"outfit","neck":"back","tail":"back","weapon":"hands",
            "offhand":"hands","boots":"outfit","body":"body","library":"overview"}
    for field in regions:
        var now:=old.duplicate()
        now[field]=.19 if field in ["Cranium","Legs","Build"] else "different"
        expect(Compare.area(old,now)==regions[field],"focus "+field)
    var malformed:=old.duplicate()
    malformed.Build="oops"
    expect(Compare.area(malformed,old)=="body","malformed cached value")
    hero.equip("weapon","staff")
    expect(Compare.area(old,Compare.fingerprint(hero,size))=="hands","changing a real weapon")
    hero.equip("neck","")
    expect(Compare.area(old,Compare.fingerprint(hero,size))=="overview","multiple changes")
    hero.free()
    print("QA_TEST_COMPLETE checked=",count," failed=",failures)
    quit(1 if failures else 0)

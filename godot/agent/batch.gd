extends RefCounted
const Recipe := preload("res://agent/recipe.gd")
const Exporter := preload("res://agent/exporter.gd")
const Slots := preload("res://character/slots.gd")
const Stature := preload("res://character/stature.gd")

const GUIDE := """Aster Atelier | Godot 4.8 | Modular stylized 3D characters
Run local generation and review in Godot. A successful measurement is not art approval.
Use from the project root with the console build of Godot 4.8.
  godot --headless --path godot -- --catalog
  godot --path godot -- --show wolf
  godot --headless --path godot -- --qa case-name --preset wolf
  godot --path godot -- --qa case-name --preset wolf --focus face
  godot --path godot -- --name example --text "Snow wolf with scarf"
Inputs for --qa or --name
  --preset id | --text description | --image absolute-file | --recipe absolute-file
  [--height cm] [--seed integer]   QA also accepts [--focus area] [--force]
Start with docs/README.md, then docs/agent-guide.md.
For reusable fixes and regression checks see docs/improve-engine.md.
Use the scene with the matching res://character/ folder.
"""

static func catalog() -> Dictionary:
    var presets: Dictionary = {}
    for key in Slots.PRESETS:
        presets[key]=Recipe.resolve("--preset",key)
    return {"slots":Slots.OPTIONS,"presets":presets,"dyes":Slots.DYES,"height_cm":[Stature.MIN_CM,Stature.MAX_CM],
        "seed_range":[0,2147483647],"body_parameters":Stature.KEYS,"child_choices":Slots.CHILD_OPTIONS,
        "orientation":"+Y up, +Z forward","unit":"metre","godot":"4.8",
        "animations":preload("res://character/actions.gd").description(load("res://character/parts/motion.res")),
        "studio_animations":preload("res://studio/sect-motion.gd").description(),
        "input_modes":["preset","text","image","recipe"],
        "qa_focus":["auto"]+preload("res://agent/proof.gd").VIEWS.keys(),
        "image_labels":preload("res://agent/recognise.gd").image_choices(),
        "image_classifier_labels":preload("res://agent/recognise.gd").trained_choices(),
        "image_region_labels":preload("res://agent/anime-cues.gd").LABELS,
        "guide":"docs/README.md","output":folder("")}

static func specification(args: PackedStringArray) -> Dictionary:
    if args.size() not in [4,6,8] or args[0]!="--name" or not Recipe.safe_label(args[1]):
        return {}
    var recipe := Recipe.resolve(args[2],args[3])
    if recipe.is_empty():
        return {}
    var used:={}
    var original: Dictionary=recipe.proportions.duplicate()
    var design: Dictionary=recipe.get("design",{})
    for i in range(4,args.size(),2):
        var option:=args[i]
        var value:=args[i+1]
        if option in used:
            return {}
        used[option]=true
        match option:
            "--height":
                if Recipe.Design.frozen(design,"Height"):
                    return {}
                var number:=value.to_float()
                if not value.is_valid_float() or not is_finite(number) or number<Stature.MIN_CM or number>Stature.MAX_CM:
                    return {}
                recipe.proportions.Height=snappedf(number,.1)
                recipe.height_source="override"
            "--seed":
                if value.length()>10 or not value.is_valid_int() or value.to_int()<0 or value.to_int()>2147483647:
                    return {}
                recipe.identity_seed=value.to_int()
                recipe.proportions=preload("res://agent/identity.gd").generate(recipe.proportions,value.to_int())
                for field in recipe.proportions.keys():
                    if field not in original and Recipe.Design.frozen(design,field):
                        recipe.proportions.erase(field)
            _:
                return {}
    return recipe

static func folder(label: String) -> String:
    if OS.has_feature("editor"):
        return ProjectSettings.globalize_path("res://../results/").simplify_path().path_join(label)
    return OS.get_user_data_dir().path_join("outfits").path_join(label)

static func run(actor, args: PackedStringArray, studio: Node = null) -> int:
    if args==PackedStringArray(["--help"]):
        print(GUIDE)
        return 0
    if args==PackedStringArray(["--catalog"]):
        print(JSON.stringify(catalog()))
        return 0
    var spec := specification(args)
    if spec.is_empty():
        push_error("Expected --name <slug> and --text, --image, --recipe or --preset, optionally --height 60..225 and --seed <integer>")
        return 2
    if not Recipe.apply(actor,spec):
        push_error("Invalid input, colour, shape or outfit")
        return 2
    print("ASSEMBLE ",Time.get_ticks_msec()," ms ",JSON.stringify(spec))
    var out := folder(args[1])
    if not Exporter.save(actor,out,spec):
        return 1
    if studio and DisplayServer.get_name()!="headless":
        if not await portraits(studio,out):
            return 1
    print("ASSEMBLY_OK ",out)
    return 0

static func portraits(studio: Node, out: String) -> bool:
    var hero = studio.actor
    studio.stage.pivot = .5
    studio.stage.set_process(false)
    studio.stage.update_view()
    hero.set_process(false)
    hero.player.play("Idle")
    hero.player.pause()
    hero.player.seek(.77,true)
    for shot: String in ["front","portrait","back"]:
        var face := shot=="portrait"
        hero.rotation.y = 2.84 if shot=="back" else (.28 if face else .104)
        studio.stage.zoom = .95 if face else 0.
        studio.stage.update_view()
        for i in 4:
            await RenderingServer.frame_post_draw
        var image := studio.get_viewport().get_texture().get_image()
        if image==null or image.is_empty() or image.save_png(out.path_join(shot+".png"))!=OK:
            push_error("Missing "+shot)
            return false
    return true

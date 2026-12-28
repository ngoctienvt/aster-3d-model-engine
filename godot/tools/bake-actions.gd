extends SceneTree
const Baker = preload("res://tools/action-baker.gd")
func _initialize() -> void:
    var args := OS.get_cmdline_user_args()
    var library := AnimationLibrary.new()
    var path := "res://character/parts/motion.res"
    if args.is_empty():
        library=preload("res://tools/motion.gd").library()
        if library.get_animation_list().size()<87:
            push_error("Incomplete library")
            quit(1)
            return
    elif args.size()==1 and args[0].ends_with(".json.gz"):
        path=ProjectSettings.globalize_path("res://../.build/local-motion.res").simplify_path()
        var input := Baker.load_data(args[0])
        for key in input:
            if not String(key).is_valid_identifier() or not Baker.valid(input[key]):
                push_error("Invalid motion name or tracks: "+key)
                quit(2)
                return
            library.add_animation(key,Baker.build(key,input[key],false))
    else:
        quit(2)
        return
    if library.get_animation_list().is_empty() or ResourceSaver.save(library,path,ResourceSaver.FLAG_COMPRESS)!=OK:
        quit(1)
        return
    print("BAKED ",library.get_animation_list().size()," ",path)
    quit()

extends "res://tools/bake.gd"
# Bake only the named pieces and the ink maps: --script res://tools/bake_ink.gd -- maps ink-head jian
func bake() -> void:
    for key in OS.get_cmdline_user_args():
        if key=="maps":
            for label in ["face-open","face-closed","mountain","bamboo"]:
                var image := Image.load_from_file(ProjectSettings.globalize_path("res://../logs/ink-"+label+".png"))
                if image==null:
                    push_error("Run forge/ink_tex.py first: "+label)
                    quit(1)
                    return
                image.convert(Image.FORMAT_RGBA8 if label.begins_with("face") else Image.FORMAT_RGB8)
                image.generate_mipmaps()
                if ResourceSaver.save(ImageTexture.create_from_image(image),"res://character/complexion/ink-"+label+".res",ResourceSaver.FLAG_COMPRESS)!=OK:
                    quit(1)
                    return
        elif not convert_piece(key):
            push_error("Part did not pass rig validation: "+key)
            quit(1)
            return
    print("INK_BAKED ",parts)
    if rig:
        rig.free()
    quit()

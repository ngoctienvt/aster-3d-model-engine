extends SceneTree
# Bake procedural chibi face and Hanfu brocade maps into compressed Texture2D resources.

func _bake_one(src: String, dst: String) -> bool:
    var image := Image.new()
    if image.load(ProjectSettings.globalize_path(src)) != OK or image.get_size() != Vector2i(1024, 1024) or image.get_format() != Image.FORMAT_RGBA8:
        push_error("Expected 1024x1024 RGBA8 map at " + src)
        return false
    image.generate_mipmaps()
    if DirAccess.make_dir_recursive_absolute(dst.get_base_dir()) != OK:
        push_error("Could not create destination dir for " + dst)
        return false
    if ResourceSaver.save(ImageTexture.create_from_image(image), dst, ResourceSaver.FLAG_COMPRESS) != OK:
        push_error("Could not save texture " + dst)
        return false
    print("TEX_BAKED ", dst)
    return true

func _initialize() -> void:
    var ok := _bake_one("res://../logs/xian-face.png", "res://character/complexion/xian-face.res")
    ok = _bake_one("res://../logs/xian-robe.png", "res://character/complexion/xian-robe.res") and ok
    quit(0 if ok else 1)

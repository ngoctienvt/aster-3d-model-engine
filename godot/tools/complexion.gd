extends SceneTree
# Run against an isolated character project. Embed the texture into exported scenes.
func _initialize() -> void:
    var image := Image.new()
    if image.load(ProjectSettings.globalize_path("res://../logs/complexion.png"))!=OK or image.get_size()!=Vector2i(768,1024) or image.get_format()!=Image.FORMAT_RGBA8:
        push_error("Expected a 768 x 1024 RGBA map from forge/complexion.py")
        quit(1)
        return
    image.generate_mipmaps()
    var path := preload("res://character/paint.gd").COMPLEXION
    if DirAccess.make_dir_recursive_absolute(path.get_base_dir())!=OK or ResourceSaver.save(ImageTexture.create_from_image(image),path,ResourceSaver.FLAG_COMPRESS)!=OK:
        push_error("Could not save the portrait map")
        quit(1)
        return
    print("COMPLEXION_BAKED ",path)
    quit()

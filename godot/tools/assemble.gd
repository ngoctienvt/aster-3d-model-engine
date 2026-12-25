extends SceneTree
const Hero = preload("res://character/lyra.tscn")
const Batch = preload("res://agent/batch.gd")

func _initialize() -> void:
    run.call_deferred()

func run() -> void:
    var actor = Hero.instantiate()
    root.add_child(actor)
    var status: int = await Batch.run(actor,OS.get_cmdline_user_args())
    actor.free()
    quit(status)

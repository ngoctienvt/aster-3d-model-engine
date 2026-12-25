extends RefCounted
const UI = preload("res://studio/ui-kit.gd")
const Hero = preload("res://character/lyra.tscn")
const Recipe = preload("res://agent/recipe.gd")
const Stature = preload("res://character/stature.gd")
const ROW := [
    ["tiny",-2.12,"Tí hon"],["page",-1.33,"Học việc"],["magus",-.27,"Pháp sư"],
    ["tide",.89,"Triều lam"],["scout",2.03,"Trinh sát"]
]

static func render(room: Node3D, prefix: String) -> void:
    var root := room.get_tree()
    var stage = room.stage
    stage.platform.hide()
    room.actor.hide()
    var camera: Camera3D = room.camera
    camera.set_orthogonal(2.96,.05,10.)
    camera.position = Vector3(0,1.132,5.)
    camera.rotation = Vector3.ZERO
    var size := room.get_viewport().get_visible_rect().size
    var unit := size.y/camera.size
    var base := camera.unproject_position(Vector3.ZERO)
    var board := CanvasLayer.new()
    board.layer = -1
    room.add_child(board)
    var area := Control.new()
    board.add_child(area)
    area.theme = UI.theme()
    area.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    for n in 10:
        var y := base.y-unit*n*.25
        var stripe := ColorRect.new()
        stripe.color = Color("e7c79599" if n==0 else "bccddd26")
        area.add_child(stripe)
        stripe.position = Vector2(85,y)
        stripe.size = Vector2(size.x-145,2. if n==0 else 1.)
        var tag := UI.label(area,str(25*n),15,UI.FAINT)
        tag.position = Vector2(39,y-11.)
    var title := UI.label(area,"A S T E R    /    A T E L I E R       •       CHIỀU CAO   (cm)",18,UI.GOLD,true)
    title.position = Vector2(37,27)
    for row in ROW:
        var actor = Hero.instantiate()
        room.add_child(actor)
        var look := Recipe.resolve("--preset",row[0])
        if row[0]=="scout":
            look.proportions.Height = 225.
            look.outfit.weapon = ""
        if not Recipe.apply(actor,look):
            root.quit(1)
            return
        actor.position.x = row[1]
        actor.rotation.y = .21
        actor.set_process(false)
        actor.player.play("Idle")
        actor.player.pause()
        actor.player.seek(.72,true)
        var x := base.x+float(row[1])*unit
        var cm := Stature.height(look.proportions)
        var number := UI.label(area,(String.num(cm,0 if is_equal_approx(cm,roundf(cm)) else 1)+" cm").replace(".",","),25,UI.CYAN,true)
        var name_tag := UI.label(area,row[2],17,UI.PALE)
        number.position = Vector2(x-number.get_combined_minimum_size().x*.5,base.y+7)
        name_tag.position = Vector2(x-name_tag.get_combined_minimum_size().x*.5,base.y+41)
    for i in 6:
        await RenderingServer.frame_post_draw
    var img := room.get_viewport().get_texture().get_image()
    var err := img.save_png(prefix+"height.png")
    print("LINEUP rendered ",img.get_size()," status=",err)
    root.quit(err)

extends RefCounted

static func capture(room: Node3D) -> void:
    var tree := room.get_tree()
    var path := ProjectSettings.globalize_path("res://../shots/")
    for view in ["tiny","page","tide","wolf","portrait","sculpt","body","warden","parts","wings","long","mage","create"]:
        if room.parts.expanded:
            room.explode()
        room.stage.fixed_scale=false
        room.frame(0)
        room.actor.rotation.y=.16
        room.menu.show_tab("face")
        match view:
            "tiny","page","tide": room.select(view)
            "wolf":
                room.select("wolf")
                room.menu.show_tab("gear")
                room.actor.rotation.y=.47
            "portrait":
                room.select("jade")
                room.frame(2)
            "sculpt":
                room.select("tide")
                room.reshape({"Bridge":.71,"Brows":.35,"Smile":.6,"Spacing":-.48,"Mouth":.71,"Chin":.31})
                room.menu.show_tab("sculpt")
                room.actor.rotation.y=.61
                room.frame(2)
            "body":
                room.select("scout")
                room.menu.show_tab("body")
            "warden","parts":
                room.select("warden")
                room.menu.show_tab("gear")
                if view=="parts":
                    room.explode()
            "wings":
                room.select("dawn")
                room.actor.equip("back","wings")
                room.actor.rotation.y=2.96
                room.menu.show_tab("gear")
            "long":
                room.select("tide")
                room.actor.equip("back","wings")
                room.actor.rotation.y=3.08
                room.menu.show_tab("gear")
            "mage":
                room.select("sage")
                room.menu.show_tab("outfit")
            "create": room.open_input()
        room.menu.refresh()
        room.parts.blend=1. if room.parts.expanded else 0.
        room.stage.spread=room.parts.blend
        room.stage.zoom=room.stage.target_zoom
        room.actor.player.play("Idle")
        room.actor.player.pause()
        room.actor.player.seek(.68,true)
        room.actor.set_process(false)
        room.actor.blink(0.)
        for i in 6:
            await RenderingServer.frame_post_draw
        var img := room.get_viewport().get_texture().get_image()
        if img.save_png(path+"studio-"+view+".png")!=OK:
            tree.quit(1)
            return
    print("STUDIO_REVIEW_OK")
    tree.quit()

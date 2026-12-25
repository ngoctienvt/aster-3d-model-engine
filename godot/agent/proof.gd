extends RefCounted
# Four fixed views at a predictable scale. The source viewport is never sent to the agent.
const SIZE:=256
const VIEWS:={
    "overview":["front","portrait","side","rear"],
    "face":["portrait","quarter","profile","blink"],
    "hands":["right","right_inner","left","left_inner"],
    "body":["front","side","rear","stride"],
    "outfit":["chest","waist","boots","rear"],
    "back":["rear","harness","side_back","turn"],
    "motion":["stride","pass","step_side","salute"]
}

static func focus(room, view: String) -> void:
    var hero=room.actor
    var stage=room.stage
    var rig: Skeleton3D=hero.rig
    var cam: Camera3D=room.camera
    var h: float=hero.Stature.height(hero.proportions)/173.3
    var clip:="Idle"
    var phase:=.17
    var yaw:=.08
    match view:
        "quarter": yaw=.77
        "side","profile","side_back": yaw=1.49
        "rear": yaw=3.08
        "harness": yaw=2.64
        "blink": yaw=.23
        "stride","pass","step_side","turn":
            clip="Walk"
            phase=.0 if view=="stride" else .215
            yaw={"stride":.22,"pass":-.31,"step_side":1.52,"turn":-2.25}[view]
        "salute":
            clip="Salute"
            phase=.42
    hero.rotation.y=yaw
    hero.player.play(clip)
    hero.player.pause()
    hero.player.seek(hero.player.current_animation_length*phase,true)
    rig.force_update_all_bone_transforms()
    hero.blink(1. if view=="blink" else 0.)
    stage.zoom=0.
    stage.update_view()
    var target:=Vector3.ZERO
    var offset:=Vector3.ZERO
    match view:
        "portrait","quarter","profile","blink":
            target=hero.transform*rig.transform*(rig.get_bone_global_pose(rig.find_bone("Head"))*Vector3(0,.088,.022))
            offset=Vector3(0,.015,1.152)*rig.scale.y*hero.Stature.head_ratio(hero.proportions)
            if hero.worn.head.name=="wolf":
                target.y+=.043*rig.scale.y
                offset*=1.29
        "right","right_inner","left","left_inner":
            var s:=-1. if view.begins_with("right") else 1.
            var bone:="WristR" if s<0 else "WristL"
            target=hero.transform*rig.transform*(rig.get_bone_global_pose(rig.find_bone(bone))*Vector3(-s*.018,-.072,.02))
            offset=Vector3(.41*s,-.21,.59)*h
            if view.ends_with("_inner"):
                offset=Vector3(-s*.18,-.19,-.54)*h
        "chest","waist","boots","harness","side_back":
            var y: float={"chest":1.239,"waist":.873,"boots":.314,"harness":1.274,"side_back":1.251}[view]
            target=Vector3(0,y*h,0)
            offset=Vector3(0.,.09,2.85)*h
        _:
            return
    cam.position=target+offset
    cam.look_at(target)

static func render(room, group: String) -> Image:
    var sheet:=Image.create(2*SIZE,2*SIZE,false,Image.FORMAT_RGB8)
    room.actor.set_process(false)
    room.stage.set_process(false)
    room.stage.pivot=.5
    room.get_viewport().mesh_lod_threshold=.1
    for i in 4:
        focus(room,VIEWS[group][i])
        for frame in 3:
            await RenderingServer.frame_post_draw
        var image: Image=room.get_viewport().get_texture().get_image()
        if image==null or image.is_empty():
            return null
        image.convert(Image.FORMAT_RGB8)
        image.resize(SIZE,SIZE,Image.INTERPOLATE_LANCZOS)
        sheet.blit_rect(image,Rect2i(0,0,SIZE,SIZE),Vector2i(i%2,i>>1)*SIZE)
    return sheet

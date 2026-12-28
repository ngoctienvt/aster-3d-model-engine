extends Node3D
const LIGHTS := [
    [Vector3(-.48,.64,.58), Color("72b7c4")],
    [Vector3(.65,.26,.64), Color("ed9961")],
    [Vector3(-.55,.39,-.76), Color("8995ec")],
]
const Stature = preload("res://character/stature.gd")
var hero: Node3D
var camera := Camera3D.new()
var sun := DirectionalLight3D.new()
var bounce := DirectionalLight3D.new()
var sky := ShaderMaterial.new()
var platform := MeshInstance3D.new()
var fixed_scale := false
var floor_paint := ShaderMaterial.new()
var sun_index := 0
var target_zoom := 0.
var zoom := 0.
var pitch := .065
var pan := 0.
var spin := false
var pivot := .39
var tilt := 0.
var spread := 0.
var split := false

func setup(subject: Node3D) -> void:
    hero = subject
    add_child(camera)
    camera.current = true
    camera.fov = 21.
    camera.near = .025
    var env := WorldEnvironment.new()
    env.environment = Environment.new()
    env.environment.background_mode = Environment.BG_CANVAS
    env.environment.background_canvas_max_layer = -2
    add_child(env)
    var layer := CanvasLayer.new()
    layer.layer = -2
    add_child(layer)
    var backdrop := ColorRect.new()
    layer.add_child(backdrop)
    backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    backdrop.mouse_filter = Control.MOUSE_FILTER_IGNORE
    sky.shader = preload("res://studio/sky.gdshader")
    backdrop.material = sky
    var plane := PlaneMesh.new()
    plane.size = Vector2(2.24,2.24)
    platform.mesh = plane
    floor_paint.shader = preload("res://studio/dais.gdshader")
    platform.material_override = floor_paint
    platform.position.y = -.003
    add_child(platform)
    add_child(sun)
    sun.shadow_enabled = true
    sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
    sun.directional_shadow_max_distance = 12.
    sun.shadow_bias = .018
    sun.shadow_normal_bias = .65
    sun.shadow_blur = .52
    add_child(bounce)
    bounce.light_energy = .47
    bounce.light_color = Color("9fcbff")
    bounce.look_at(Vector3(-.8,-.47,1.))
    lighting(0)
    update_view()

func lighting(index: int) -> void:
    sun_index = posmod(index,LIGHTS.size())
    hero.set_key_light(LIGHTS[sun_index][0])
    sun.look_at(-LIGHTS[sun_index][0],Vector3.UP)
    sun.light_color = [Color("ffe9d2"),Color("ffc286"),Color("91b9ff")][sun_index]
    sun.light_energy = [1.17,1.66,2.39][sun_index]
    bounce.light_color = [Color("a4d9ff"),Color("e3a5fc"),Color("fecbca")][sun_index]
    sky.set_shader_parameter("sky_tint",LIGHTS[sun_index][1])

func frame(amount: float) -> void:
    target_zoom = clampf(amount,0.,1.)
    pan = 0.
    tilt = 0.

func update_view() -> void:
    var size := get_viewport().get_visible_rect().size
    var ratio := size.x/size.y
    sky.set_shader_parameter("ratio",ratio)
    sky.set_shader_parameter("pivot",pivot)
    var yaw := atan((.5-pivot)*ratio*2.*tan(deg_to_rad(camera.fov*.5)))
    var profile: Dictionary = hero.proportions
    var height := Stature.height(profile)*.01
    var scale_y := height/1.733
    platform.scale = Vector3.ONE*scale_y
    var head: float = Stature.head_ratio(profile)*hero.rig.scale.y
    var eye_y := height-.139*head-.007*scale_y
    var factor := (1.-exp(-2.4*zoom))/.90928
    var ease := smoothstep(0.,1.,spread)
    var gear: Dictionary = hero.equipment()
    if gear.head=="wolf":
        eye_y+=.047*head
    var reach := bounds(gear)
    var open_width := maxf(.2,ratio*minf(1.,pivot*2.))
    var full := maxf(5.64*scale_y,reach.y*scale_y*5.93/open_width)
    if gear.weapon in ["staff","halberd","greatsword"] and hero.player.current_animation=="Salute":
        full *= 1.33
    # One measured envelope per move avoids zooming in and out on each swing.
    var full_aim:=.864
    if String(hero.player.assigned_animation).begins_with("sect/") and not fixed_scale:
        var action: Animation=hero.player.get_animation(hero.player.assigned_animation)
        var span: Vector2=action.get_meta("view_span",Vector2.ZERO)
        if span!=Vector2.ZERO:
            reach.x=0.
            var radius:=span.x+.065
            var half_fov:=tan(deg_to_rad(camera.fov*.5))
            full_aim=maxf(full_aim,span.y*.47)
            # At the side of a swing the weapon is already near maximum X.
            # Only vertical framing needs the full allowance for depth.
            var horizontal:=radius*1.04/(half_fov*open_width)+.14
            var vertical:=(span.y*.5+.04)/half_fov+radius*.86
            full=maxf(full,scale_y*maxf(horizontal,vertical))
    var distance := full*pow((1.49 if gear.head=="wolf" else 1.18)*head/full,zoom)
    var aim := lerpf(full_aim*scale_y,eye_y,factor)+pan*scale_y
    var split_reach := 15.6 if gear.weapon in ["greatsword","saber","hammer"] else 14.1
    distance = lerpf(distance,maxf(8.96,split_reach/open_width)*scale_y,ease)
    if fixed_scale and not split and zoom<.001:
        distance = maxf(7.31,full)
        aim = 1.12
    if gear.tail!="" and zoom<.3 and not fixed_scale:
        distance*=1.+.07*(1.-zoom/.3)
    var angle := pitch*(1.-zoom)+tilt
    var center := -.23 if split_reach>15. else .04
    var look := Vector3(lerpf(reach.x*(1.-factor),center,ease)*scale_y,aim,.041*head*factor)
    if Stature.age(profile)=="elder":
        look.z += .089*scale_y*factor
        look.y -= .021*scale_y*factor
    camera.position = look+Vector3(0.,sin(angle),cos(angle))*distance
    camera.look_at(look)
    camera.rotate_object_local(Vector3.UP,-yaw)

# Full-body framing reserves space for gear on either side. Portraits follow the head.
func bounds(gear: Dictionary) -> Vector2:
    var extra := .0
    match gear.weapon:
        "greatsword": extra = .39
        "saber","hammer": extra = .28
        "dagger","staff","halberd","bow": extra = .105
    var reach := .565 if gear.back!="wings" else .79
    if gear.offhand in ["fan","shield"]:
        reach = maxf(.69,reach)
    var axis := cos(hero.rotation.y+.46)
    return Vector2(-extra*axis,reach+extra*absf(axis))

func _process(delta: float) -> void:
    if spin:
        hero.rotation.y += delta*.57
    spread = move_toward(spread,1. if split else 0.,delta*2.45)
    zoom = lerpf(zoom,target_zoom,1.-exp(-delta*12.))
    update_view()
    if not hero.rig:
        return
    for s in ["L","R"]:
        var foot: Transform3D = hero.rig.get_bone_global_pose(hero.rig.find_bone("Foot"+s))
        var center: Vector3 = hero.transform*hero.rig.transform*(foot*Vector3(0,-.06,.041))
        floor_paint.set_shader_parameter("left" if s=="L" else "right",Vector2(center.x,center.z)/platform.scale.y)

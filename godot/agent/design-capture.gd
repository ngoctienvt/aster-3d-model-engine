extends RefCounted
const Proof=preload("res://agent/proof.gd")
const Compare=preload("res://agent/compare.gd")
const DEFAULT=Vector3(-.34,.55,.86)
const ANGLES=[0,-35,35,-60,60,-90,90]
var actor
var camera: Camera3D
var view: Window
var folder: String
var images: Array[String]=[]
var errors: Array[String]=[]

func setup(subject,window: Window,cam: Camera3D,dest: String) -> void:
    actor=subject
    view=window
    camera=cam
    folder=dest
    view.mesh_lod_threshold=.1
    actor.set_key_light(DEFAULT)
    actor.set_process(false)
    actor.player.stop()
    actor.rig.reset_bone_poses()
    actor.Stature.apply(actor.rig,actor.proportions)
    actor.mix_expression({})
    actor.blink(0.)

func shot(label: String, pixels:=0) -> Image:
    for i in 3:
        await RenderingServer.frame_post_draw
    var image:=view.get_texture().get_image()
    if not image or image.is_empty():
        errors.append("empty viewport "+label)
        return null
    image.convert(Image.FORMAT_RGB8)
    if pixels>0:
        image.resize(pixels,pixels,Image.INTERPOLATE_LANCZOS)
    if image.save_png(folder.path_join(label+".png"))!=OK:
        errors.append("cannot save "+label)
    images.append(label+".png")
    return image

func matched(ref: Dictionary) -> void:
    var c: Dictionary=ref.camera
    var w: float=ref.size[0]
    var h: float=ref.size[1]
    var focal:=float(c.perspective)
    Proof.frame_head(actor,camera,c.yaw,c.pitch,c.roll,maxf(w,h)/c.pixels_m)
    var size:=camera.size
    var offset:=Vector2(w*.5-c.center[0],c.center[1]-h*.5)*size/maxf(w,h)
    if focal>.05:
        var rig: Skeleton3D=actor.rig
        var scaling: float=rig.scale.y*actor.Stature.head_ratio(actor.proportions)
        var distance:=scaling/focal
        camera.position+=camera.basis.z*(distance-3.)
        camera.set_frustum(size*.025/distance,offset*.025/distance,.025,24.)
    else:
        camera.position+=camera.basis.x*offset.x+camera.basis.y*offset.y
    var expr: Dictionary=ref.expression
    actor.set_expression(expr.Smile,0.)
    actor.worn.head.set_blend_shape_value(actor.worn.head.find_blend_shape_by_name("Open"),expr.Open)
    actor.materials["anime-mouth"].set_shader_parameter("opening",expr.Open)
    actor.blink(expr.Blink)
    await shot("matched")
    actor.blink(0.)
    actor.mix_expression({})

func body(yaw: float) -> void:
    actor.rotation.y=deg_to_rad(yaw)
    var h: float=actor.Stature.height(actor.proportions)*.01
    camera.set_orthogonal(1.18*h,.01,10.)
    camera.position=Vector3(0.,h*.508,3.)
    camera.rotation=Vector3.ZERO

func gallery(ref: Dictionary, draft: bool) -> void:
    if not ref.is_empty():
        await matched(ref)
    for yaw in ([-35,0,35] if draft else ANGLES):
        Proof.frame_head(actor,camera,yaw)
        await shot("face"+str(yaw))
    if draft:
        body(0.)
        await shot("front")
        return
    Proof.frame_head(actor,camera,0.,-14.)
    await shot("up")
    Proof.frame_head(actor,camera,0.)
    for pair in [["blink",{"BlinkLeft":1.,"BlinkRight":1.}],["smile",{"Happy":.84}],["speech",{"MouthOpen":.92}]]:
        actor.mix_expression(pair[1])
        await shot(pair[0])
    actor.mix_expression({})
    for pair in [["key",DEFAULT],["side",Vector3(.96,.29,.25)],["rim",Vector3(-.6,.45,-.86)]]:
        actor.set_key_light(pair[1])
        await shot(pair[0])
    actor.set_key_light(DEFAULT)
    body(180.)
    await shot("rear")
    body(0.)
    await shot("front")
    await shot("game",158)
    for key in ["Walk","Guard","Salute"]:
        body(25.)
        actor.player.play(key)
        actor.player.pause()
        actor.player.seek(actor.player.current_animation_length*.29,true)
        await shot(key.to_lower())
    actor.rotation.y=0.
    actor.player.stop()
    actor.rig.reset_bone_poses()
    actor.Stature.apply(actor.rig,actor.proportions)
    actor.mix_expression({})

func masks() -> void:
    var mesh: MeshInstance3D=actor.worn.head
    var surface: int=mesh.mesh.surface_find_by_name("anime-eye")
    if surface<0:
        errors.append("no eye surface")
        return
    var previous:=mesh.get_surface_override_material(surface)
    var mask:=ShaderMaterial.new()
    mask.shader=Shader.new()
    mask.shader.code="""shader_type spatial;
render_mode unshaded, cull_disabled;
void fragment() {
    ALBEDO=UV2.y<.5?vec3(0.,1.,0.):vec3(1.,0.,0.);
    if(length((UV-.5)*2.)<.345) ALBEDO.b=.042;
}"""
    mesh.set_surface_override_material(surface,mask)
    for condition in ["full","bare"]:
        for slot in ["hair","jewels","fringe"]:
            if slot in actor.worn:
                actor.worn[slot].visible=condition=="full"
        for yaw in [-35,0,35]:
            Proof.frame_head(actor,camera,yaw)
            await shot(condition+str(yaw))
    for slot in ["hair","jewels","fringe"]:
        if slot in actor.worn:
            actor.worn[slot].visible=true
    mesh.set_surface_override_material(surface,previous)

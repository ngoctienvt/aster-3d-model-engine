extends Node3D

const Brush = preload("res://assets/cultivation-together/vfx/brush.gd")

signal finished
signal impact

const INK = preload("res://assets/cultivation-together/vfx/telegraph/ink.gdshader")
const PRESETS = {
    "cone": [0, 1.0, 3.5, 70.0], "line": [1, 1.0, 8.0, 1.5],
    "circle": [2, 1.0, 1.5, 0.0], "ring": [3, 1.0, 5.0, 2.0],
    "hit": [4, 0.09, 0.68, 0.0], "shield": [5, 1.0, 0.69, 0.0],
    "shield_break": [6, 0.35, 0.84, 0.0], "stun": [7, 1.8, 0.52, 0.0],
    "arrow_trail": [8, 0.22, 1.6, 0.22], "tower_shot": [9, 0.32, 5.0, 0.42],
    "deer_sweep": [0, 0.8, 3.5, 70.0], "deer_charge": [1, 1.2, 8.0, 1.5],
    "deer_stomp": [3, 1.4, 5.0, 2.0], "crane_rain": [2, 1.5, 1.5, 0.0],
    "crane_shield": [5, 5.0, 1.45, 0.0], "tiger_pounce": [2, 1.0, 2.0, 0.0],
    "tiger_ember": [10, 5.0, 2.0, 0.0], "tiger_roar": [0, 1.3, 5.0, 100.0]
}

@export var variant: String
var speed := 1.0
var paused := false
var age := 0.0
var duration := 0.0
var tail := 0.0
var active := false
var relief := ImmediateMesh.new()
var relief_size := 0.
var relief_detail := 0.
var density := 0
var quiet := false
var planes: Array[MeshInstance3D] = []

func play(params: Dictionary = {}) -> void:
    if active or is_queued_for_deletion():
        return
    var preset: Array = PRESETS[variant]
    var kind: int = preset[0]
    var extent := clampf(params.get("length" if kind in [1,8,9] else "radius", preset[2]), 0.05, 128.0)
    var detail: float = preset[3]
    if kind == 0:
        detail = deg_to_rad(clampf(params.get("angle", detail), 1.0, 360.0)) * 0.5
    elif kind in [1,8,9]:
        detail = clampf(params.get("width", detail), 0.02, 128.0)
    elif kind == 3:
        detail = clampf(params.get("inner_radius", detail), 0.0, extent - 0.01)
    duration = maxf(0.001, params.get("duration", preset[1]))
    speed = clampf(params.get("speed", 1.0), 0.0, 4.0)
    paused = params.get("paused", false)
    tail = 0.4 if variant == "deer_charge" else (0.32 if kind < 4 and variant.contains("_") else 0.0)
    var points: Array = [Vector3.ZERO]
    if variant == "crane_rain":
        points = params.get("centers", [Vector3(-3,0,0),Vector3(2,0,-2),Vector3(1,0,2)])
    var span := Vector2(detail, extent) if kind in [1,8,9] else Vector2.ONE * extent * 2.0
    var height := 0.035
    if kind in [4,5,6,8,9]:
        height = 1.0
    elif kind == 7:
        height = 2.1
    for point in points.slice(0,3):
        var plane := MeshInstance3D.new()
        var quad := PlaneMesh.new()
        quad.size = span * 1.5
        plane.mesh = quad
        plane.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        plane.position = point * 1.5 + Vector3(0, params.get("height",height), -span.y * 0.75 if kind in [1,8,9] else 0.0)
        var ink := ShaderMaterial.new()
        ink.shader = INK
        ink.render_priority = 8 if kind < 4 else 1
        ink.set_shader_parameter("span",span)
        ink.set_shader_parameter("kind",kind)
        ink.set_shader_parameter("detail",detail)
        ink.set_shader_parameter("style", 1 if variant.begins_with("deer") else (2 if variant.begins_with("crane") else (3 if variant.begins_with("tiger") else 0)))
        ink.set_shader_parameter("quality",clampi(params.get("quality",2),0,2))
        ink.set_shader_parameter("quiet",params.get("reduced_motion",false))
        plane.material_override = ink
        add_child(plane)
        planes.append(plane)
    relief_size = extent*1.5
    relief_detail = detail
    density = clampi(params.get("quality",2),0,2)
    quiet = params.get("reduced_motion",false)
    var body := MeshInstance3D.new()
    body.mesh = relief
    var pigment := StandardMaterial3D.new()
    pigment.vertex_color_use_as_albedo = true
    pigment.vertex_color_is_srgb = true
    pigment.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
    pigment.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
    pigment.cull_mode = BaseMaterial3D.CULL_DISABLED
    body.material_override = pigment
    body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(body)
    active = true
    paint()

func paint() -> void:
    relief.clear_surfaces()
    var phase := minf(age/duration,1.)
    var kind: int = PRESETS[variant][0]
    if not planes.is_empty():
        relief.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
        for plane in planes:
            var center := plane.position
            if kind<4:
                var release := clampf((age-duration)/maxf(.001,tail),0.,1.)
                var count := 3+density*2
                var tint := Color("b94a3d",.78*(1.-release))
                for index in count:
                    var unit := (index+.5)/count
                    var angle := lerpf(-relief_detail,relief_detail,unit) if kind==0 else unit*TAU
                    var axis := Vector3.FORWARD.rotated(Vector3.UP,angle)
                    var point := center+axis*relief_size*.92
                    var side := axis.cross(Vector3.UP)
                    if kind==1:
                        point = center+Vector3(relief_detail*.57*(-1 if index%2 else 1),0,(unit-.5)*relief_size)
                        side = Vector3.FORWARD
                    var lift := .12+.21*phase+(.0 if quiet else sin(release*PI)*1.35)
                    if variant=="crane_rain" and age>=duration: lift = 2.6*(1.-release)+.08
                    Brush.petal(relief,point,point+Vector3.UP*lift,side*minf(.094,relief_size*.055),tint)
            else:
                if kind in [8,9]: center.z = -relief_size*(phase if kind==9 else 1.)
                Brush.paint(relief,variant,center,.32 if kind in [8,9] else relief_size,phase,density,quiet,1.-pow(phase,4.))
        relief.surface_end()
    for plane in planes:
        plane.material_override.set_shader_parameter("progress", minf(age / duration,1.0))
        plane.material_override.set_shader_parameter("after", (age-duration)/tail if tail > 0.0 else -1.0)

func _process(delta: float) -> void:
    if not active or paused or speed <= 0.0:
        return
    var previous := age
    age += delta * speed
    paint()
    if previous < duration and age >= duration:
        impact.emit()
    if age >= duration + tail:
        stop()

func stop() -> void:
    if not active:
        return
    active = false
    hide()
    queue_free()
    finished.emit()

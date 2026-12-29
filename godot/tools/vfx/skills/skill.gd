extends MeshInstance3D

const Brush = preload("res://assets/cultivation-together/vfx/brush.gd")

signal finished
signal contact(skill_id: String)
@export var skill: String
const RANGE := {"slash":2., "dart":7., "storm":6., "guard":0., "pull":4., "quake":2., "mend":5., "ward":3., "vow":5.}
const INK := Color("263334")
const JADE := Color("288477")
const PAPER := Color("f5edd6")
const EARTH := Color("a26a43")
const SAND := Color("d4bd8b")
var elapsed := 0.
var speed := 1.
var stopped := false
var reduced := false
var quality := 1
var target := Vector3.ZERO
var radius := 0.
var hits: Array[float] = []
var duration := 0.
var next_hit := 0
var running := false
var geometry := ImmediateMesh.new()

func play(params: Dictionary) -> void:
    elapsed = 0.
    next_hit = 0
    speed = float(params.get("speed", 1.))
    if speed not in [1., 2., 4.]: speed = 1.
    stopped = params.get("paused", false)
    quality = clampi(params.get("quality", 1), 0, 2)
    reduced = params.get("reduced_motion", false)
    radius = RANGE[skill] * 1.5
    target = params.get("target", Vector3.FORWARD * radius)
    target.y = 0.
    if not target.is_finite() or (skill in ["dart", "storm", "mend"] and target.length() > radius + .00001):
        cancel()
        return
    hits = [.3]
    match skill:
        "slash": hits = [.4]
        "quake": hits = [.8]
        "dart": hits = [.3 + target.length() / 15.]
        "storm": hits = [.3, .8, 1.3]
    duration = hits.back() + {"guard":4., "pull":3., "ward":5.}.get(skill, .32)
    var paint := StandardMaterial3D.new()
    paint.vertex_color_use_as_albedo = true
    paint.vertex_color_is_srgb = true
    paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
    paint.cull_mode = BaseMaterial3D.CULL_DISABLED
    paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
    paint.render_priority = -3
    material_override = paint
    mesh = geometry
    running = true
    draw_at(0.)

func cancel() -> void:
    if is_queued_for_deletion(): return
    running = false
    geometry.clear_surfaces()
    queue_free()
    finished.emit()

func _process(delta: float) -> void:
    if not running or stopped: return
    elapsed += delta * speed
    while next_hit < hits.size() and elapsed >= hits[next_hit] and running:
        next_hit += 1
        contact.emit(skill)
    if not running: return
    if elapsed >= duration: cancel()
    else: draw_at(elapsed)

func triangle(first: Vector3, second: Vector3, third: Vector3, tint: Color) -> void:
    geometry.surface_set_color(tint)
    geometry.surface_add_vertex(first)
    geometry.surface_add_vertex(second)
    geometry.surface_add_vertex(third)

func band(center: Vector3, extent: float, width: float, tint: Color, start := 0., arc := TAU, brush := false) -> void:
    var steps := maxi(8, ceili(arc * 6. * sqrt(extent)))
    for index in steps:
        var unit := float(index) / steps
        var first := Vector3.FORWARD.rotated(Vector3.UP, start + arc * unit)
        var second := first.rotated(Vector3.UP, arc / steps)
        var inner := extent - width * (sin(PI * unit) if brush else 1.)
        var after := extent - width * (sin(PI * (unit + 1. / steps)) if brush else 1.)
        triangle(center + first * extent, center + second * extent, center + first * inner, tint)
        triangle(center + first * inner, center + second * extent, center + second * after, tint)

func draw_at(time: float) -> void:
    geometry.clear_surfaces()
    geometry.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
    var center := Vector3.UP * .045
    var phase := time - hits[0]
    if skill == "storm": phase -= clampi(floori(phase / .5), 0, 2) * .5
    var power := clampf(1. - absf(phase) * 3., .12, 1.)
    var alpha := clampf((duration - time) * 5., 0., 1.)
    if phase < 0. and skill != "dart": alpha *= .48
    var turn := 0. if reduced else time * 1.8
    var count := 4 + quality * 4
    match skill:
        "slash":
            var yaw := atan2(-target.x, -target.z) - PI / 4.
            band(center, radius, .49 * power, Color(INK, alpha), yaw, PI / 2., true)
            band(center, radius - .12, .07 * power, Color(PAPER, alpha), yaw, PI / 2., true)
            for angle in [yaw, yaw + PI / 2.]:
                var edge := Vector3.FORWARD.rotated(Vector3.UP, angle)
                triangle(center, center + edge * radius, center + edge.rotated(Vector3.UP, .014) * 2.6, Color(INK, alpha))
        "dart":
            var direction := target.normalized() if target.length() > .001 else Vector3.FORWARD
            var tip := center + Vector3.UP + direction * clampf((time - .3) * 15., 0., target.length())
            var side := direction.cross(Vector3.UP) * .185
            for signum in [-1., 1.]:
                triangle(tip, tip - direction * .56 + side * signum, tip - direction * 1.4, Color(INK if signum > 0 else PAPER, alpha))
            band(center + target, .32, .103 * power, Color(INK, alpha))
        "storm":
            center += target
            band(center, 3., .055, Color(INK, alpha))
            for index in 3:
                band(center, 2.96 - index * .61, .26 * power, Color(INK, alpha), turn + index * 2., 3.7, true)
                var point := center + Vector3.RIGHT.rotated(Vector3.UP, index * 2.1) * 1.4
                triangle(point, point + Vector3.RIGHT * .21, point + Vector3(.8, 2.6, 0) * power, Color(PAPER, alpha))
        "guard", "pull", "quake":
            var extent := .69 if skill == "guard" else radius
            band(center, extent, .09 + power * .09, Color(EARTH, alpha))
            band(center, extent - .055, .035, Color(SAND, alpha))
            for index in count:
                var axis := Vector3.RIGHT.rotated(Vector3.UP, TAU * index / count)
                var side := axis.cross(Vector3.UP) * .14
                var foot := center + axis * (extent - .2)
                var peak := foot + Vector3.UP * (.84 if skill == "guard" else .56 * power)
                if skill == "pull": peak = foot - axis * (.6 + power)
                triangle(foot - side, foot + side, peak, Color(EARTH, alpha))
                triangle(foot + side, foot + axis * .19, peak, Color(SAND, alpha))
        "mend", "ward", "vow":
            if skill == "mend": center += target
            var extent := .75 if skill == "mend" else radius
            band(center, extent, .15 if skill == "vow" else .09, Color(JADE, alpha))
            if skill == "vow":
                band(center, extent * (.63 if reduced else .55 + .32 * power), .124, Color(INK, alpha))
            for index in 2:
                band(center + Vector3.UP * .09, extent * .95, .15, Color(Color("72ada4"), alpha), turn + PI * index, 2.7, true)
            for index in count:
                var axis := Vector3.RIGHT.rotated(Vector3.UP, turn + TAU * index / count)
                var foot := center + axis * (extent - .22) + Vector3.UP * (.18 if reduced else power * .46)
                var side := axis.cross(Vector3.UP) * .15
                var tip := foot - axis * .38 + Vector3.UP * .37
                triangle(foot, foot + side, tip, Color(JADE, alpha))
                triangle(foot, foot - side, tip, Color(Color("78965c"), alpha))
    var anchor := center
    var size := radius
    match skill:
        "guard": size = .76
        "storm": size = 3.
        "mend": size = .75
        "dart":
            anchor += target.normalized()*clampf((time-.3)*15.,0.,target.length())+Vector3.UP*.82
            size = .4
    Brush.paint(geometry,skill,anchor,size,time/duration,quality,reduced,alpha,atan2(-target.x,-target.z))
    geometry.surface_end()


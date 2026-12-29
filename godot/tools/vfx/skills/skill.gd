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
    var hue: Color = {"slash":Brush.GOLD,"storm":Brush.ICE,"guard":Brush.GOLD,"quake":Brush.FLAME,"dart":Brush.GOLD,"vow":Brush.GOLD}.get(skill,Brush.MINT)
    if tint == Color(INK,tint.a) and skill=="vow": hue = Brush.MINT
    Brush.seal(geometry,center,extent,width,Color(hue,tint.a),start,arc,brush)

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
            var side := direction.cross(Vector3.UP) * .34
            for signum in [-1., 1.]:
                triangle(tip, tip - direction * .56 + side * signum, tip - direction * 1.4, Color(INK if signum > 0 else PAPER, alpha))
            var trail := minf(3.6,maxf(.7,(time-.3)*15.))
            Brush.ray(geometry,tip-direction*trail,tip-direction*.43,.01,.24,Color(Brush.MINT,alpha))
            Brush.ray(geometry,tip-direction*.64,tip,.24,0.,Color(Brush.GOLD,alpha))
            band(center + target, .32, .17 * power, Color(INK, alpha))
        "storm":
            center += target
            band(center, 3., .18, Color(INK, alpha))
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
            band(center, extent, .32 if skill == "vow" else .19, Color(JADE, alpha))
            if skill == "vow":
                band(center, extent * (.63 if reduced else .55 + .32 * power), .22, Color(INK, alpha))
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
    var hue: Color = {"quake":Brush.FLAME,"storm":Brush.ICE,"slash":Brush.GOLD,"dart":Brush.GOLD,"guard":Brush.GOLD,"vow":Brush.GOLD}.get(skill,Brush.MINT)
    var pigment := Color(hue,alpha)
    var heading := atan2(-target.x,-target.z)
    for index in count:
        var unit := (index+.5)/count
        var axis := Vector3.FORWARD.rotated(Vector3.UP,heading+(unit-.5)*PI*.5 if skill=="slash" else unit*TAU+turn*.3)
        var side := axis.cross(Vector3.UP)
        var foot := anchor+axis*size*.88
        var tip := foot+Vector3.UP*power
        match skill:
            "slash":
                tip += side*.62*power
                Brush.ray(geometry,foot-axis*.72*power,tip,.13*power,.0,pigment)
            "storm":
                if index%3==0:
                    var bend := foot+Vector3.UP*1.65*power+side*.56
                    Brush.ray(geometry,foot,bend,.04,.16,pigment)
                    Brush.ray(geometry,bend,bend+Vector3.UP*2.3*power-side*.76,.16,0.,pigment)
            "guard":
                tip = foot+Vector3.UP*(1.25+.32*(index%2))
                Brush.petal(geometry,foot,tip,side*.24,pigment)
            "pull":
                tip = anchor+axis*size*(.68-.42*power)+Vector3.UP*.38
                Brush.ray(geometry,foot,tip,.018,.16,pigment)
            "quake":
                tip += Vector3.UP*power*(index%3)*.44
                Brush.petal(geometry,foot-axis*.45,tip,side*.29,pigment)
                Brush.ray(geometry,anchor+axis*.63,foot,.02,.115,pigment)
            "mend":
                tip += axis*.43+Vector3.UP*.65
                Brush.petal(geometry,anchor,tip,side*.29,pigment)
                Brush.ray(geometry,anchor,tip,.085,.01,Color(Brush.GOLD,alpha))
            "ward":
                tip = anchor+Vector3.UP*size*.76
                var bend := foot-axis*size*.26+Vector3.UP*size*.55
                Brush.ray(geometry,foot,bend,.14,.09,pigment)
                Brush.ray(geometry,bend,tip,.09,.03,pigment)
            "vow":
                var knot := foot+Vector3.UP*.72
                for signum in [-1.,1.]:
                    Brush.ray(geometry,foot,knot+side*.32*signum,.04,.11,pigment)
                    Brush.ray(geometry,knot+side*.32*signum,foot+Vector3.UP*1.44,.11,.02,pigment)
        if phase>=0.:
            var spark := foot+(tip-foot)*(.26+.23*(index%3))
            Brush.ray(geometry,spark,spark+(Vector3.UP*.54+side*.24)*power,.105*power,0.,pigment)
    geometry.surface_end()


extends MeshInstance3D
const Brush = preload("res://assets/cultivation-together/vfx/brush.gd")

signal finished
@export var kind: String
const INK = Color("263334")
const JADE = Color("288477")
const BLUE = Color("285679")
const FOAM = Color("72ada4")
const RED = Color("b94a3d")
const GOLD = Color("c9a35c")
const WHITE = Color("f5edd6")
const UP = Vector3.UP
const X = Vector3.RIGHT
const Z = Vector3.BACK
var speed := 1.0
var stopped := false
var quality := 1
var reduced := false
var duration := 1.0
var elapsed := 0.0
var radius := 3.0
var target := Vector3.FORWARD * 6
var geo := ImmediateMesh.new()
var frame := Transform3D.IDENTITY
var fade := 1.0

func play(params: Dictionary = {}) -> void:
    if is_queued_for_deletion(): return
    speed = params.get("speed", 1.0)
    if speed not in [1.,2.,4.]: speed = 1.
    stopped = params.get("paused", false)
    reduced = params.get("reduced_motion", false)
    quality = clampi(params.get("quality", 1),0,2)
    radius = clampf(params.get("radius",3.),.1,100.)
    duration = clampf(params.get("duration",1.),.01,120.)
    target = params.get("target",Vector3.FORWARD * 6)
    if not target.is_finite() or not is_finite(radius) or not is_finite(duration):
        cancel()
        return
    elapsed = 0.
    var paint := StandardMaterial3D.new()
    paint.vertex_color_use_as_albedo = true
    paint.vertex_color_is_srgb = true
    paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
    paint.cull_mode = BaseMaterial3D.CULL_DISABLED
    paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
    paint.render_priority = -4
    material_override = paint
    mesh = geo
    set_process(true)
    draw_at(0.)
    if OS.is_debug_build() and params.get("debug",false): print(kind, " duration=",duration)

func cancel() -> void:
    if is_queued_for_deletion(): return
    set_process(false)
    queue_free()
    finished.emit()

func _process(delta: float) -> void:
    if stopped or not mesh: return
    elapsed += delta * speed
    if elapsed >= duration: cancel()
    else: draw_at(elapsed / duration)

func tri(first: Vector3, second: Vector3, third: Vector3, tint: Color) -> void:
    geo.surface_set_color(Color(tint,tint.a*fade))
    geo.surface_add_vertex(frame*first)
    geo.surface_add_vertex(frame*second)
    geo.surface_add_vertex(frame*third)

func spoke(angle: float) -> Vector3:
    return X*cos(angle)+Z*sin(angle)

func ring(center: Vector3, size: float, width: float, tint: Color, count:=48, arc:=TAU, angle:=0.) -> void:
    var inner := maxf(size-width,0.)
    for step in count:
        var prev := spoke(angle+arc*step/count)
        var next := spoke(angle+arc*(step+1)/count)
        tri(center+prev*size,center+next*size,center+prev*inner,tint)
        if inner>0: tri(center+next*size,center+next*inner,center+prev*inner,tint)

func rod(start: Vector3, end: Vector3, base: float, tip: float, tint: Color, sides:=6) -> void:
    var axis := (end-start).normalized()
    if axis == Vector3.ZERO: return
    var side := axis.cross(Z if absf(axis.z)<.9 else X).normalized()
    for step in sides:
        var prev := side.rotated(axis,TAU*step/sides)
        var next := side.rotated(axis,TAU*(step+1)/sides)
        var tone := tint.darkened(.28 if step%3==0 else .0)
        if base>0:
            tri(start+prev*base,start+next*base,end+prev*tip,tone)
            tri(start,start+prev*base,start+next*base,tint)
        if tip>0:
            tri(end+prev*tip,end+next*tip,start+next*base,tone)
            tri(end,end+prev*tip,end+next*tip,tint)

func stack(profile: Array, sides:=10) -> void:
    for step in range(1,profile.size()):
        var low = profile[step-1]
        var high = profile[step]
        rod(UP*low[0],UP*high[0],low[1],high[1],high[2],sides)

func relic() -> void:
    match kind:
        "sword", "spear":
            var spear := kind=="spear"
            var guard := .45 if spear else -.42
            rod(-UP*1.32,UP*guard,.065,.07,INK)
            rod(UP*guard-X*.33,UP*guard+X*.33,.05,.05,GOLD)
            rod(UP*guard,UP*(guard+.26),.07,.18,JADE,4)
            rod(UP*(guard+.26),UP*1.48,.18,0.,WHITE,4)
            rod(UP*guard,UP*1.38,.048,0.,BLUE,4)
            rod(UP*guard-X*.14,UP*(guard-.62)-X*.35,.1,0.,RED)
        "bell":
            stack([[-.65,.65],[-.56,.65,GOLD],[-.39,.52,INK],[.38,.43,JADE],[.56,.31,GOLD],[.66,.1,INK],[.9,.06,GOLD]])
            for step in 8: rod(spoke(step*PI/4)*.53-UP*.4,spoke(step*PI/4)*.44+UP*.36,.033,.024,GOLD)
        "seal": stack([[-.58,.77],[-.43,.77,RED],[.02,.77,JADE],[.15,.8,GOLD],[.25,.38,INK],[.52,.45,JADE],[.7,.11,FOAM]],4)
        "pearl":
            stack([[-.64,0],[-.46,.44,BLUE],[0,.63,JADE],[.43,.46,FOAM],[.64,0,WHITE]],16)
            ring(Vector3.ZERO,.84,.046,GOLD)
        "pendant", "mirror":
            var saved := frame
            frame = frame.rotated_local(X,PI/2)
            var mirror := kind=="mirror"
            if mirror: ring(UP*.025,.29,.18,GOLD,8)
            ring(Vector3.ZERO,.72,.11,GOLD,8 if mirror else 32)
            ring(Vector3.ZERO,.61,.61 if mirror else .35,BLUE if mirror else JADE,8 if mirror else 32)
            for step in 8:
                var ray := spoke(step*PI/4)
                rod(ray*.41,ray*.54,.044,.044,WHITE)
            frame = saved
            rod(-UP*.68,-UP*1.24,.046,.13,RED if not mirror else INK)
        "whisk":
            rod(-UP,UP*.3,.065,.09,JADE)
            for step in 11:
                var bend := UP*.87+spoke(step*TAU/11)*.26
                rod(UP*.27,bend,.045,.067,WHITE)
                rod(bend,bend+X*.55+UP*.2,.067,0.,FOAM if step%2 else WHITE)
        "gourd": stack([[-.9,.21],[-.66,.5,GOLD],[-.26,.56,GOLD],[.09,.22,GOLD],[.19,.23,RED],[.42,.35,GOLD],[.64,.3,GOLD],[.79,.09,GOLD],[.95,.1,INK]])
        "pagoda":
            rod(-UP*.88,UP*1.16,.35,.055,RED)
            for floor_id in 4:
                var pos := UP*(floor_id*.44-.69)
                rod(pos,pos+UP*.33,.76-floor_id*.12,.19,BLUE,6)
                ring(pos,.76-floor_id*.12,.064,GOLD,6)
        "fan":
            rod(-UP,Vector3.ZERO,.056,.105,GOLD)
            for step in range(-4,5):
                var ray := UP.rotated(Z,step*.27)
                rod(-UP*.4,ray*.66,.03,.16,JADE if step%2 else FOAM)
                rod(ray*.66,ray*1.04,.16,0.,WHITE)
        "tripod":
            stack([[-.42,.36],[-.25,.64,INK],[.23,.59,JADE],[.36,.66,GOLD],[.45,.44,INK],[.56,.09,JADE]])
            for step in 3: rod(spoke(step*TAU/3)*.5-UP*.85,spoke(step*TAU/3)*.39-UP*.31,.06,.12,GOLD)
            for signum in [-1,1]: rod(X*.5*signum+UP*.29,X*.76*signum+UP*.71,.055,.09,GOLD)

func draw_at(progress: float) -> void:
    geo.clear_surfaces()
    geo.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
    frame = Transform3D.IDENTITY
    fade = minf(1.,(1.-progress)*5.)
    var spin := 0. if reduced else progress*PI
    var center := UP*.06
    var wave := radius*(.16+.84*sin(minf(progress*1.26,1.)*PI*.5))
    match kind:
        "phoenix_beam":
            var endpoint := target*minf(1.,progress*3.)
            var normal := endpoint.cross(UP).normalized()
            for index in range(-2,3):
                var bend := endpoint*.5+normal*index*.23*sin(progress*PI)+UP*.55
                var color := WHITE if index==0 else GOLD if abs(index)==1 else RED
                rod(UP*.55,bend,.06,.12,color)
                rod(bend,endpoint+UP*.55,.12,.046,color)
            Brush.ray(geo,UP*.55,endpoint+UP*.55,.22,.12,Color(Brush.FLAME,fade))
            ring(endpoint+center,.3+progress,.12,RED)
        "dragon_lightning":
            ring(center,radius,.105,BLUE)
            var prev := center+UP*5.6
            for step in range(1,10):
                var point := center+UP*5.6*(1.-step/9.)
                if step<9: point += spoke(step*4.+spin)*.55
                rod(prev,point,.145,.095,BLUE if step%2 else JADE)
                if step%3==1: rod(point,point+spoke(step)*1.4-UP*.65,.064,0.,BLUE)
                Brush.ray(geo,prev,point,.17,.11,Color(Brush.ICE,fade))
                prev = point
        "zhen_array":
            ring(center,radius,.07,JADE)
            ring(center,radius*.72,.042,GOLD,8)
            for step in 8:
                var angle := step*PI/4+spin*.28
                var ray := spoke(angle)
                rod(center+ray*radius*.67,center+spoke(angle+3*PI/4)*radius*.67,.029,.029,JADE,4)
                for row in 3:
                    var size := radius*(.78+.068*row)
                    if step & (1<<row): ring(center,size,.067,INK,6,.43,angle-.215)
                    else:
                        for offset in [-.21,.04]: ring(center,size,.067,INK,3,.17,angle+offset)
        "zhulong_eclipse":
            ring(center,radius,.11,RED)
            frame.origin = UP*(1.55+.4*sin(progress*PI))
            frame.basis = Basis(UP,PI/4)*Basis(X,1.05)
            ring(Vector3.ZERO,radius*.57,radius,INK)
            ring(Vector3.ZERO,radius*.63,radius*.06,GOLD)
            ring(UP*.026,radius*.66,.22,RED,32,PI,spin)
        "phoenix_nova", "dragon_flood", "fabao_clash":
            var clash := kind=="fabao_clash"
            var fire := kind=="phoenix_nova"
            var tint := RED if fire else GOLD if clash else BLUE
            if clash: center += UP*1.1
            ring(center,wave,.09,tint)
            for step in (6 if clash else 12):
                var angle := step*TAU/(6 if clash else 12)+spin*.42
                var ray := spoke(angle)
                if step%2==0 and quality>0:
                    rod(center+ray*wave*.75,center+ray*wave+UP*.42,.065,0.,tint,4)
                if fire or clash:
                    var bend := center+ray*wave*.64+UP*(.28+step%2*.52)
                    rod(center+ray*wave*.18,bend,.05,.14,tint,4)
                    rod(bend,center+spoke(angle+.21)*wave+UP*(step%2)*1.32,.14,0.,WHITE if clash else GOLD,4)
                else:
                    ring(center+UP*(step%3)*.18,wave*(.68+.13*(step%3)),.18,FOAM,12,1.26,angle)
                    rod(center+ray*wave*.8,center+spoke(angle+.28)*wave+UP*.72,.15,0.,WHITE)
            if clash:
                for signum in [-1,1]: rod(center+X*signum*wave,center,.16,0.,JADE if signum>0 else RED)
        _:
            var head := target*progress
            var tail := target*maxf(0.,progress-.69)
            if progress>0:
                rod(tail,head,0.,.19,JADE)
                for step in quality*2:
                    rod(tail+spoke(step*1.7)*.45,head,.01,.064,FOAM if step%2 else WHITE,3)
                Brush.ray(geo,tail,head,.008,.245,Color(Brush.MINT,fade))
            frame.origin = head
            frame.basis = Basis(UP,PI/4+sin(spin*2.)*.35)*Basis(Z,-.24)
            if kind in ["sword","spear"] and target.length_squared()>.00001: frame.basis = Basis(Quaternion(UP,target.normalized()))
            relic()
    var flying := kind in ["bell","fan","gourd","mirror","pagoda","pearl","pendant","seal","spear","sword","tripod","whisk"]
    var pivot := target*progress if flying else center
    if kind=="phoenix_beam": pivot = target*minf(1.,progress*3.)
    Brush.paint(geo,kind,pivot,.74 if flying else wave,progress,quality,reduced,fade)
    geo.surface_end()

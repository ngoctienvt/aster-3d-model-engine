extends MeshInstance3D
const Brush = preload("res://assets/cultivation-together/vfx/brush.gd")

signal finished
@export var kind: String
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
var radius := 1.5
var duration := 1.
var blocked := false
var faction := 0
var running := false
var geometry := ImmediateMesh.new()
func play(params: Dictionary = {}) -> void:
    elapsed = 0.
    speed = float(params.get("speed",1.))
    if speed not in [1.,2.,4.]: speed = 1.
    stopped = params.get("paused",false)
    reduced = params.get("reduced_motion",false)
    quality = clampi(params.get("quality",1),0,2)
    radius = clampf(params.get("radius_cells",1.),.1,32.)*1.5
    faction = clampi(params.get("faction",0),0,2)
    blocked = params.get("blocked",false)
    duration = {"meditate":3.,"lightning_warn":1.,"lightning":.24,"ping":1.6,"fire":2.,"gate_active":2.,"stove_smoke":2.,"chop_chip":.48,"forge_spark":.55}.get(kind,1.)
    var paint := StandardMaterial3D.new()
    paint.vertex_color_use_as_albedo = true
    paint.vertex_color_is_srgb = true
    paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
    paint.cull_mode = BaseMaterial3D.CULL_DISABLED
    paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
    paint.render_priority = 3 if kind == "lightning_warn" else -3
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

func stroke(first:Vector3,last:Vector3,width:float,color:Color) -> void:
    var side := (last-first).cross(Vector3(.5,.707,.5)).normalized()*width*.5
    triangle(first-side,first+side,last+side,color)
    triangle(first-side,last+side,last-side,color)

func draw_at(time:float) -> void:
    geometry.clear_surfaces()
    geometry.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
    var phase := clampf(time/duration,0.,1.)
    var pace := .46 if reduced else phase
    var center := Vector3.UP*.06
    var blue := Color("72ada4")
    var gold := Brush.GOLD
    var red := Color("b94a3d")
    var right := Vector3(1,0,-1).normalized()
    var up := Vector3.UP
    var fade := minf(1.,(1.-phase)*5.)
    match kind:
        "meditate":
            if blocked:
                stroke(up*.8,up*1.18,.09,red)
                stroke(up*.63,up*.71,.09,red)
            else:
                for signum in [-1.,1.]:
                    for index in 26:
                        var unit := float(index)/26.
                        var points := []
                        for step in [unit,unit+1./26.]:
                            points.append(up*(.12+.68*step)+Vector3.RIGHT.rotated(up,TAU*(pace+.72*step))*signum*radius*(1.-step)*(.95-.66*pace))
                        stroke(points[0],points[1],.012+.05*sin(PI*unit),Color(blue if signum>0 else PAPER,fade))
        "lightning_warn":
            band(center,radius,minf(.14,radius*.18),red)
            band(center,radius*.88,.035,PAPER,0.,maxf(.001,phase*TAU))
            for index in 12:
                var axis := Vector3.FORWARD.rotated(up,index*TAU/12.)
                stroke(center+axis*radius*.72,center+axis.rotated(up,.12)*radius*.92,.045,red)
            for side in [-1.,1.]: stroke(center+Vector3.FORWARD*radius*.25,center+Vector3(side*.22,0,.18)*radius,.085,red)
        "lightning":
            var last := center
            for index in 7:
                var point := up*(index+1)*.62+right*(.28 if index%2==0 else -.19)
                Brush.ray(geometry,last,point,.19,.135,Color(Brush.ICE,fade))
                last = point
            band(center,radius*pace+.03,.03,blue)
        "ping":
            var tint:Color = [Color("277568"),Color("426593"),Color("ae562e")][faction]
            for pulse in [0.,.5]:
                var progress : float = (phase-pulse)*2.
                if progress>=0. and progress<1.: band(center,radius*(.25+.75*progress),.105,Color(tint,1.-progress*.4))
            var origin := up*1.1
            var shape:Array = [[[-.48,.48],[0.,-.35],[.42,.58]], [[-.33,-.4],[0.,.64],[.33,-.4]], [[0.,.6],[.43,0.],[0.,-.6],[-.43,0.],[0.,.6]]][faction]
            for index in range(1,shape.size()):
                var prev = shape[index-1]
                var next = shape[index]
                for width in [.19,.11]: stroke(origin+right*prev[0]+up*prev[1],origin+right*next[0]+up*next[1],width,PAPER if width>.15 else tint)
            if faction==2: stroke(origin,origin+up*.09,.13,tint)
        "formation","breakthrough","gate_active","level_link","success","fail":
            var tint := red if kind=="fail" else (gold if kind in ["breakthrough","formation"] else JADE)
            var extent := radius*(1.-.85*pace if kind=="breakthrough" else 1.)
            band(center,extent,minf(.104,extent*.31),Color(tint,fade))
            for index in (6 if kind=="formation" else 3):
                var angle := index*TAU/(6 if kind=="formation" else 3)+pace*1.6
                var offset := Vector3.FORWARD.rotated(up,angle)*extent*.78
                var rise := {"gate_active":2.,"success":1.55,"fail":1.-pace,"level_link":.8}.get(kind,0.) as float
                band(center+up*rise*pace,extent*.82,minf(.09,extent*.3),Color(tint,fade),angle,.91,true)
                if kind=="formation": stroke(center+offset,center+offset.rotated(up,2.094),.036,tint)
                if kind=="level_link": stroke(center+offset,up*.9,.05,blue)
                if kind in ["success","fail","gate_active"]: stroke(center+offset,center+offset*.7+up*rise*pace,.063,Color(tint,fade))
        _:
            var tint:Color = {"fire":red,"forge_spark":gold,"chop_chip":EARTH,"water_splash":blue,"build_dust":SAND,"extinguish":PAPER}.get(kind,Color("40605d"))
            var drifting := kind in ["stove_smoke","fire","extinguish"]
            for index in [5,9,14][quality]:
                var axis := Vector3.RIGHT.rotated(up,index*2.4)
                var age := fmod(pace+index*.237,1.) if drifting else pace
                var point : Vector3 = center+axis*radius*(.16 if drifting else age)*(.58+.19*(index%3))
                point += up*(age*(1.4 if kind=="fire" else 2.1) if drifting else sin(age*PI)*(.32+.21*(index%4)))
                var width := .132 if kind in ["forge_spark","water_splash"] else .093 if kind == "chop_chip" else .16
                if kind=="stove_smoke" or kind=="extinguish":
                    point += right*age*.41
                    width += age*.16
                var color := Color(gold if kind=="fire" and index%2 else tint,fade*(1.-age*.46))
                var tip : Vector3 = point+(up if drifting else axis)*width*2.2
                if kind in ["forge_spark","water_splash"]:
                    triangle(point-right*width*1.38,point+right*width*1.38,tip+up*.048,Color(INK,color.a))
                triangle(point-right*width,point+right*width,tip,color)
                triangle(point-right*width,point+right*width,point-up*width,color)
                if kind in ["forge_spark","water_splash"]:
                    Brush.ray(geometry,point-up*.09,tip+up*.26,.115,.01,Color(Brush.ICE if kind=="water_splash" else Brush.GOLD,fade))
            if kind=="water_splash": band(center,radius*(.2+.8*pace),.078,Color(JADE,fade))
    if not (kind=="meditate" and blocked) and kind!="lightning_warn":
        var size := radius
        if kind in ["fire","forge_spark","stove_smoke","extinguish","chop_chip"]: size = minf(radius,.47)
        Brush.paint(geometry,kind,center,size,phase,quality,reduced,fade)
    if kind=="breakthrough" or (kind=="meditate" and not blocked):
        var peak := .17 if kind=="meditate" else .38 if reduced else smoothstep(.23,.62,phase)*(1.-smoothstep(.62,.96,phase))
        Brush.blossom(geometry,center,radius,pace,fade,peak,quality)
    elif kind=="formation":
        Brush.seal(geometry,center,radius,.23,Color(Brush.GOLD,fade))
        Brush.seal(geometry,center,radius*.74,.14,Color(Brush.MINT,fade))
    geometry.surface_end()


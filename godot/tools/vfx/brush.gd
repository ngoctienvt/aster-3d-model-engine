extends RefCounted

const INK = Color("263334")
const PAPER = Color("f5edd6")
const JADE = Color("288477")
const RED = Color("b94a3d")
const BLUE = Color("285679")
const CLAY = Color("a26a43")
const UP = Vector3.UP
const SOOT = Color("101c29")
const GOLD = Color("ffb52c")
const MINT = Color("12deb0")
const ICE = Color("56baff")
const FLAME = Color("ff5930")
const LIGHT = Color("fffde0")

static func ribbon(mesh: ImmediateMesh, first: Vector3, last: Vector3, left: Vector3, right: Vector3, tint: Color):
    for width in [1.,.68,.27]:
        var shade := Color(SOOT if width==1. else LIGHT if width<.3 else tint,tint.a)
        var start: Vector3 = left*width
        var end: Vector3 = right*width
        face(mesh,first-start,first+start,last+end,shade)
        face(mesh,first-start,last+end,last-end,shade)

static func ray(mesh: ImmediateMesh, first: Vector3, last: Vector3, base: float, tip: float, tint: Color):
    var side := (last-first).cross(Vector3(.5,.707,.5)).normalized()
    if side.is_zero_approx(): side = Vector3(1,0,-1).normalized()
    ribbon(mesh,first,last,side*base,side*tip,tint)

static func seal(mesh: ImmediateMesh, center: Vector3, extent: float, width: float, tint: Color, start := 0., arc := TAU, tapered := false):
    var steps := clampi(ceili(arc*sqrt(extent)*6.),8,96)
    var axis := Vector3.FORWARD.rotated(UP,start)
    var half := minf(width,extent)*.5
    var edge := axis*(0. if tapered else half)
    for index in steps:
        var unit := (index+1.)/steps
        var next := Vector3.FORWARD.rotated(UP,start+arc*unit)
        var after := next*half*(sin(PI*unit) if tapered else 1.)
        ribbon(mesh,center+axis*extent-edge,center+next*extent-after,edge,after,tint)
        edge = after
        axis = next

static func blossom(mesh: ImmediateMesh, center: Vector3, radius: float, pace: float, alpha: float, peak: float, quality: int):
    var height := 1.35+peak*4.6
    var jade := Color(MINT,alpha)
    var gold := Color(GOLD,alpha)
    seal(mesh,center,radius,.24,gold)
    seal(mesh,center,radius*.79,.14,jade)
    for index in 12:
        var axis := Vector3.FORWARD.rotated(UP,pace+index*TAU/12.)
        var side := axis.cross(UP)
        var foot := center+axis*radius*.82
        ray(mesh,foot,foot+axis*radius*.14,.095,.035,gold if index%2 else jade)
        var tip := center+axis*radius*.64+UP*(.35+peak*(.6 if index%2 else 1.2))
        petal(mesh,center,tip,side*minf(.43,radius*.13),jade if index%2 else gold)
        ray(mesh,center,tip,.07,.005,gold)
    ray(mesh,center,center+UP*height,.38*peak+.08,.012,gold)
    for arm in [-1.,1.]:
        var prev := center
        for step in 16:
            var unit := (step+1.)/16.
            var axis := Vector3.RIGHT.rotated(UP,pace*5.+unit*TAU*1.35)
            var point: Vector3 = center+axis*arm*minf(radius*.65,1.12)*(1.-unit*.8)+UP*height*unit
            ray(mesh,prev,point,.085*(1.-unit*.65),.08*(1.-unit*.65),jade)
            prev = point
    for index in 6+quality*5:
        var age := fposmod(index*.618+pace,1.)
        var axis := Vector3.RIGHT.rotated(UP,index*2.4+pace*4.)
        var mark := center+axis*minf(radius*.72,1.6)*(1.-age*.55)+UP*age*height
        ray(mesh,mark,mark+UP*.35+axis.cross(UP)*.14,.092,.0,gold if index%2 else jade)
    if peak>.7:
        for index in 8:
            var angle := index*TAU/8.
            var direction := Vector3(1,0,-1).normalized()*cos(angle)+UP*1.414*sin(angle)
            var spark := center+UP*1.24
            ray(mesh,spark,spark+direction*(peak-.7)*(3. if index%2 else 5.),.175,0.,gold)
        var crossbar := Vector3(1,0,-1)*(peak-.7)*4.
        var heart := center+UP*1.24
        for direction in [-1.,1.]: ray(mesh,heart,heart+crossbar*direction,.14,0.,Color(LIGHT,alpha))

static func face(mesh: ImmediateMesh, first: Vector3, second: Vector3, third: Vector3, color: Color):
    mesh.surface_set_color(color)
    mesh.surface_add_vertex(first)
    mesh.surface_add_vertex(second)
    mesh.surface_add_vertex(third)

static func petal(mesh: ImmediateMesh, base: Vector3, tip: Vector3, side: Vector3, color: Color):
    var mid := base.lerp(tip,.42)
    var ridge := mid + (tip-base).cross(side).normalized()*side.length()*.78
    var shade := Color(color.lerp(INK,.48),color.a)
    var light := Color(color.lerp(PAPER,.54),color.a)
    face(mesh,base,mid-side,ridge,shade)
    face(mesh,ridge,mid-side,tip,color)
    face(mesh,base,ridge,mid+side,color)
    face(mesh,ridge,tip,mid+side,light)
    face(mesh,base,mid+side,tip,shade)
    face(mesh,base,tip,mid-side,shade)

static func sweep(mesh: ImmediateMesh, center: Vector3, radius: float, start: float, arc: float, height: float, color: Color):
    var steps := clampi(ceili(arc*radius*5.),10,48)
    var previous := Vector3.ZERO
    var inside := Vector3.ZERO
    var crest := Vector3.ZERO
    for index in steps+1:
        var unit := float(index)/steps
        var axis := Vector3.FORWARD.rotated(UP,start+unit*arc)
        var pressure := pow(maxf(0.,sin(PI*unit)),.78)*(.63+.37*unit)
        var outer := center+axis*radius
        var inner := outer-axis*minf(.36,radius*.31)*pressure
        var top := outer.lerp(inner,.35)+UP*height*pressure
        if index>0:
            var pigment := Color(color.lerp(INK,.16+.19*cos(unit*11.)),color.a*(.52+.48*pressure))
            face(mesh,previous,outer,inside,pigment)
            face(mesh,inside,outer,inner,pigment)
            if height>0.:
                face(mesh,previous,outer,crest,pigment)
                face(mesh,crest,outer,top,pigment)
                face(mesh,inside,inner,crest,Color(color.lerp(PAPER,.62),color.a*.78))
                face(mesh,crest,inner,top,Color(color.lerp(PAPER,.42),color.a*.74))
            if color.a>0. and height>.01:
                var old_edge := (inside-previous)*.32
                var new_edge := (inner-outer)*.32
                ribbon(mesh,crest,top,old_edge,new_edge,color)
        previous = outer
        inside = inner
        crest = top

static func paint(mesh: ImmediateMesh, name: String, origin: Vector3, radius: float, phase: float, quality: int, quiet: bool, alpha: float, heading := 0.):
    var pace := .48 if quiet else phase
    var earth := name in ["guard","pull","quake","deer_stomp","deer_sweep","deer_charge","build_dust","chop_chip"]
    var fire := name.begins_with("tiger") or name.begins_with("phoenix") or name in ["fail","fire","forge_spark","hit"]
    var water := name.begins_with("dragon") or name.begins_with("crane") or name in ["lightning","water_splash","storm"]
    var tint := CLAY if earth else RED if fire else BLUE if water else JADE
    if name in ["slash","dart","stove_smoke","extinguish","zhulong_eclipse"]: tint = INK
    if name in ["breakthrough","formation","meditate","success"]: tint = GOLD
    if name in ["vow","ward","mend","pull","dragon_flood","zhen_array"]: tint = MINT
    if name in ["storm","lightning","water_splash","dragon_lightning"]: tint = ICE
    if name in ["quake","phoenix_nova","phoenix_beam","forge_spark"]: tint = FLAME
    if name in ["slash","dart","guard","fabao_clash"]: tint = GOLD
    var center := Vector3(origin.x,.074,origin.z)
    var slash := name=="slash"
    var pull := name in ["pull","meditate","breakthrough"]
    var span := PI*.5 if slash else TAU
    var start := heading-PI*.25 if slash else pace*1.8
    var size := radius*(1.-.64*pace if pull else .38+.6*pace if name in ["quake","hit","shield_break","water_splash"] else .94)
    var strength := sin(phase*PI)
    var high := 1.1 if slash else .68 if name in ["ward","guard","shield","crane_shield","storm"] else .26
    var strokes := 1 if slash else 3 if earth else 2
    for index in strokes:
        var angle := start+index*span/strokes
        sweep(mesh,center,size,angle,span/strokes*(1. if slash else .81),high*(.32+.68*strength),Color(tint,alpha*.86))
    var count := [3,5,8][quality] as int
    for index in count:
        var unit := (index+.5)/count
        var age := fposmod(pace+index*.38197,1.)
        var axis := Vector3.FORWARD.rotated(UP,start+span*unit)
        var side := axis.cross(UP)
        var foot := origin+axis*size*(.62+.31*age)+UP*(.12+.64*sin(age*PI))
        var direction := UP*.32+side*.18
        if slash: direction = -side*.52+UP*.27
        elif earth: direction = UP*(.26+.46*strength)+axis*(.18 if not pull else -.32)
        elif name in ["crane_rain","fail","storm"]: direction = -UP*.56+side*.14
        elif fire: direction = UP*.49+axis*.26
        elif pull: direction = -axis*.46+UP*.27
        var width := .115 if earth else .075
        petal(mesh,foot,foot+direction,side*width if not slash else axis*width,Color(tint if index%3 else PAPER,alpha*(.48+.52*sin(age*PI))))

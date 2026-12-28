extends RefCounted
# Positions in skeleton space. Socket centres and shaft direction follow forge/grasp.py.
const Actions = preload("res://character/actions.gd")
const Footwork = preload("res://character/footwork.gd")
const RIGHT := Vector3(.0184,-.0771,.0197)
const LEFT := Vector3(-.0181,-.0762,.0223)
const SHAFT := Vector3(-.121,.931,.34)
const PALM := Vector3(.15,.97,.22)
const BLADE := Vector3(-.78,-.403,.56)
const LENGTH := {"dagger":.39,"saber":.79,"greatsword":1.01}
var sole := {}
var last_shoe: Mesh

func floor_height(rig: Skeleton3D,worn: Dictionary) -> float:
    var shoe: MeshInstance3D=worn.get("boots",worn.body)
    if last_shoe!=shoe.mesh:
        last_shoe=shoe.mesh
        for side in ["L","R"]:
            var points := PackedVector3Array()
            var centre := rig.get_bone_global_rest(rig.find_bone("Foot"+side)).origin
            for i in last_shoe.get_surface_count():
                var vertices: PackedVector3Array=last_shoe.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
                for v in vertices:
                    if v.y<.085 and signf(v.x)==signf(centre.x):
                        points.append(v-centre)
            sole[side]=points
    var y:=INF
    for side in ["L","R"]:
        var foot := rig.get_bone_global_pose(rig.find_bone("Foot"+side))
        var row := foot.basis.transposed().y
        var points: PackedVector3Array=sole[side]
        for point in points:
            y=minf(y,foot.origin.y+row.dot(point))
    return y

func solve(rig: Skeleton3D,worn: Dictionary,key: String,phase: float) -> void:
    if key in ["TurnLeft","TurnRight"]:
        Footwork.turn(rig,key,phase,self)
    if key not in Actions.FREE and "body" in worn:
        var ground := floor_height(rig,worn)
        if is_finite(ground):
            var hips := rig.find_bone("Hips")
            var p := rig.get_bone_pose_position(hips)
            var error := ground+rig.position.y/rig.scale.y
            var air := key in ["Run","Jog","Jump_Start","NinjaJump_Start","Jump_Land","NinjaJump_Land"]
            p.y-=minf(error,0.) if air else error
            rig.set_bone_pose_position(hips,p)
            if key in Footwork.GAIT:
                Footwork.stride(rig,key,phase,error)
    if key in ["Dodge","Death","Fall","GetUp","Slide_Loop","Slide_Exit","Slide_Start"]:
        var y := floor_height(rig,worn)
        for bone in ["Head","Chest","Hips","KneeL","KneeR","WristL","WristR"]:
            var frame := rig.get_bone_global_pose(rig.find_bone(bone))
            var radius := .062
            if bone=="Head":
                frame.origin=frame*Vector3(0,.083,0)
                radius=.16*frame.basis.y.length()
            elif bone in ["Chest","Hips"]:
                radius=.14
            y=minf(y,frame.origin.y-radius)
        var id := rig.find_bone("Hips")
        rig.set_bone_pose_position(id,rig.get_bone_pose_position(id)-Vector3.UP*minf(0.,y+rig.position.y/rig.scale.y))
    if "weapon" in worn and worn.weapon.name in LENGTH:
        blade(rig,key,phase,LENGTH[worn.weapon.name])
    if key in ["Charge","Cast","WalkCharge","WalkCast"] and not "offhand" in worn:
        spell(rig,key,phase)
    if key=="Drink" and not "offhand" in worn:
        var amount := smoothstep(.08,.39,phase)*(1.-smoothstep(.62,.94,phase))
        var face := rig.get_bone_global_pose(rig.find_bone("Head"))
        var wrist := rig.get_bone_global_pose(rig.find_bone("WristL"))
        var hand := wrist.basis.orthonormalized().slerp(Basis(Vector3.RIGHT,-2.66),amount)
        var target := face*Vector3(.045,.02,.226 if worn.head.name=="wolf" else .15)
        reach(rig,"L",wrist.origin.lerp(target-hand*LEFT,amount),hand)
    if key=="StaffGuard" and "weapon" in worn and worn.weapon.name in ["staff","halberd"] and not "offhand" in worn:
        staff(rig)

static func orient(rig: Skeleton3D,idx: int,world: Basis) -> void:
    var parent := rig.get_bone_global_pose(rig.get_bone_parent(idx)).basis.orthonormalized()
    rig.set_bone_pose_rotation(idx,(parent.inverse()*world).orthonormalized().get_rotation_quaternion())

static func reach(rig: Skeleton3D,side: String,target: Vector3,hand: Basis,leg:=false) -> void:
    var shoulder := rig.find_bone(("Thigh" if leg else "Arm")+side)
    var elbow := rig.find_bone(("Knee" if leg else "Elbow")+side)
    var wrist := rig.find_bone(("Foot" if leg else "Wrist")+side)
    var a := rig.get_bone_global_pose(shoulder)
    var b := rig.get_bone_global_pose(elbow)
    var c := rig.get_bone_global_pose(wrist)
    var upper := b.origin.distance_to(a.origin)
    var lower := c.origin.distance_to(b.origin)
    var ray := target-a.origin
    var distance := clampf(ray.length(),absf(upper-lower)+.001,upper+lower-.001)
    var axis := ray.normalized()
    var along := (upper*upper-lower*lower+distance*distance)/(2.*distance)
    var hint := hand.z if leg else Vector3(.8 if side=="L" else -.8,-1,0)
    var pole := hint.slide(axis).normalized()
    var mid := axis*along+pole*sqrt(maxf(0.,upper*upper-along*along))
    var twist := Quaternion((b.origin-a.origin).normalized(),mid.normalized())
    orient(rig,shoulder,Basis(twist)*a.basis.orthonormalized())
    b=rig.get_bone_global_pose(elbow)
    c=rig.get_bone_global_pose(wrist)
    twist=Quaternion((c.origin-b.origin).normalized(),(axis*distance-mid).normalized())
    orient(rig,elbow,Basis(twist)*b.basis.orthonormalized())
    orient(rig,wrist,hand)

static func blade(rig: Skeleton3D,key: String,t: float,length: float) -> void:
    var id := rig.find_bone("WristR")
    if key in ["Guard","WalkGuard","Block"]:
        var shoulder := rig.get_bone_global_pose(rig.find_bone("ArmR")).origin
        var span := rig.get_bone_pose_scale(rig.find_bone("ArmR")).x
        var guard := Vector3(.04,-.185+.023*sin(TAU*t),.31)
        if key=="Block":
            guard=guard.lerp(Vector3(.15,.006,.39),smoothstep(0.,.24,t)*(1.-smoothstep(.57,1.,t)))
        var rotation := Basis(Quaternion(BLADE.normalized(),Vector3(.39,.6,.7).normalized()))
        reach(rig,"R",shoulder+span*guard,rotation)
    var wrist := rig.get_bone_global_pose(id)
    var current := (wrist.basis*BLADE).normalized()
    var dir := current
    if key in ["Guard","WalkGuard","Block"]:
        var raised := .96 if key=="Block" else .49
        dir=Vector3(.45,raised+.04*sin(TAU*t),.72).normalized()
    elif key=="Thrust":
        var extension := smoothstep(.16,.43,t)*(1.-smoothstep(.58,.98,t))
        dir=Vector3(-.28*(1.-extension),.46*(1.-extension),1.).normalized()
    elif key in ["Slash","Combo","HeavyCombo"]:
        # Build the sweep in a fixed frame. Shortest-arc corrections from the moving
        # wrist can flip 180 degrees when its original blade points back at the arm.
        var hits: Array=Actions.EVENTS[key].hit
        var swing := -1.
        for i in hits.size():
            var span := .11 if key=="Slash" else (.065 if key=="Combo" else .055)
            var progress := smoothstep(hits[i]-span,hits[i]+span,t)
            swing+=progress*(2. if i%2==0 else -2.)
        var recover := smoothstep(hits.back()+.12,1.,t)
        dir=Vector3(.96*swing,-.62*swing,.85).normalized().slerp(Vector3(-.38,.38,.84).normalized(),recover)
        wrist.basis=Basis(Quaternion(BLADE.normalized(),Vector3.BACK))
        current=Vector3.BACK
    # The guard and point must clear the actor-local floor even on short rigs.
    var low := (.105-rig.position.y/rig.scale.y-wrist.origin.y)/length
    if dir.y<low:
        var horizontal := Vector3(dir.x,0,dir.z).normalized()
        if horizontal.length_squared()<.5:
            horizontal=Vector3.BACK
        low=clampf(low,-1.,1.)
        dir=horizontal*sqrt(maxf(0.,1.-low*low))+Vector3.UP*low
    orient(rig,id,Basis(Quaternion(current,dir))*wrist.basis.orthonormalized())

static func spell(rig: Skeleton3D,key: String,t: float) -> void:
    var casting := key.ends_with("Cast")
    var reach_out := smoothstep(.12,.4,t)*(1.-smoothstep(.53,1.,t)) if casting else 0.
    var gather := sin(TAU*t)*.04 if not casting else -.055*sin(PI*minf(t/.4,1.))
    var shoulder := rig.get_bone_global_pose(rig.find_bone("ArmL")).origin
    var span := rig.get_bone_pose_scale(rig.find_bone("ArmL")).x
    var aim := Vector3(-.09+.12*reach_out,-.11+gather+.13*reach_out,.285+.225*reach_out)
    var hand := Basis(Vector3.RIGHT,-1.24-.33*reach_out)
    reach(rig,"L",shoulder+span*aim,hand)

static func staff(rig: Skeleton3D) -> void:
    var axis := Vector3(.78,.58,.22).normalized()
    var arm_scale := rig.get_bone_pose_scale(rig.find_bone("ArmR")).x
    var grip := rig.get_bone_global_pose(rig.find_bone("Chest")).origin+Vector3(-.155,-.11*arm_scale,.31*arm_scale)
    var right := Basis(Quaternion(SHAFT.normalized(),axis))
    var left := Basis(Quaternion(PALM.normalized(),axis))
    reach(rig,"R",grip-right*RIGHT,right)
    reach(rig,"L",grip+.38*axis-left*LEFT,left)

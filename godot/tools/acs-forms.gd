extends SceneTree
const ROOT = "res://assets/cultivation-together/characters/"
const INK = "263334"
const JADE = "288477"
const IVORY = "f5edd6"
const BRASS = "c9a35c"
const WOOD = "a26a43"
const RED = "b94a3d"
const BLUE = "285679"
const MINT = "72ada4"
const SAND = "d4bd8b"
const KIN = ["YGPanda","YGRabbit","YGChicken","YGWolf","YGSnake","YGBoar","YGBear","YGTurtle","YGFrog","YGCat","YGCattle","YGTiger","YGTiger-white"]
const LONG = ["JYLongpuNight","JYLongpuDay","JYZhuLongENian","JYZhuLongShanNian"]
var surface: SurfaceTool
var bone = 5
var steps = 8
var summary = {}
var entries = []

func spindle(point, radii, tint, axis = Vector3.UP, profile = [0.,.73,1.,.73,0.]):
    var basis = Basis(Quaternion(Vector3.UP,axis.normalized()))
    var rings = []
    for level in profile.size():
        var ring = []
        for side in steps:
            var angle = TAU*side/steps
            var vertex = Vector3(cos(angle)*profile[level],2.*level/(profile.size()-1)-1.,sin(angle)*profile[level])
            ring.append(point + basis*(vertex*radii))
        rings.append(ring)
    for level in range(1,rings.size()):
        for side in steps:
            var next = (side+1)%steps
            var quad = [rings[level-1][side],rings[level-1][next],rings[level][next],rings[level][side]]
            for order in [[0,2,1],[0,3,2]]:
                var normal = (quad[order[2]]-quad[order[0]]).cross(quad[order[1]]-quad[order[0]])
                if normal.length_squared()<1e-16: continue
                for corner in order:
                    surface.set_normal(normal.normalized())
                    surface.set_color(Color(tint).srgb_to_linear())
                    surface.set_bones(PackedInt32Array([bone,0,0,0]))
                    surface.set_weights(PackedFloat32Array([1,0,0,0]))
                    surface.add_vertex(quad[corner])

func rod(start, end, radius, tint, taper = .85):
    var axis = end-start
    spindle((start+end)*.5,Vector3(radius,axis.length()*.5,radius),tint,axis,[0.,1.,taper,0.])

func mask(kind):
    var fur = [IVORY,IVORY,SAND,"40605d",JADE,WOOD,WOOD,"78965c","78965c","40605d",SAND,WOOD,IVORY][kind]
    var head = Vector3(0,1.607,.026)
    var flat = kind in [4,7,8]
    spindle(head,Vector3(.163,.123 if flat else .165,.148),fur)
    spindle(head+Vector3(0,-.058,.084),Vector3(.13,.082,.103),IVORY if kind!=5 else SAND)
    for signum in [-1,1]:
        var lateral = Vector3.RIGHT*signum
        var ear = head+lateral*.118+Vector3.UP*.118
        if kind in [0,6,11,12]:
            spindle(ear,Vector3(.068,.071,.039),INK)
            spindle(ear+Vector3.BACK*.022,Vector3(.042,.046,.024),SAND)
        elif kind in [1,3,5,9,10]:
            var length = [.0,.212,.0,.115,.0,.078,.0,.0,.0,.089,.08][kind]
            var tilt = Vector3(signum*(1.8 if kind in [5,10] else .33),1,-.22)
            ear += tilt.normalized()*length*.45
            spindle(ear,Vector3(.065,length,.04),fur,tilt,[0.,1.,.82,.53,0.])
            spindle(ear+Vector3.BACK*.023,Vector3(.041,length*.8,.024),RED if kind==1 else SAND,tilt,[0.,1.,.65,0.])
        var eye = head+lateral*.079+Vector3(0,.027,.125)
        if kind==8: eye+=Vector3(0,.071,-.044)
        spindle(eye,Vector3(.054,.066 if kind==0 else .044,.039),INK,Vector3(-signum*.45,1,0))
        spindle(eye+Vector3.BACK*.034,Vector3(.024,.019,.012),BRASS if kind!=8 else IVORY)
        spindle(eye+Vector3.BACK*.045,Vector3(.008,.016,.006),INK)
        if kind in [5,10]:
            var root_point = head+lateral*(.095 if kind==10 else .085)+Vector3(0,.083 if kind==10 else -.095,.0 if kind==10 else .13)
            rod(root_point,root_point+lateral*.11+Vector3.UP*.19,.05,IVORY,.28)
        if kind in [11,12,9,3]:
            for stripe in 3:
                rod(head+lateral*.112+Vector3(0,.086-stripe*.05,.112),head+lateral*.185+Vector3(0,.124-stripe*.063,.01),.028,INK if kind!=3 else IVORY,.32)
        if kind==4: spindle(head+lateral*.143,Vector3(.097,.195,.046),JADE,Vector3(signum*.33,1,0))
    if kind==2:
        for ridge in 3: spindle(head+Vector3(0,.16,-.083+.075*ridge),Vector3(.039,.11-ridge*.018,.057),RED)
        rod(head+Vector3(0,0,.105),head+Vector3(0,-.066,.31),.073,BRASS,.13)
        spindle(head+Vector3(0,-.119,.14),Vector3(.04,.075,.035),RED)
    elif kind==5:
        spindle(head+Vector3(0,-.041,.173),Vector3(.084,.055,.042),RED)
        for side in [-1,1]: spindle(head+Vector3(side*.033,-.04,.212),Vector3(.014,.021,.01),INK)
    elif flat:
        spindle(head+Vector3(0,-.063,.179),Vector3(.086,.009,.011),INK)
    else: spindle(head+Vector3(0,-.019,.183),Vector3(.041,.028,.023),INK)
    if kind in [11,12,4]: rod(head+Vector3(0,.199,-.01),head+Vector3(0,.04,.18),.032,INK if kind!=4 else BRASS,.3)
    bone=1
    if kind==7:
        bone=3
        spindle(Vector3(0,1.18,-.173),Vector3(.305,.37,.145),SAND)
        spindle(Vector3(0,1.18,-.203),Vector3(.255,.33,.15),"40605d")
        spindle(Vector3(0,1.18,-.332),Vector3(.136,.192,.039),JADE)
        bone=1
    if kind==2:
        for plume in range(-2,3): spindle(Vector3(.075*plume,1.07,-.3),Vector3(.065,.29,.067),[JADE,BLUE,INK,BLUE,JADE][plume+2],Vector3(.38*plume,1,-1))
    elif kind in [0,1,6,7,8]: spindle(Vector3(0,.939,-.156),Vector3(.093,.102,.108),IVORY if kind==1 else fur)
    else:
        var last = Vector3(0,.96,-.092)
        for index in 8:
            var angle = (index+1)*.48
            var tip = Vector3(.25*(1-cos(angle)),.94-.23*sin(angle),-.16-.052*index)
            if kind==5: tip = Vector3(.13*sin(angle),1.04-.114*cos(angle),-.18-.02*index)
            var width = (.112 if kind in [3,4] else .058)*(1.-.055*index)
            rod(last.lerp(tip,-.39),tip.lerp(last,-.39),width,INK if (kind>=11 and index%2==0) or index==7 else fur)
            last=tip
        if kind in [3,10]: spindle(last,Vector3(.07,.118,.065),IVORY if kind==3 else INK)
func puppet():
    bone=1
    spindle(Vector3(0,.92,0),Vector3(.184,.159,.128),INK)
    bone=2
    for tier in 3: spindle(Vector3(0,1.+tier*.062,0),Vector3(.168,.062,.128),BRASS if tier==0 else WOOD)
    bone=3
    spindle(Vector3(0,1.273,0),Vector3(.246,.235,.152),WOOD,Vector3.UP,[0.,.78,1.,.94,0.])
    for face in [-1,1]:
        for ring in 3: spindle(Vector3(0,1.295,face*(.139+.021*ring)),Vector3(.118-ring*.029,.118-ring*.029,.034),[INK,BRASS,JADE][ring])
    bone=4
    spindle(Vector3(0,1.443,0),Vector3(.091,.108,.086),INK)
    bone=5
    spindle(Vector3(0,1.544,0),Vector3(.147,.106,.125),WOOD,Vector3.UP,[0.,.88,1.,.96,0.])
    spindle(Vector3(0,1.546,.105),Vector3(.132,.045,.026),INK)
    spindle(Vector3(0,1.604,0),Vector3(.154,.046,.144),"40605d")
    spindle(Vector3(0,1.633,0),Vector3(.071,.017,.071),JADE)
    for side in [-1,1]:
        var suffix = "L" if side==1 else "R"
        bone=5
        spindle(Vector3(side*.052,1.55,.13),Vector3(.036,.016,.009),MINT)
        for pair in [["Arm","Elbow",.101],["Elbow","Wrist",.089],["Thigh","Knee",.103],["Knee","Foot",.087]]:
            bone=rig.find_bone(pair[0]+suffix)
            var start=rig.get_bone_global_rest(bone).origin
            var end=rig.get_bone_global_rest(rig.find_bone(pair[1]+suffix)).origin
            spindle(start,Vector3.ONE*pair[2]*.91,INK)
            rod(start.lerp(end,-.21),end.lerp(start,-.23),pair[2],WOOD,.78)
            for ratio in [.21,.78]: rod(start.lerp(end,ratio-.116),start.lerp(end,ratio+.116),pair[2]*1.04,BRASS if ratio<.5 else JADE)
            if pair[0]=="Arm": spindle(start+Vector3(side*.041,.011,0),Vector3(.139,.116,.154),"40605d")
        bone=rig.find_bone("Wrist"+suffix)
        spindle(Vector3(side*.265,.798,.037),Vector3(.081,.122,.073),WOOD)
        bone=rig.find_bone("Foot"+suffix)
        spindle(Vector3(side*.131,.091,.053),Vector3(.102,.091,.158),INK,Vector3.UP,[0.,1.,.94,.7,0.])

var rig: Skeleton3D
func dragon(kind):
    var main=[BLUE,IVORY,RED,JADE][kind]
    var trim=[MINT,BRASS,INK,SAND][kind]
    bone=5
    for side in [-1,1]:
        var start=Vector3(side*.067,1.655,0)
        var fork=Vector3(side*(.18+.021*kind),1.733,-.097)
        rod(start.lerp(fork,-.35),fork.lerp(start,-.36),.046,trim,.61)
        rod(fork.lerp(start,.23),fork+Vector3(side*.093,.097,-.12),.039,trim,.14)
        if kind>=2: rod(fork+Vector3(0,-.04,0),fork+Vector3(side*.139,.071,.04),.028,trim,.18)
        spindle(Vector3(side*.135,1.616,-.02),Vector3(.053,.143,.033),main,Vector3(side,.48,-.47),[0.,1.,.67,0.])
        bone=3
        for layer in range(2+kind%2):
            spindle(Vector3(side*(.219+.032*layer),1.394-.061*layer,-.019),Vector3(.117,.079,.167),main if layer!=1 else trim,Vector3(-side*.34,1,0))
        bone=5
    bone=3
    for index in 5:
        spindle(Vector3(0,1.365-.09*index,-.166),Vector3(.195-.018*index,.152,.057),main if index%2==0 else trim,Vector3.UP,[0.,.78,1.,0.])
    bone=1
    var last=Vector3(0,.99,-.09)
    for index in 6:
        var end=Vector3(.069*index,.89-.22*sin(index*.73),-.2-.067*index)
        rod(last.lerp(end,-.46),end.lerp(last,-.45),.09-index*.009,main if index!=4 else trim)
        last=end
    spindle(last,Vector3(.072,.169,.039),trim,Vector3(.6,1,-.2),[0.,1.,.51,0.])

func build(id, family, kind, lod):
    var actor=load(ROOT+"npc_guard/"+lod+".scn").instantiate()
    rig=actor.get_node("Rig")
    var skin=rig.get_child(0).skin
    assert(rig.get_bone_count()==80)
    for part in rig.get_children():
        if family==0 or part.name=="Profession" or (family==1 and (part.name.begins_with("ink-h") or part.name.begins_with("ink-fringe"))): part.free()
    surface=SurfaceTool.new()
    surface.begin(Mesh.PRIMITIVE_TRIANGLES)
    steps=6 if lod=="far" else 8
    bone=5
    if family==0:
        rig.transform=Transform3D.IDENTITY
        puppet()
    elif family==1: mask(kind)
    else:
        actor.phong_color=Color([BLUE,SAND,RED,JADE][kind])
        dragon(kind)
    if family!=1:
        rig.rotate_y(PI)
    var part=MeshInstance3D.new()
    part.name=id
    surface.index()
    part.mesh=surface.commit()
    var mat=StandardMaterial3D.new()
    mat.vertex_color_use_as_albedo=true
    mat.roughness=.88
    part.mesh.surface_set_material(0,mat)
    part.skin=skin
    part.skeleton=".."
    rig.add_child(part)
    part.owner=actor
    var folder=["acs_puppet/","acs_yaoguai/"+id+"/","acs_dragon_servants/"+id+"/"][family]
    if family==1:
        var wear=part.duplicate()
        save(wear,folder+"wear.scn",2000)
        wear.free()
        part.free()
        var mounted=load(ROOT+folder+"wear.scn").instantiate()
        rig.add_child(mounted)
        mounted.owner=actor
        assert(mounted.get_node(mounted.skeleton)==rig)
        rig.rotate_y(PI)
    var path="preview/"+id+".scn" if family==1 else folder+lod+".scn"
    save(actor,path,8000)
    if lod=="near":
        var index=entries.size()
        entries.append({"file":"characters/"+path,"group":id,"x":(index%6-2.5)*1.95,"z":(floor(index/6.)-1)*2.15})
    actor.free()

func save(model,path,limit):
    DirAccess.make_dir_recursive_absolute(ROOT+path.get_base_dir())
    var packed=PackedScene.new()
    var result=packed.pack(model)
    if result==OK: result=ResourceSaver.save(packed,ROOT+path)
    assert(result==OK)
    var fresh=ResourceLoader.load(ROOT+path,"",ResourceLoader.CACHE_MODE_IGNORE).instantiate()
    var parts=fresh.find_children("*","MeshInstance3D",true,false)
    if fresh is MeshInstance3D: parts.append(fresh)
    var total=0
    for part in parts:
        total+=part.mesh.get_faces().size()/3
    summary[path]=total
    print(path," ",total)
    assert(total>0 and total<=limit)
    fresh.free()

func _initialize():
    for lod in ["near","far"]:
        build("Puppet",0,0,lod)
        for kind in LONG.size(): build(LONG[kind],2,kind,lod)
    for kind in KIN.size(): build(KIN[kind],1,kind,"near")
    for index in 3: entries.append({"file":["ct_well.glb","ct_stove.glb","ct_store.glb"][index],"group":"reference","x":(index-1)*3.4,"z":-5.3})
    FileAccess.open("res://entries.json",FileAccess.WRITE).store_string(JSON.stringify(entries))
    FileAccess.open("res://metrics.json",FileAccess.WRITE).store_string(JSON.stringify(summary))
    quit()


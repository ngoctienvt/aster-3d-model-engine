extends RefCounted
# Cache only rendered output. A headless check must never mask a later visual change.
const CODE := ["character/wardrobe.gd","character/dynamics.gd","character/paint.gd","character/stature.gd","character/slots.gd",
    "character/complexion/lian.res","character/complexion/silktail.res",
    "character/complexion/xian-face.res","character/complexion/xian-robe.res","character/stylized.gdshader",
    "character/inkwash.gdshader","character/ink-line.gdshader","character/complexion/ink-face-open.res","character/complexion/ink-face-closed.res",
    "character/complexion/ink-mountain.res","character/complexion/ink-bamboo.res",
    "character/actions.gd","character/contacts.gd","character/pose-blend.gd","character/portrait.gdshader",
    "character/footwork.gd","character/prop-contact.gd","character/humanoid.gd","character/design.gd",
    "character/complexion/anime-plait-shadow.res","character/complexion/anime-swept-shadow.res",
    "character/complexion/tide-brocade.res","character/atelier-satin.gdshader","character/atelier-aura.gdshader",
    "character/anime-toon.gdshaderinc","character/anime-pixel.gdshaderinc",
    "character/anime-light.gd","character/anime-face-light.gdshaderinc","character/anime-rim.gdshaderinc","character/anime-outline.gdshaderinc","character/anime-hair-light.gdshaderinc",
    "character/anime-edge.gdshader","character/anime-hair.gdshader",
    "character/complexion/anime-mist-shadow.res",
    "character/complexion/anime-cascade-shadow.res","character/complexion/anime-bob-shadow.res",
    "character/complexion/anime-buns-shadow.res","character/complexion/anime-sdf.res","character/complexion/anime-ramp.res",
    "character/anime.gdshader","character/toon.gdshader","character/edge.gdshader","character/parts/bind.res","character/parts/motion.res",
    "studio/stage.gd","studio/sky.gdshader","studio/dais.gdshader","agent/proof.gd","agent/compare.gd","project.godot"]
const AREAS := {
    "face":["head","hair","facewear","jewels","Eyes","Cheeks","Jaw","iris","dye_hair","skin","face_sdf","art"]+preload("res://character/stature.gd").FACE_FIELDS+preload("res://character/stature.gd").ANIME_FIELDS,
    "hands":["weapon","offhand"],"back":["back","train","tail","neck"],
    "outfit":["top","arms","skirt","shoulders","boots","belt","pouch","fabric","gold","brocade"],
    "body":["Frame","Waist","Build","Height","Junior","Elder","Cranium","Legs","NeckLength","NeckWidth","body"]
}

static func fingerprint(actor, size: Vector2i) -> Dictionary:
    var state := {"system":Engine.get_version_info().string,"resolution":str(size)}
    var scripts := ""
    for item in CODE:
        if FileAccess.file_exists("res://"+item):
            scripts += FileAccess.get_sha256("res://"+item)
    if not OS.has_feature("editor"):
        scripts+=str(FileAccess.get_modified_time(OS.get_executable_path()))
    state.library=scripts.sha256_text()
    for slot in actor.worn:
        var id: String = actor.worn[slot].name
        state[slot]=id+":"+FileAccess.get_sha256(actor.worn[slot].mesh.resource_path)
    for key in actor.Design.MAPS:
        if key in actor.design.get("assets",{}):
            state[key]=FileAccess.get_sha256(actor.Design.path(actor.design.assets[key]))
    if "art" in actor.design:
        state.art=JSON.stringify(actor.design.art)
    for key in actor.dyes:
        state["dye_hair" if key=="hair" else key]=actor.dyes[key]
    for key in actor.proportions:
        state[key]=snappedf(float(actor.proportions[key]),.0001)
    return state

static func area(old: Dictionary, now: Dictionary) -> String:
    if not old.get("library") is String or old.get("library")!=now.get("library"):
        return "overview"
    var selected: Array[String]=[]
    for region in AREAS:
        for key in AREAS[region]:
            if typeof(old.get(key))!=typeof(now.get(key)) or old.get(key)!=now.get(key):
                selected.append(region)
                break
    if selected.size()==1:
        return selected[0]
    if selected.is_empty():
        return ""
    return "overview"

static func read_index(file: String) -> Dictionary:
    if not FileAccess.file_exists(file):
        return {}
    var stream := FileAccess.open(file,FileAccess.READ)
    if not stream or stream.get_length()>65536:
        return {}
    var value = JSON.parse_string(stream.get_as_text())
    return value if value is Dictionary else {}

static func write(file: String, data: Dictionary) -> bool:
    var f:=FileAccess.open(file,FileAccess.WRITE)
    if not f:
        return false
    f.store_line(JSON.stringify(data,"  "))
    f.flush()
    return f.get_error()==OK

static func difference(before: Image, after: Image, path: String) -> Dictionary:
    if before==null or before.get_size()!=after.get_size():
        return {}
    var width:=after.get_width()
    var height:=after.get_height()
    var votes:=[0,0,0,0]
    var changes:=0
    for y in height:
        for x in width:
            var a:=before.get_pixel(x,y)
            var b:=after.get_pixel(x,y)
            var gap:=maxf(absf(a.r-b.r),maxf(absf(a.g-b.g),absf(a.b-b.b)))
            if gap>5./255.:
                votes[int(x>=width/2.)+2*int(y>=height/2.)]+=1
                changes+=1
    var result:={"changed_pixels":changes,"changed_pct":snappedf(100.*changes/(width*height),.001)}
    if changes==0:
        return result
    var top:=votes.find(votes.max())
    var tile:=Vector2i(width>>1,height>>1)
    var box:=Rect2i(Vector2i(top%2,top>>1)*tile,tile)
    var comparison:=Image.create(width,tile.y,false,Image.FORMAT_RGB8)
    before.convert(Image.FORMAT_RGB8)
    comparison.blit_rect(before,box,Vector2i.ZERO)
    comparison.blit_rect(after,box,Vector2i(tile.x,0))
    if comparison.save_png(path)==OK:
        result.pair=path
        result.tile=top
    return result

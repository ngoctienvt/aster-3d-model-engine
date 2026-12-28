extends RefCounted
const Slots := preload("res://character/slots.gd")
const PAINT := preload("res://character/toon.gdshader")
const OUTLINE := preload("res://character/edge.gdshader")
const COMPLEXION := "res://character/complexion/lian.res"
const STRANDS := "res://character/complexion/silktail.res"
const XIAN_FACE := "res://character/complexion/xian-face.res"
const XIAN_ROBE := "res://character/complexion/xian-robe.res"

const INK_LINE := {"ink-face":.0011,"ink-skin":.0010,"ink-hair":.0013,"ink-cloth":.0014,"ink-prop":.0011}

static func ink(label: String) -> ShaderMaterial:
    var mat := ShaderMaterial.new()
    mat.resource_local_to_scene = true
    mat.resource_name = label
    mat.shader = preload("res://character/inkwash.gdshader")
    mat.set_shader_parameter("layer",Slots.INK.find(label))
    var maps := {"ink-face":["face_open","face_closed"],"ink-cloth":["mountain","bamboo"],"ink-prop":["bamboo"]}
    for key: String in maps.get(label,[]):
        mat.set_shader_parameter(key,load("res://character/complexion/ink-"+key.replace("_","-")+".res"))
    var line := ShaderMaterial.new()
    line.shader = preload("res://character/ink-line.gdshader")
    line.set_shader_parameter("thickness",INK_LINE[label])
    if label in ["ink-face","ink-skin"]:
        line.set_shader_parameter("ink",Color("5b3a30"))
    mat.next_pass = line
    return mat

static func anime_edge(color: Color, width: float, pixels: float) -> ShaderMaterial:
    var outline := ShaderMaterial.new()
    outline.resource_local_to_scene = true
    outline.shader = preload("res://character/anime-edge.gdshader")
    outline.set_shader_parameter("ink",color)
    outline.set_shader_parameter("thickness",width)
    outline.set_shader_parameter("width_px",pixels)
    return outline

static func make(label: String) -> ShaderMaterial:
    if label in Slots.INK:
        return ink(label)
    var mat := ShaderMaterial.new()
    mat.resource_local_to_scene = true
    mat.resource_name = label
    if label in Slots.SATIN:
        if label=="aura":
            mat.shader = preload("res://character/atelier-aura.gdshader")
            return mat
        mat.shader = preload("res://character/atelier-satin.gdshader")
        mat.set_shader_parameter("layer",Slots.SATIN.find(label))
        if label=="tide-brocade":
            mat.set_shader_parameter("brocade",load("res://character/complexion/tide-brocade.res"))
        return mat
    if label=="anime-hair":
        mat.shader = preload("res://character/anime-hair.gdshader")
        mat.set_shader_parameter("band_ramp",load("res://character/complexion/anime-ramp.res"))
        mat.next_pass = anime_edge(Color("201c35"),.00034,.86)
        return mat
    if label in Slots.ANIME:
        mat.shader = preload("res://character/anime.gdshader")
        mat.set_shader_parameter("layer",Slots.ANIME.find(label))
        if label=="anime-skin":
            mat.set_shader_parameter("face_sdf",load("res://character/complexion/anime-sdf.res"))
            mat.next_pass = anime_edge(Color("763a3e"),.00050,1.08)
        return mat
    if label in Slots.CHIBI:
        mat.shader = preload("res://character/stylized.gdshader")
        mat.set_shader_parameter("layer", Slots.CHIBI.find(label))
        var tex_path := XIAN_FACE if label == "porcelain" else (XIAN_ROBE if label == "brocade" else "")
        if not tex_path.is_empty() and ResourceLoader.exists(tex_path, "Texture2D"):
            var map := load(tex_path) as Texture2D
            if map:
                mat.set_shader_parameter("detail_map", map)
                mat.set_shader_parameter("detail_mix", 1.)
        return mat
    if label in Slots.PORTRAIT:
        mat.shader = preload("res://character/portrait.gdshader")
        mat.set_shader_parameter("layer",Slots.PORTRAIT.find(label))
        var path := STRANDS if label in ["fibres","cards"] else COMPLEXION
        if label in ["dermis","fibres","cards"] and ResourceLoader.exists(path,"Texture2D"):
            var skin_map := load(path) as Texture2D
            if skin_map:
                mat.set_shader_parameter("complexion",skin_map)
                mat.set_shader_parameter("complexion_mix",1.)
        return mat
    mat.shader = PAINT
    mat.set_shader_parameter("layer", Slots.MATERIALS.find(label))
    if label in ["cloth","hair","skin","face","gold"]:
        var edge := ShaderMaterial.new()
        edge.shader = OUTLINE
        var col := Color("392641")
        if label=="hair":
            col = Color("675074")
            edge.set_shader_parameter("thickness",0.00059)
        elif label in ["skin","face"]:
            col = Color("9c5352")
            edge.set_shader_parameter("thickness",0.00067)
        elif label=="gold":
            edge.set_shader_parameter("thickness",0.00036)
        edge.set_shader_parameter("ink",col)
        mat.next_pass = edge
    return mat

static func apply(material: ShaderMaterial, dyes: Dictionary) -> void:
    for key: String in Slots.DYES:
        var value := Color(0.,0.,0.,0.)
        if key in dyes:
            value = Color.from_string(dyes[key],value)
        material.set_shader_parameter("dye_"+key,value)
        if key=="hair" and material.resource_name=="anime-hair" and material.next_pass is ShaderMaterial:
            material.next_pass.set_shader_parameter("pigment",value)

extends RefCounted
const Slots := preload("res://character/slots.gd")
const PAINT := preload("res://character/toon.gdshader")
const OUTLINE := preload("res://character/edge.gdshader")

static func make(label: String) -> ShaderMaterial:
    var mat := ShaderMaterial.new()
    mat.resource_local_to_scene = true
    mat.resource_name = label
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

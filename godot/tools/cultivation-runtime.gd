extends Node3D

@export_enum("near", "far") var lod: String = "near"
@export var phong_color := Color.WHITE:
    set(value):
        phong_color = value
        if is_node_ready():
            apply_color()

func _ready() -> void:
    apply_color()

func apply_color() -> void:
    for part in $Rig.get_children():
        if part is MeshInstance3D:
            for surface in part.mesh.get_surface_count():
                var material := part.get_surface_override_material(surface) as ShaderMaterial
                if material and material.resource_name == "ink-cloth":
                    material.set_shader_parameter("dye_fabric", phong_color)

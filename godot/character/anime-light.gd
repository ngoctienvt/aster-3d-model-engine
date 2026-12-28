@tool
extends Node
## Per-character light binding, adapted from evident0/Face_Toon_Shader (MIT).
## Aster uses a +Z face and the vector *toward* the light. See anime-licenses.txt.
const DEFAULT := Vector3(-.48,.64,.58)

## Optional priority over visible lights in the same world. The group
## aster_key_light takes precedence over other automatic candidates.
@export var source: DirectionalLight3D
var _suns: Array[DirectionalLight3D] = []
var _discover := true
var _last_direction := Vector3.ZERO
var _rig: Skeleton3D
var _preview: Array[ShaderMaterial] = []

func _ready() -> void:
    _rig = get_parent().get_node_or_null("Rig") as Skeleton3D
    if not _rig:
        set_process(false)
        return
    get_tree().node_added.connect(_notice)
    get_tree().node_removed.connect(_notice)
    if Engine.is_editor_hint():
        # The gameplay script is deliberately inactive in the editor.
        for item in _rig.get_children():
            if item is MeshInstance3D and item.mesh:
                for i in item.mesh.get_surface_count():
                    var mat := item.get_surface_override_material(i) as ShaderMaterial
                    if mat and mat not in _preview:
                        _preview.append(mat)
        _rig.skeleton_updated.connect(_preview_axes)
        _preview_axes()
        refresh()

func _exit_tree() -> void:
    if get_tree().node_added.is_connected(_notice):
        get_tree().node_added.disconnect(_notice)
        get_tree().node_removed.disconnect(_notice)
    if is_instance_valid(_rig) and _rig.skeleton_updated.is_connected(_preview_axes):
        _rig.skeleton_updated.disconnect(_preview_axes)
    _suns.clear()
    _preview.clear()

static func head_axes(rig: Skeleton3D) -> Basis:
    var joint := rig.find_bone("Head")
    var pose := rig.get_bone_global_pose(joint).basis*rig.get_bone_global_rest(joint).basis.inverse()
    return pose.orthonormalized()

func _preview_axes() -> void:
    var axes := head_axes(_rig)
    for mat in _preview:
        if mat.resource_name in ["anime-skin","anime-eye"]:
            RenderingServer.material_set_param(mat.get_rid(),"head_axes",axes)

func _notice(node: Node) -> void:
    if node is DirectionalLight3D:
        _discover=true

func _usable(lamp: DirectionalLight3D) -> bool:
    return is_instance_valid(lamp) and lamp.is_inside_tree() and lamp.is_visible_in_tree() and \
        lamp.light_energy>0. and not lamp.light_negative and lamp.get_world_3d()==_rig.get_world_3d()

func _key() -> DirectionalLight3D:
    if _usable(source):
        return source
    if _discover:
        _suns.clear()
        var scene: Node = get_tree().edited_scene_root if Engine.is_editor_hint() else get_viewport()
        if not scene:
            return null
        if scene is DirectionalLight3D:
            _suns.append(scene)
        for node in scene.find_children("*","DirectionalLight3D",true,false):
            _suns.append(node)
        _discover=false
    var best: DirectionalLight3D
    for lamp in _suns:
        if not _usable(lamp):
            continue
        if lamp.is_in_group("aster_key_light"):
            return lamp
        if not best or lamp.light_energy>best.light_energy:
            best=lamp
    return best

func refresh() -> void:
    _last_direction=Vector3.ZERO
    _discover=true
    if is_inside_tree() and _rig:
        _process(0.)

func _process(_delta: float) -> void:
    var lamp := _key()
    var direction := lamp.global_basis.z.normalized() if lamp else DEFAULT
    if not direction.is_finite() or direction.is_zero_approx() or _last_direction.is_equal_approx(direction):
        return
    _last_direction=direction
    if Engine.is_editor_hint():
        # GPU-only preview changes cannot dirty or overwrite saved ShaderMaterials.
        for mat in _preview:
            RenderingServer.material_set_param(mat.get_rid(),"sunshine",direction)
    else:
        get_parent()._apply_key_direction(direction)

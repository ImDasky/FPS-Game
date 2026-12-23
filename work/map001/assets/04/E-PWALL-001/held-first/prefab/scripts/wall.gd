extends Node3D
## Standalone E-PWALL-001 visual state container.
## States are chosen explicitly by an art reviewer, never calculated from impact.
## No player, destruction rules, interaction/aiming, damage, networking or game integration.

signal art_state_changed(state: int)

enum ArtState { INTACT, DAMAGED, DESTROYED }
const FRAGMENT_ART = preload("res://art/epwall_fragments.glb")
const FRAGMENT_LAYER := 16
const PREVIEW_TRAY_LAYER := 32
const FRAGMENT_LIFE_SECONDS := 1.75
const FRAGMENT_POSITIONS := [
    Vector3(1.59, 1.29, .25), Vector3(1.77, 1.43, .36),
    Vector3(1.84, 1.72, .22), Vector3(1.96, 1.87, .43),
]
const FRAGMENT_BOUNDS := [
    Vector3(.172,.057,.103), Vector3(.134,.052,.121),
    Vector3(.108,.056,.135), Vector3(.142,.049,.094),
]

@onready var _visuals := [get_node("Visuals/Intact"), get_node("Visuals/Damaged"), get_node("Visuals/Destroyed")]
@onready var _proxies := [get_node("IntactEnvelope"), get_node("DamagedEnvelope"), get_node("DestroyedEnvelope")]
@onready var _effect_root: Node3D = get_node("InertPreviewFragments")

var art_state := ArtState.INTACT
var _detail_groups: Array[Node3D] = []
var _reduced_groups: Array[Node3D] = []
var _fragment_meshes: Array[Mesh] = []
var _fragments: Array[RigidBody3D] = []
var _time_remaining := 0.0

func _ready() -> void:
    for visual in _visuals:
        _detail_groups.append(visual.find_child("*_DetailLOD0", true, false) as Node3D)
        _reduced_groups.append(visual.find_child("*_ReducedLOD1", true, false) as Node3D)
    set_review_mesh_lod(0)
    # Review-only inert fragment art. Cache by exact author ID; scene never owns gameplay.
    var batch := FRAGMENT_ART.instantiate()
    var meshes: Array[Node] = batch.find_children("Fragment_*", "MeshInstance3D", true, false)
    meshes.sort_custom(func(a: Node,b: Node) -> bool: return String(a.name) < String(b.name))
    for n in meshes:
        _fragment_meshes.append((n as MeshInstance3D).mesh)
    batch.free()
    set_physics_process(false)

func set_art_state(requested: int, preview_fragments: bool = false) -> bool:
    if requested < ArtState.INTACT or requested > ArtState.DESTROYED or requested == art_state:
        return false
    _clear_preview_fragments()
    art_state = requested as ArtState
    for i in _visuals.size():
        _visuals[i].visible = i == art_state
        for n in _proxies[i].get_children():
            (n as CollisionShape3D).set_deferred(&"disabled", i != art_state)
    if preview_fragments and art_state != ArtState.INTACT:
        _add_preview_fragments()
    art_state_changed.emit(art_state)
    return true

func set_review_mesh_lod(level: int) -> bool:
    # Review-only visual LOD comparison; no world-runtime switching policy here.
    if level != 0 and level != 1:
        return false
    for i in _detail_groups.size():
        if _detail_groups[i] == null or _reduced_groups[i] == null:
            push_error("Exact E-PWALL-001 detail/reduced node names missing.")
            return false
        _detail_groups[i].visible = level == 0
        _reduced_groups[i].visible = level == 1
    return true

func fragment_count() -> int:
    return _fragments.size()

func _add_preview_fragments() -> void:
    if _fragment_meshes.size() != FRAGMENT_POSITIONS.size():
        push_error("The four exact independent preview fragment meshes did not import.")
        return
    _time_remaining = FRAGMENT_LIFE_SECONDS
    for i in FRAGMENT_POSITIONS.size():
        var body := RigidBody3D.new()
        body.name = "InertPreview%02d" % i
        body.position = FRAGMENT_POSITIONS[i]
        body.rotation = Vector3(.06 * (i + 1), -.11 * (i + 1), .04 * i)
        body.collision_layer = FRAGMENT_LAYER
        body.collision_mask = PREVIEW_TRAY_LAYER
        body.continuous_cd = true
        body.can_sleep = true
        var shape := CollisionShape3D.new()
        var block := BoxShape3D.new()
        block.size = FRAGMENT_BOUNDS[i]
        shape.shape = block
        body.add_child(shape)
        var display := MeshInstance3D.new()
        display.mesh = _fragment_meshes[i]
        body.add_child(display)
        _effect_root.add_child(body)
        _fragments.append(body)
    set_physics_process(true)

func _physics_process(delta: float) -> void:
    _time_remaining -= delta
    if _time_remaining <= 0.0:
        _clear_preview_fragments()

func _clear_preview_fragments() -> void:
    for body in _fragments:
        if is_instance_valid(body):
            # Remove native physics bodies immediately; release their nodes safely.
            _effect_root.remove_child(body)
            body.queue_free()
    _fragments.clear()
    _time_remaining = 0
    set_physics_process(false)

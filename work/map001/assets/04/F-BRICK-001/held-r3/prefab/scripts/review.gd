extends Node3D

@onready var chunk = get_node("F-BRICK-001")
@onready var camera: Camera3D = get_node("ReviewCamera")
@onready var hint: Label = get_node("ReviewHUD/Hint")
var other_side := false

func _ready() -> void:
    _pose()
    _refresh()

func _unhandled_key_input(event: InputEvent) -> void:
    if event.pressed and not event.is_echo():
        match event.physical_keycode:
            KEY_L: chunk.set_review_mesh_lod(1-chunk.lod)
            KEY_P: chunk.set_private_probe_enabled(not chunk.private_probe)
            KEY_TAB:
                other_side=not other_side
                _pose()
        _refresh()

func _pose() -> void:
    camera.position = Vector3(.191,.138,-.239) if other_side else Vector3(.221,.161,.24)
    camera.look_at(Vector3(.010,.030,0),Vector3.UP)

func _refresh() -> void:
    hint.text="F-BRICK-001   •   LOD%d   •   private static probe %s\nL · mesh detail   Tab · alternate side   P · isolated proxy" % [chunk.lod,"on" if chunk.private_probe else "off"]

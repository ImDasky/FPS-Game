extends Node3D

@onready var wall = get_node("E-PWALL-001")
@onready var camera: Camera3D = get_node("ReviewCamera")
@onready var label: Label = get_node("ReviewControls/Hint")
var reversed := false
var lod := 0
const STATE_NAMES := ["intact","damaged","remnant"]

func _ready() -> void:
    _align_camera()
    wall.art_state_changed.connect(_refresh)
    _refresh(wall.art_state)

func _unhandled_key_input(event: InputEvent) -> void:
    if event.pressed and not event.is_echo():
        match event.physical_keycode:
            KEY_SPACE:
                wall.set_art_state((wall.art_state+1)%3, true)
            KEY_R:
                wall.set_art_state(0)
            KEY_TAB:
                reversed = not reversed
                _align_camera()
            KEY_L:
                lod = 1-lod
                wall.set_review_mesh_lod(lod)
                _refresh(wall.art_state)

func _align_camera() -> void:
    camera.position = Vector3(3.31, 1.55, -3.75) if reversed else Vector3(3.58,1.55,4.59)
    camera.look_at(Vector3(1.,1.02,-.13),Vector3.UP)

func _refresh(state: int) -> void:
    label.text = "E-PWALL-001  •  %s  •  LOD%d\nSpace · next state    R · intact    Tab · opposite side    L · compare LOD" % [STATE_NAMES[state],lod]

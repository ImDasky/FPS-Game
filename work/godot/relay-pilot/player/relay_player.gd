extends CharacterBody3D
## Minimal local player for the Godot Relay pilot. World units are metres.
## Root is at the soles; gravity is world -Y and the default view points -Z.

@export var local_input_enabled := true:
	set(value):
		local_input_enabled = value
		if is_node_ready():
			_configure_local_input()

@export var capture_mouse_on_start := false
@export_range(0.1, 12.0, 0.1) var walk_speed := 4.0
@export_range(1.0, 80.0, 0.5) var acceleration := 24.0
@export_range(1.0, 80.0, 0.5) var braking := 32.0
## Radians per physical screen pixel, independent of render resolution.
@export_range(0.0001, 0.02, 0.0001) var mouse_sensitivity := 0.0022
## Radians per second at full stick deflection.
@export_range(0.1, 8.0, 0.1) var stick_sensitivity := 2.15

const PITCH_LIMIT := deg_to_rad(83.0)

@onready var head: Node3D = $Head
@onready var camera: Camera3D = $Head/Camera3D

func _ready() -> void:
	_configure_local_input()

func _configure_local_input() -> void:
	set_physics_process(local_input_enabled)
	set_process_unhandled_input(local_input_enabled)
	if local_input_enabled:
		_install_input_defaults()
		camera.make_current()
		if capture_mouse_on_start and DisplayServer.get_name() != "headless":
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif camera.is_current():
		camera.clear_current(false)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_ESCAPE:
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			get_viewport().set_input_as_handled()
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
			get_viewport().set_input_as_handled()
	elif event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		apply_look(event.screen_relative * mouse_sensitivity)

func _physics_process(delta: float) -> void:
	var look := Input.get_vector("relay_look_left", "relay_look_right", "relay_look_up", "relay_look_down")
	apply_look(look * stick_sensitivity * delta)
	var move_axes := Input.get_vector("relay_move_left", "relay_move_right", "relay_move_back", "relay_move_forward")
	step_motion(delta, move_axes)

## Input is angular change in radians: positive X looks right, positive Y looks down.
func apply_look(change: Vector2) -> void:
	rotate_y(-change.x)
	head.rotation.x = clampf(head.rotation.x - change.y, -PITCH_LIMIT, PITCH_LIMIT)

## For a local player this runs once per physics tick. Test or authority code may drive
## this explicitly once per physics tick with local_input_enabled=false. +Y input = forward.
func step_motion(delta: float, move_axes: Vector2) -> void:
	var axes := move_axes.limit_length(1.0)
	var direction := global_transform.basis.orthonormalized() * Vector3(axes.x, 0.0, -axes.y)
	var desired := Vector2(direction.x, direction.z) * walk_speed
	var rate := braking if desired.is_zero_approx() else acceleration
	var horizontal := Vector2(velocity.x, velocity.z).move_toward(desired, rate * delta)
	velocity.x = horizontal.x
	velocity.z = horizontal.y
	if not is_on_floor():
		velocity += get_gravity() * delta
	elif velocity.y < 0.0:
		velocity.y = 0.0
	move_and_slide()

## Do not replace bindings supplied by the host project, including deliberately
## empty ones. Default mappings are namespaced to coexist with other game actions.
func _install_input_defaults() -> void:
	_bind("relay_move_left", KEY_A, JOY_AXIS_LEFT_X, -1.0)
	_bind("relay_move_right", KEY_D, JOY_AXIS_LEFT_X, 1.0)
	_bind("relay_move_forward", KEY_W, JOY_AXIS_LEFT_Y, -1.0)
	_bind("relay_move_back", KEY_S, JOY_AXIS_LEFT_Y, 1.0)
	_bind("relay_look_left", 0, JOY_AXIS_RIGHT_X, -1.0)
	_bind("relay_look_right", 0, JOY_AXIS_RIGHT_X, 1.0)
	_bind("relay_look_up", 0, JOY_AXIS_RIGHT_Y, -1.0)
	_bind("relay_look_down", 0, JOY_AXIS_RIGHT_Y, 1.0)

func _bind(action: StringName, physical_key: int, axis: JoyAxis, direction: float) -> void:
	if InputMap.has_action(action):
		return
	InputMap.add_action(action, 0.18)
	if physical_key:
		var key_event := InputEventKey.new()
		key_event.physical_keycode = physical_key
		InputMap.action_add_event(action, key_event)
	var axis_event := InputEventJoypadMotion.new()
	axis_event.device = -1
	axis_event.axis = axis
	axis_event.axis_value = direction
	InputMap.action_add_event(action, axis_event)

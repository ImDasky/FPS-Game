extends Node3D
## Camera/input only. It follows the authority's replica; it never mutates the game body.
const LOOK := 0.0022
const EYE := 1.55
var camera := Camera3D.new()
var held: Dictionary = {}
var looking := false
var observed_key_events := 0
var observed_mouse_events := 0
var base_frame := Basis.IDENTITY

func _ready() -> void:
	camera.name="FirstPersonCamera"
	camera.position=Vector3(0,EYE,0);camera.near=0.04;camera.fov=75
	add_child(camera);camera.make_current()

func _input(event: InputEvent) -> void:
	if event is InputEventKey:
		if event.echo: return
		if event.physical_keycode in [KEY_W,KEY_S,KEY_A,KEY_D]:
			held[event.physical_keycode]=event.pressed;observed_key_events+=1
			get_viewport().set_input_as_handled()
		elif event.physical_keycode==KEY_ESCAPE and event.pressed:
			release_controls()
	elif event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT and event.pressed:
		looking=true
		if DisplayServer.get_name()!="headless" and OS.get_environment("G21_MODE") not in ["capture","verify"]: Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
		get_viewport().set_input_as_handled()
	elif event is InputEventMouseMotion and looking:
		rotate_y(-event.screen_relative.x*LOOK)
		camera.rotation.x=clampf(camera.rotation.x-event.screen_relative.y*LOOK,deg_to_rad(-83),deg_to_rad(83))
		observed_mouse_events+=1
		get_viewport().set_input_as_handled()

func release_controls() -> void:
	held.clear()
	looking=false
	if DisplayServer.get_name()!="headless" and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode=Input.MOUSE_MODE_VISIBLE

func _notification(what: int) -> void:
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT and OS.get_environment("G21_MODE") not in ["capture","verify"]: release_controls()

func desired_axes() -> Vector2:
	var lr := float(held.get(KEY_D,false))-float(held.get(KEY_A,false))
	var fb := float(held.get(KEY_W,false))-float(held.get(KEY_S,false))
	# Input is relative to eye yaw; G04 consumes axes relative to its original spawn basis.
	var world:=global_transform.basis.orthonormalized()*Vector3(lr,0,-fb)
	var local:=base_frame.orthonormalized().inverse()*world
	return Vector2(local.x,-local.z).limit_length(1)

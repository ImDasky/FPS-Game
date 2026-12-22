extends Node3D
## Native Godot physics smoke; exits 1 on any failed expectation.

const PLAYER_SCENE := preload("res://player/relay_player.tscn")
var runner: CharacterBody3D
var tick := 0
var checks: Dictionary = {}
var metrics: Dictionary = {}
var initial_strafe_x: float
var saw_wall := false
var saw_floor := false
var injected_start_x := 0.0
var missing_wall := false
var custom_key := InputEventKey.new()

func _ready() -> void:
	_build_box(Vector3(0.0, -0.10, 0.0), Vector3(40.0, 0.20, 40.0))
	missing_wall = OS.get_cmdline_user_args().has("--plant-missing-wall")
	if not missing_wall:
		_build_box(Vector3(0.0, 1.80, -3.10), Vector3(5.0, 3.60, 0.20))
	# A host binding must not be replaced by our namespaced fallback.
	custom_key.physical_keycode = KEY_UP
	if InputMap.has_action("relay_move_forward"):
		InputMap.erase_action("relay_move_forward")
	InputMap.add_action("relay_move_forward")
	InputMap.action_add_event("relay_move_forward", custom_key)
	runner = PLAYER_SCENE.instantiate()
	runner.position = Vector3(0.0, 1.0, 0.0)
	add_child(runner)
	checks["host_binding_preserved"] = InputMap.action_get_events("relay_move_forward").size() == 1 and InputMap.action_has_event("relay_move_forward", custom_key)
	var has_device_wide_binding := false
	for event in InputMap.action_get_events("relay_look_left"):
		if event is InputEventJoypadMotion and event.device == -1 and event.axis == JOY_AXIS_RIGHT_X and event.axis_value == -1.0:
			has_device_wide_binding = true
	checks["stick_look_binding_installed"] = has_device_wide_binding
	runner.local_input_enabled = false
	checks["scripted_mode_no_duplicate_local_ticks"] = not runner.is_physics_processing() and not runner.is_processing_unhandled_input()
	var shape := runner.get_node("CollisionShape3D").shape as CapsuleShape3D
	checks["provisional_body_dimensions"] = is_equal_approx(shape.height, 1.70) and is_equal_approx(shape.radius, 0.30) and is_equal_approx(runner.get_node("CollisionShape3D").position.y - shape.height / 2.0, 0.0)
	checks["eye_height"] = is_equal_approx(runner.get_node("Head").position.y, 1.55)

func _build_box(center: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	body.position = center
	body.collision_layer = 1
	var collider := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	collider.shape = shape
	body.add_child(collider)
	add_child(body)

func _physics_process(delta: float) -> void:
	tick += 1
	if tick <= 60:
		runner.step_motion(delta, Vector2.ZERO)
		if tick == 60:
			checks["settles_on_floor"] = runner.is_on_floor() and absf(runner.position.y) < 0.01
			metrics["settled_feet_y_m"] = runner.position.y
	elif tick <= 165:
		runner.step_motion(delta, Vector2(0.0, 1.0))
		saw_floor = saw_floor or runner.is_on_floor()
		for index in range(runner.get_slide_collision_count()):
			var n := runner.get_slide_collision(index).get_normal()
			saw_wall = saw_wall or n.z > 0.9
		if tick == 165:
			metrics["blocked_center_z_m"] = runner.position.z
			checks["moves_forward_without_tunneling"] = runner.position.z < -2.67 and runner.position.z > -2.71 and saw_wall and saw_floor
			initial_strafe_x = runner.position.x
	elif tick <= 210:
		runner.step_motion(delta, Vector2.RIGHT)
		if tick == 210:
			checks["strafe_moves_right"] = runner.position.x > initial_strafe_x + 2.0
	elif tick <= 240:
		runner.step_motion(delta, Vector2.ZERO)
		if tick == 240:
			checks["brakes_to_rest"] = Vector2(runner.velocity.x, runner.velocity.z).length() < 0.001
			runner.position = Vector3(7.0, runner.position.y, 0.0)
	elif tick <= 270:
		runner.step_motion(delta, Vector2(1, 1))
		if tick == 270:
			metrics["full_diagonal_speed_mps"] = Vector2(runner.velocity.x, runner.velocity.z).length()
			checks["diagonal_speed_capped"] = absf(metrics["full_diagonal_speed_mps"] - runner.walk_speed) < 0.005
	elif tick <= 310:
		runner.step_motion(delta, Vector2(0.5, 0))
		if tick == 310:
			metrics["half_input_speed_mps"] = Vector2(runner.velocity.x, runner.velocity.z).length()
			checks["analog_speed_preserved"] = absf(metrics["half_input_speed_mps"] - runner.walk_speed * 0.5) < 0.005
			runner.apply_look(Vector2(PI * 0.5, PI))
			checks["right_look_rotates_world_forward_to_right"] = (-runner.transform.basis.z).dot(Vector3.RIGHT) > 0.999
			checks["pitch_clamped_down"] = is_equal_approx(runner.get_node("Head").rotation.x, -deg_to_rad(83.0))
			runner.apply_look(Vector2(0, -TAU))
			checks["pitch_clamped_up"] = is_equal_approx(runner.get_node("Head").rotation.x, deg_to_rad(83.0))
			# Rotate right 90 degrees above, then move through the actual InputMap path.
			# The input is synthetic; this does not certify a physical device.
			injected_start_x = runner.position.x
			Input.action_press("relay_move_forward")
	elif tick <= 340:
		runner._physics_process(delta)
		if tick == 340:
			Input.action_release("relay_move_forward")
			metrics["mapped_forward_dx_m"] = runner.position.x - injected_start_x
			checks["mapped_forward_follows_yaw"] = metrics["mapped_forward_dx_m"] > 1.5
			_finish()

func _finish() -> void:
	var ok := not checks.values().has(false)
	print("G04_PLAYER_SMOKE ", JSON.stringify({"engine": Engine.get_version_info().get("string"), "pass": ok, "planted_missing_wall": missing_wall, "checks": checks, "metrics": metrics}, "", true))
	get_tree().quit(0 if ok else 1)

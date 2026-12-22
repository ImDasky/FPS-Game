extends Node3D

const PLAYER := preload("res://player/relay_player.tscn")
const CHECKPOINT := preload("res://player/relay_checkpoint.gd")
const MOUSE_CLICK_POSITION := Vector2(100, 100)

var local_runner: CharacterBody3D
var actor_a: CharacterBody3D
var actor_b: CharacterBody3D
var passive_camera: Camera3D
var local_camera: Camera3D
var tick := 0
var checks: Dictionary = {}
var metrics: Dictionary = {}
var markers: Node3D
var before_key := Vector3.ZERO
var before_joy := Vector3.ZERO
var before_b: Dictionary = {}
var initial_b := Vector3.ZERO
var air_marker := Transform3D.IDENTITY
var plant_old_platform := false
var click_seen_by_parent := 0
var has_display := false

func _ready() -> void:
	markers = $RelaySlice/Markers
	has_display = DisplayServer.get_name() != "headless"
	plant_old_platform = OS.get_cmdline_user_args().has("--plant-old-platform")
	# A moving surface and independent floor, far outside the unchanged Relay fixture.
	_floor(Vector3(34.0, -0.1, 0.0), Vector3(14.0, 0.20, 12.0), Vector3(2.4, 0.0, 0.0))
	_floor(Vector3(55.0, -0.1, 0.0), Vector3(8.0, 0.20, 8.0), Vector3.ZERO)
	local_runner = _spawn(_marker("StartCenter").global_transform, true)
	local_camera = local_runner.get_node("Head/Camera3D") as Camera3D
	actor_a = _spawn(Transform3D(Basis.IDENTITY, Vector3(31.0, 0.0, 0.0)), false)
	actor_b = _spawn(Transform3D(Basis.IDENTITY, Vector3(54.0, 0.0, 0.0)), false)
	passive_camera = actor_b.get_node("Head/Camera3D") as Camera3D
	initial_b = actor_b.global_position
	checks["only_first_launch_local_camera"] = get_viewport().get_camera_3d() == local_camera and not passive_camera.is_current()
	checks["starts_uncaptured"] = Input.mouse_mode == Input.MOUSE_MODE_VISIBLE
	checks["only_local_processes_input"] = local_runner.is_processing_unhandled_input() and not actor_a.is_processing_unhandled_input() and not actor_b.is_physics_processing()
	var before_ready_reset := _snapshot(actor_a)
	checks["off_physics_reset_rejected_without_mutation"] = not CHECKPOINT.apply(actor_a, _marker("StartRight").global_transform) and _snapshot(actor_a) == before_ready_reset

func _marker(name_at: String) -> Marker3D:
	return markers.get_node(name_at) as Marker3D

func _spawn(pose: Transform3D, with_input: bool) -> CharacterBody3D:
	var player := PLAYER.instantiate() as CharacterBody3D
	player.set("local_input_enabled", with_input)
	player.transform = pose
	add_child(player)
	return player

func _floor(center: Vector3, size: Vector3, speed: Vector3) -> void:
	var body := StaticBody3D.new()
	body.position = center
	body.collision_layer = 1
	body.constant_linear_velocity = speed
	var shape := BoxShape3D.new()
	shape.size = size
	var collider := CollisionShape3D.new()
	collider.shape = shape
	body.add_child(collider)
	add_child(body)

func _send_key(code: Key, down: bool) -> void:
	var ev := InputEventKey.new()
	ev.physical_keycode = code
	ev.keycode = code
	ev.pressed = down
	Input.parse_input_event(ev)
	Input.flush_buffered_events()

func _send_axis(axis: JoyAxis, value: float) -> void:
	var ev := InputEventJoypadMotion.new()
	ev.device = 0
	ev.axis = axis
	ev.axis_value = value
	Input.parse_input_event(ev)
	Input.flush_buffered_events()

func _send_click() -> void:
	for down in [true, false]:
		var ev := InputEventMouseButton.new()
		ev.button_index = MOUSE_BUTTON_LEFT
		ev.position = MOUSE_CLICK_POSITION
		ev.global_position = MOUSE_CLICK_POSITION
		ev.pressed = down
		Input.parse_input_event(ev)
		Input.flush_buffered_events()

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
		click_seen_by_parent += 1

func _physics_process(delta: float) -> void:
	tick += 1
	if tick < 123:
		actor_a.call("step_motion", delta, Vector2.ZERO)
		actor_b.call("step_motion", delta, Vector2.ZERO)
	if tick >= 125 and tick <= 140:
		actor_a.call("step_motion", delta, Vector2.ZERO)
	match tick:
		28:
			checks["placed_at_live_center_marker"] = local_runner.global_position.distance_to(_marker("StartCenter").global_position) < 0.01 and local_runner.is_on_floor()
			before_key = local_runner.global_position
			_send_key(KEY_W, true)
		53:
			metrics["keyboard_forward_m"] = before_key.z - local_runner.global_position.z
			checks["physical_w_event_drives_local_forward"] = metrics["keyboard_forward_m"] > 1.1 and Input.is_action_pressed("relay_move_forward")
			_send_key(KEY_W, false)
			checks["keyboard_release_clears_action"] = not Input.is_action_pressed("relay_move_forward")
		66:
			before_joy = local_runner.global_position
			_send_axis(JOY_AXIS_LEFT_X, 0.68)
			_send_axis(JOY_AXIS_RIGHT_X, 0.60)
			_send_axis(JOY_AXIS_RIGHT_Y, -0.40)
		91:
			metrics["stick_right_m"] = local_runner.global_position.x - before_joy.x
			metrics["stick_body_yaw_degrees"] = rad_to_deg(local_runner.rotation.y)
			metrics["stick_head_pitch_degrees"] = rad_to_deg((local_runner.get_node("Head") as Node3D).rotation.x)
			checks["synthetic_left_stick_strafes"] = metrics["stick_right_m"] > 0.6
			checks["synthetic_right_stick_looks_right_and_up"] = metrics["stick_body_yaw_degrees"] < -15.0 and metrics["stick_head_pitch_degrees"] > 6.0
			_send_axis(JOY_AXIS_LEFT_X, 0.0)
			_send_axis(JOY_AXIS_RIGHT_X, 0.0)
			_send_axis(JOY_AXIS_RIGHT_Y, 0.0)
			checks["stick_center_clears_actions"] = not Input.is_action_pressed("relay_move_right") and not Input.is_action_pressed("relay_look_right") and not Input.is_action_pressed("relay_look_up")
			checks["inputs_do_not_drive_passive_actor"] = absf(actor_b.global_position.x - initial_b.x) < 0.001 and absf(actor_b.global_position.z - initial_b.z) < 0.001 and (actor_b.get_node("Head") as Node3D).rotation.is_zero_approx()
		103:
			local_runner.set("local_input_enabled", false)
			_send_click()
			checks["uncaptured_click_reaches_other_consumer_when_local_disabled"] = click_seen_by_parent == 1
			local_runner.set("local_input_enabled", true)
			_send_click()
			checks["first_click_consumed_by_local_capture_handler"] = click_seen_by_parent == 1
			if has_display:
				checks["click_captures_on_display"] = Input.mouse_mode == Input.MOUSE_MODE_CAPTURED
				var prior_yaw := local_runner.rotation.y
				var motion := InputEventMouseMotion.new()
				motion.position = MOUSE_CLICK_POSITION
				motion.global_position = MOUSE_CLICK_POSITION
				motion.screen_relative = Vector2(100, 0)
				Input.parse_input_event(motion)
				Input.flush_buffered_events()
				checks["captured_mouse_motion_changes_yaw"] = local_runner.rotation.y < prior_yaw - 0.10
			_send_key(KEY_ESCAPE, true)
			_send_key(KEY_ESCAPE, false)
			if has_display:
				checks["escape_releases_capture_on_display"] = Input.mouse_mode == Input.MOUSE_MODE_VISIBLE
		123:
			_run_reset_control()
		124:
			actor_a.call("step_motion", delta, Vector2.ZERO)
			var xz_drift := Vector2(actor_a.global_position.x - air_marker.origin.x, actor_a.global_position.z - air_marker.origin.z).length()
			metrics["first_air_tick_lateral_drift_m"] = xz_drift
			checks["first_air_tick_drops_without_lateral_carry"] = xz_drift < 0.001 and actor_a.global_position.y < air_marker.origin.y - 0.001
			checks["ground_marker_left_reset"] = CHECKPOINT.apply(actor_a, _marker("StartLeft").global_transform)
		141:
			checks["grounded_at_authored_left_marker"] = actor_a.is_on_floor() and actor_a.global_position.distance_to(_marker("StartLeft").global_position) < 0.002
			var before_a := _snapshot(actor_a)
			checks["second_independent_reset_applies"] = CHECKPOINT.apply(actor_b, _marker("StartRight").global_transform)
			checks["second_reset_does_not_change_first_actor"] = _snapshot(actor_a) == before_a
			checks["second_actor_lands_at_distinct_right_marker"] = actor_b.global_position.distance_to(_marker("StartRight").global_position) < 0.002 and actor_b.velocity.is_zero_approx()
			checks["camera_and_input_mode_unchanged_by_resets"] = get_viewport().get_camera_3d() == local_camera and not passive_camera.is_current() and not actor_a.is_physics_processing() and not actor_b.is_processing_unhandled_input()
			_report()

func _snapshot(body: CharacterBody3D) -> Dictionary:
	return {
		"pose": body.global_transform,
		"velocity": body.velocity,
		"head_rotation": (body.get_node("Head") as Node3D).rotation,
		"on_floor": body.is_on_floor(),
		"active_camera": (body.get_node("Head/Camera3D") as Camera3D).is_current(),
		"input_enabled": body.get("local_input_enabled")
	}

func _run_reset_control() -> void:
	# Plant both local velocity and real Godot cached surface-relative movement.
	metrics["pre_reset_floor_surface_speed_mps"] = actor_a.get_platform_velocity().x
	checks["control_has_stale_platform_state_to_clear"] = actor_a.is_on_floor() and actor_a.get_platform_velocity().x > 2.0
	actor_a.velocity = Vector3(2.6, 1.0, -1.3)
	actor_a.call("apply_look", Vector2(-0.6, 0.40))
	actor_b.velocity = Vector3(-1.5, 0.4, 2.1)
	actor_b.call("apply_look", Vector2(0.42, -0.11))
	before_b = _snapshot(actor_b)
	var before_a := _snapshot(actor_a)
	var marker := _marker("StartCenter").global_transform
	var mirrored := Transform3D(Basis(Vector3.LEFT, Vector3.UP, Vector3.BACK), marker.origin)
	var tilted := Transform3D(Basis(Vector3.RIGHT, 0.2), marker.origin)
	var scaled := Transform3D(Basis().scaled(Vector3(1.01, 1, 1)), marker.origin)
	var infinite := Transform3D(Basis.IDENTITY, Vector3(INF, 0, 0))
	checks["invalid_markers_rejected_without_state_change"] = (
		not CHECKPOINT.apply(actor_a, mirrored)
		and not CHECKPOINT.apply(actor_a, tilted)
		and not CHECKPOINT.apply(actor_a, scaled)
		and not CHECKPOINT.apply(actor_a, infinite)
		and _snapshot(actor_a) == before_a
	)
	air_marker = Transform3D(Basis(Vector3.UP, -0.5), marker.origin + Vector3.UP * 1.25)
	var floor_layers := actor_a.platform_floor_layers
	var wall_layers := actor_a.platform_wall_layers
	var leave := actor_a.platform_on_leave
	var reset_ok := true
	if plant_old_platform:
		# A deliberately deficient teleport: zero scripted velocity, but the old floor
		# cache moves the actor on the refresh and injects momentum again.
		actor_a.global_transform = air_marker
		(actor_a.get_node("Head") as Node3D).rotation = Vector3.ZERO
		actor_a.velocity = Vector3.ZERO
		actor_a.move_and_slide()
	else:
		reset_ok = CHECKPOINT.apply(actor_a, air_marker)
	metrics["reset_origin_error_m"] = actor_a.global_position.distance_to(air_marker.origin)
	metrics["immediate_post_reset_speed_mps"] = actor_a.velocity.length()
	checks["reset_placement_and_facing"] = reset_ok and metrics["reset_origin_error_m"] < 0.001 and actor_a.global_basis.is_equal_approx(air_marker.basis)
	checks["reset_clears_velocity_and_head_pitch"] = actor_a.velocity.is_zero_approx() and (actor_a.get_node("Head") as Node3D).rotation.is_zero_approx()
	checks["reset_clears_stale_floor_contact"] = not actor_a.is_on_floor() and actor_a.get_platform_velocity().is_zero_approx()
	checks["reset_does_not_change_other_actor"] = _snapshot(actor_b) == before_b
	checks["platform_configuration_restored"] = actor_a.platform_floor_layers == floor_layers and actor_a.platform_wall_layers == wall_layers and actor_a.platform_on_leave == leave

func _report() -> void:
	var ok := not checks.values().has(false)
	print("G13_CHECKPOINT " + JSON.stringify({
		"checks": checks,
		"metrics": metrics,
		"status": "PASS" if ok else "FAIL",
		"engine": Engine.get_version_info()["string"],
		"planted_old_platform": plant_old_platform,
		"display": DisplayServer.get_name(),
		"mouse_display_checks_executed": has_display,
		"controller_physical_device_count": Input.get_connected_joypads().size(),
		"player_source": FileAccess.get_sha256("res://player/relay_player.gd"),
		"slice_source": FileAccess.get_sha256("res://scenes/relay_slice.tscn")
	}))
	get_tree().quit(0 if ok else 1)

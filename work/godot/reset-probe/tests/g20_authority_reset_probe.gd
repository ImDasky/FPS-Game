extends Node3D
## G20 isolated authority fixture. No RPCs, sockets, or external peers.
## The small command/reset ownership loop is test-only; it does not replace G16.
const SESSION := preload("res://authority_prep/relay_session.gd")
const CHECKPOINT := preload("res://player/relay_checkpoint.gd")
const BODY := preload("res://player/relay_player.tscn")

const ACTOR_A := 11
const ACTOR_B := 29
const IDS := [ACTOR_A, ACTOR_B]
const A_LOCAL_AXES := Vector2(0.0, 1.0)
const B_LOCAL_AXES := Vector2(0.0, 0.75)
const FRESH_A_AXES := Vector2(0.0, 0.5)
const MOVEMENT_TICK := 29
const QUEUE_ON_OR_AFTER := 53
const FRESH_A_TICK := 80
const DONE_TICK := 102

var session := SESSION.new()
var bodies: Dictionary = {}
var pose_by_actor: Dictionary = {}
var intent_by_actor: Dictionary = {}
var pending_reset: Dictionary = {}
var reset_count: Dictionary = {}
var spawn_log: Array[int] = []
var remove_log: Array[int] = []
var checks: Dictionary = {}
var metrics: Dictionary = {}
var second_trace: Array = []
var tick := 0
var queued_at := -1
var applied_at := -1
var second_after_reset := Vector3.ZERO
var first_before_fresh := Vector3.ZERO
var arm := "baseline"

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if not args.is_empty():
		if args.size() != 1 or not str(args[0]).begins_with("--arm="):
			get_tree().quit(2)
			return
		arm = str(args[0]).trim_prefix("--arm=")
	if not arm in ["baseline", "no-reset", "retain-old-command", "clear-all-commands"]:
		get_tree().quit(2)
		return
	multiplayer.multiplayer_peer = OfflineMultiplayerPeer.new()
	session.name = "RelaySession"
	add_child(session)
	session.player_spawned.connect(_spawn_received)
	session.player_removed.connect(_remove_received)
	var start_left := $RelaySlice/Markers/StartLeft as Marker3D
	var start_right := $RelaySlice/Markers/StartRight as Marker3D
	var authored: Array[Transform3D] = [start_left.global_transform, start_right.global_transform]
	checks["local_authority_only"] = multiplayer.multiplayer_peer is OfflineMultiplayerPeer and multiplayer.is_server() and multiplayer.get_peers().is_empty()
	if session.configure(authored) != OK:
		_abort("G08 configuration rejected the two known markers")
		return
	checks["one_ready_does_not_create_body"] = session.mark_peer_ready(ACTOR_B) == OK and bodies.is_empty()
	if session.mark_peer_ready(ACTOR_A) != OK or spawn_log != IDS:
		_abort("G08 did not synchronously create the two expected bodies")
		return
	checks["immutable_slots_use_authored_left_and_right"] = session.snapshot().phase == "ACTIVE" and pose_by_actor[ACTOR_A] == authored[0] and pose_by_actor[ACTOR_B] == authored[1]
	checks["only_host_tick_drives_bodies"] = bodies.values().all(func(body: CharacterBody3D) -> bool: return not body.is_physics_processing() and not body.is_processing_unhandled_input())

func _spawn_received(peer_id: int, _slot: int, spawn: Transform3D) -> void:
	var actor := BODY.instantiate() as CharacterBody3D
	actor.name = "Peer_%d" % peer_id
	actor.set("local_input_enabled", false)
	add_child(actor)
	actor.global_transform = spawn
	bodies[peer_id] = actor
	pose_by_actor[peer_id] = spawn
	intent_by_actor[peer_id] = Vector2.ZERO
	reset_count[peer_id] = 0
	spawn_log.append(peer_id)

func _remove_received(peer_id: int) -> void:
	var actor := bodies.get(peer_id) as CharacterBody3D
	if not is_instance_valid(actor):
		_abort("G08 attempted to retire an unknown body")
		return
	bodies.erase(peer_id)
	pose_by_actor.erase(peer_id)
	intent_by_actor.erase(peer_id)
	pending_reset.erase(peer_id)
	remove_child(actor)
	actor.queue_free()
	remove_log.append(peer_id)

func _command(peer_id: int, axes: Vector2) -> Error:
	if not bodies.has(peer_id) or not axes.is_finite():
		return ERR_INVALID_PARAMETER
	intent_by_actor[peer_id] = axes.limit_length(1.0)
	return OK

func _queue_checkpoint(peer_id: int) -> Error:
	if not bodies.has(peer_id):
		return ERR_DOES_NOT_EXIST
	if pending_reset.has(peer_id):
		return ERR_ALREADY_IN_USE
	# Deliberately queue an ID, not a client pose. The authority owns the seated marker.
	pending_reset[peer_id] = true
	return OK

func _process(_delta: float) -> void:
	if tick < QUEUE_ON_OR_AFTER or queued_at >= 0 or bodies.size() != 2:
		return
	queued_at = tick
	checks["both_move_before_reset"] = (
		(_as_body(ACTOR_A).global_position - _spawn_pose(ACTOR_A).origin).length() > 1.20
		and (_as_body(ACTOR_B).global_position - _spawn_pose(ACTOR_B).origin).length() > 1.00
		and _as_body(ACTOR_A).is_on_floor() and _as_body(ACTOR_B).is_on_floor()
	)
	var first := _as_body(ACTOR_A)
	first.call("apply_look", Vector2(0.2, -0.19))
	var before := _read_body(first)
	if arm != "no-reset":
		checks["checkpoint_requested_once_outside_physics"] = not Engine.is_in_physics_frame() and _queue_checkpoint(ACTOR_A) == OK and _queue_checkpoint(ACTOR_A) == ERR_ALREADY_IN_USE
		checks["unknown_peer_cannot_queue_checkpoint"] = _queue_checkpoint(21) == ERR_DOES_NOT_EXIST and pending_reset.size() == 1
		checks["queue_does_not_move_or_clear_until_physics"] = _read_body(first) == before and intent_by_actor[ACTOR_A] == A_LOCAL_AXES

func _physics_process(delta: float) -> void:
	if bodies.size() != 2:
		return
	tick += 1
	if tick == MOVEMENT_TICK:
		_as_body(ACTOR_B).call("apply_look", Vector2(0.0, -0.20))
		checks["only_two_known_intents_accepted"] = _command(ACTOR_A, A_LOCAL_AXES) == OK and _command(ACTOR_B, B_LOCAL_AXES) == OK and _command(21, A_LOCAL_AXES) == ERR_INVALID_PARAMETER
	if tick == FRESH_A_TICK:
		first_before_fresh = _as_body(ACTOR_A).global_position
		checks["fresh_command_accepted_after_checkpoint_window"] = _command(ACTOR_A, FRESH_A_AXES) == OK
	var second_before_step := _as_body(ACTOR_B).global_position
	var normal_steps: Array[int] = []
	for id: int in IDS:
		if pending_reset.has(id):
			if not _apply_checkpoint(id):
				_abort("G13 rejected selected reset at valid G08 physics checkpoint")
				return
			continue
		_as_body(id).call("step_motion", delta, intent_by_actor[id])
		normal_steps.append(id)
	if applied_at == tick:
		second_after_reset = _as_body(ACTOR_B).global_position
		var second_step := second_before_step.z - second_after_reset.z
		metrics["other_motion_on_reset_tick_m"] = second_step
		checks["only_other_player_normal_step_on_checkpoint_tick"] = normal_steps == [ACTOR_B]
		checks["other_continues_at_separate_intended_speed_on_reset_tick"] = absf(second_step - 0.05) < 0.001
	if applied_at >= 0 and tick == FRESH_A_TICK - 1:
		var first_pos := _as_body(ACTOR_A).global_position
		metrics["owner_drift_before_fresh_command_m"] = absf(first_pos.z - _spawn_pose(ACTOR_A).origin.z)
		metrics["other_progress_during_owner_idle_m"] = second_after_reset.z - _as_body(ACTOR_B).global_position.z
		checks["old_intent_does_not_restart_reset_actor"] = metrics["owner_drift_before_fresh_command_m"] < 0.001 and _as_body(ACTOR_A).velocity.is_zero_approx()
		checks["non_reset_actor_continues_through_owner_idle_window"] = metrics["other_progress_during_owner_idle_m"] > 0.9
	_trace_second()
	if tick >= DONE_TICK:
		_finish()

func _apply_checkpoint(peer_id: int) -> bool:
	var actor := _as_body(peer_id)
	var other := _as_body(ACTOR_B)
	var other_before := _read_body(other)
	pending_reset.erase(peer_id)
	if not CHECKPOINT.apply(actor, _spawn_pose(peer_id)):
		return false
	var accepted_pose := actor.global_transform
	reset_count[peer_id] += 1
	applied_at = tick
	# The two planted arms deliberately break *fixture-only* input ownership.
	if arm != "retain-old-command":
		intent_by_actor[peer_id] = Vector2.ZERO
	if arm == "clear-all-commands":
		intent_by_actor[ACTOR_B] = Vector2.ZERO
	checks["reset_applied_only_at_next_physics_tick"] = Engine.is_in_physics_frame() and applied_at == queued_at + 1
	checks["reset_actor_reseated_at_its_own_marker"] = accepted_pose.origin.distance_to(_spawn_pose(peer_id).origin) < 0.002 and accepted_pose.basis.is_equal_approx(_spawn_pose(peer_id).basis)
	checks["reset_actor_pitch_and_velocity_cleared"] = actor.velocity.is_zero_approx() and (actor.get_node("Head") as Node3D).rotation.is_zero_approx()
	checks["reset_actor_cached_intent_cleared"] = intent_by_actor[peer_id] == Vector2.ZERO
	checks["unrelated_actor_intent_not_cleared"] = intent_by_actor[ACTOR_B] == B_LOCAL_AXES
	checks["unrelated_actor_pose_and_velocity_untouched_at_reset"] = _read_body(other) == other_before
	return true

func _as_body(peer_id: int) -> CharacterBody3D:
	return bodies[peer_id] as CharacterBody3D

func _spawn_pose(peer_id: int) -> Transform3D:
	return pose_by_actor[peer_id] as Transform3D

func _read_body(actor: CharacterBody3D) -> Array:
	return [actor.global_transform, actor.velocity, (actor.get_node("Head") as Node3D).rotation, actor.is_on_floor()]

func _trace_second() -> void:
	var body := _as_body(ACTOR_B)
	var pos := body.global_position
	var vel := body.velocity
	var look := (body.get_node("Head") as Node3D).rotation.x
	var axes := intent_by_actor[ACTOR_B] as Vector2
	second_trace.append([tick, pos.x, pos.y, pos.z, vel.x, vel.y, vel.z, look, body.is_on_floor(), axes.x, axes.y])

func _finish() -> void:
	metrics["fresh_owner_displacement_m"] = first_before_fresh.z - _as_body(ACTOR_A).global_position.z
	checks["fresh_actor_intent_moves_after_checkpoint_window"] = metrics["fresh_owner_displacement_m"] > 0.55 and _as_body(ACTOR_A).is_on_floor()
	checks["expected_reset_count_only_for_selected_owner"] = reset_count[ACTOR_A] == (0 if arm == "no-reset" else 1) and reset_count[ACTOR_B] == 0 and pending_reset.is_empty()
	checks["active_roster_unchanged_until_end"] = session.snapshot().phase == "ACTIVE" and session.snapshot().seats.size() == 2 and spawn_log == IDS
	var queued_for_departing_peer := _queue_checkpoint(ACTOR_B) == OK
	checks["actual_g08_departure_ends_and_clears_both_bodies"] = (
		session.remove_peer(ACTOR_B) == OK
		and session.snapshot().phase == "ENDED" and session.snapshot().seats.is_empty() and session.snapshot().reason == "participant left"
		and remove_log == IDS and bodies.is_empty() and pose_by_actor.is_empty() and intent_by_actor.is_empty() and pending_reset.is_empty()
	)
	checks["departing_actor_pending_checkpoint_never_applies"] = queued_for_departing_peer and reset_count[ACTOR_B] == 0 and pending_reset.is_empty()
	checks["removed_owner_cannot_queue_checkpoints"] = _queue_checkpoint(ACTOR_A) == ERR_DOES_NOT_EXIST
	var ok := not checks.values().has(false)
	print("G20_AUTHORITY_RESET " + JSON.stringify({
		"status": "PASS" if ok else "FAIL",
		"arm": arm,
		"checks": checks,
		"metrics": metrics,
		"queued_at": queued_at,
		"applied_at": applied_at,
		"counts": reset_count,
		"second_trace": second_trace,
		"engine": Engine.get_version_info()["string"],
		"inputs": {
			"g03_scene": FileAccess.get_sha256("res://scenes/relay_slice.tscn"),
			"g04_player": FileAccess.get_sha256("res://player/relay_player.gd"),
			"g08_session": FileAccess.get_sha256("res://authority_prep/relay_session.gd"),
			"g13_checkpoint": FileAccess.get_sha256("res://player/relay_checkpoint.gd")
		}
	}))
	get_tree().quit(0 if ok else 1)

func _abort(reason: String) -> void:
	push_error(reason)
	set_process(false)
	set_physics_process(false)
	get_tree().quit(2)

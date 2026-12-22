extends Node3D
## One local native authority. No external peers, sockets, RPC or live gameplay.

const LEDGER := preload("res://lobby/admission_ledger.gd")
const HANDOFF := preload("res://authority_prep/relay_seat_handoff.gd")
const A := 11
const B := 29
const REFUSED := 37
const REPLACEMENT := 43

@onready var left := $RelaySlice/Markers/StartLeft as Marker3D
@onready var right := $RelaySlice/Markers/StartRight as Marker3D
var ledger := LEDGER.new(2)
var initial: Node
var replacement: Node
var checks: Dictionary = {}
var trace: Dictionary = {}
var allocations: Array[Dictionary] = []
var releases: Array[Dictionary] = []
var round_one_actor_ids: Dictionary = {}
var tick := 0
var is_finishing := false


func _ready() -> void:
	multiplayer.multiplayer_peer = OfflineMultiplayerPeer.new()
	checks["local_authority_exercises_native_lifecycle_no_socket"] = multiplayer.multiplayer_peer is OfflineMultiplayerPeer and multiplayer.is_server() and multiplayer.get_peers().is_empty()
	var live := _new_handoff("FirstSeatOwner")
	initial = live
	var unauthorized := HANDOFF.new()
	add_child(unauthorized)
	checks["offline_bridge_requires_explicit_fixture_permission"] = unauthorized.bind_accepted_pair(ledger, 0, left, right) == ERR_UNAUTHORIZED
	remove_child(unauthorized)
	unauthorized.queue_free()

	# Force the non-default combination: numerically lower peer is accepted
	# first (Team 1, right), while G08 assigns that peer ordinal slot 0.
	var first: Dictionary = ledger.admit(A)
	var one := ledger.snapshot()
	checks["single_lobby_seat_cannot_open_two_actor_roster"] = live.bind_accepted_pair(ledger, one.revision, left, right) == ERR_UNAVAILABLE and live.snapshot().is_empty()
	var second: Dictionary = ledger.admit(B)
	var full := ledger.snapshot()
	trace["first_full_lobby"] = full
	checks["ordered_lobby_team_choices"] = first.accepted and first.team == 1 and second.accepted and second.team == 2 and full.revision == 2
	var denied: Dictionary = ledger.admit(REFUSED)
	var duplicate: Dictionary = ledger.admit(A)
	checks["ledger_refusal_and_duplicate_do_not_change_revision"] = not denied.accepted and denied.reason == "full" and not duplicate.accepted and duplicate.reason == "already_admitted" and ledger.snapshot() == full

	checks["reversed_marker_inputs_are_rejected"] = live.bind_accepted_pair(ledger, full.revision, right, left) == ERR_INVALID_PARAMETER
	checks["stale_revision_cannot_bind"] = live.bind_accepted_pair(ledger, one.revision, left, right) == ERR_UNAVAILABLE
	if live.bind_accepted_pair(ledger, full.revision, left, right) != OK:
		_abort("failed to bind the full authority-owned lobby snapshot")
		return
	checks["bound_handoff_cannot_be_rebound"] = live.bind_accepted_pair(ledger, full.revision, left, right) == ERR_ALREADY_IN_USE
	checks["refused_peer_cannot_receive_actor"] = live.present_accepted_peer(REFUSED, full.revision) == ERR_DOES_NOT_EXIST
	checks["stale_ready_rejected"] = live.present_accepted_peer(A, one.revision) == ERR_UNAVAILABLE
	checks["first_reverse_ready_waits_without_actor"] = live.present_accepted_peer(B, full.revision) == OK and live.snapshot().actor_count == 0 and live.actor_for_peer(B) == null
	checks["one_ready_per_peer"] = live.present_accepted_peer(B, full.revision) == ERR_ALREADY_IN_USE
	checks["second_ready_opens_two_actual_bodies"] = live.present_accepted_peer(A, full.revision) == OK and live.snapshot().phase == "ACTIVE" and live.snapshot().actor_count == 2
	checks["duplicate_live_ready_does_not_allocate"] = live.present_accepted_peer(A, full.revision) == ERR_ALREADY_IN_USE and allocations.size() == 2
	checks["lobby_is_read_only_through_bind_and_spawn"] = ledger.snapshot() == full
	if live.actor_for_peer(A) == null or live.actor_for_peer(B) == null:
		_abort("G08 signals did not materialize both actors")
		return
	trace["initial_authority_seats"] = _serialize_seats(live.snapshot())
	round_one_actor_ids = {A: live.actor_for_peer(A).get_instance_id(), B: live.actor_for_peer(B).get_instance_id()}
	checks["actual_spawn_mapping_follows_team_not_slot"] = _actor_pose(live, A, right) and _actor_pose(live, B, left) and allocations[0].team == 1 and allocations[0].slot == 0 and allocations[1].team == 2 and allocations[1].slot == 1
	var readback: Dictionary = live.snapshot()
	readback.participants[0].team = 99
	checks["mutable_readback_cannot_reassign_team"] = live.snapshot().participants[0].team == 1
	checks["still_accepted_id_cannot_be_released"] = live.release_departure(B) == ERR_UNAVAILABLE and live.snapshot().actor_count == 2
	_verify_waiting_vacancy_invalidation()


func _new_handoff(label: String) -> Node:
	var bridge := HANDOFF.new()
	bridge.name = label
	bridge.allow_offline_fixture = true
	bridge.actor_allocated.connect(func(peer_id: int, team: int, slot: int, actor: CharacterBody3D):
		allocations.append({"owner": label, "peer_id": peer_id, "team": team, "slot": slot,
			"position": _xyz(actor.global_position), "body_class": actor.get_class()})
	)
	bridge.actor_released.connect(func(peer_id: int, team: int, slot: int):
		releases.append({"owner": label, "peer_id": peer_id, "team": team, "slot": slot})
	)
	add_child(bridge)
	return bridge


func _verify_waiting_vacancy_invalidation() -> void:
	var waiting_ledger := LEDGER.new(2)
	waiting_ledger.admit(71)
	waiting_ledger.admit(89)
	var waiting := _new_handoff("RevisionControl")
	var old_revision: int = waiting_ledger.snapshot().revision
	var count_before := allocations.size()
	checks["waiting_generation_and_ready_control"] = waiting.bind_accepted_pair(waiting_ledger, old_revision, left, right) == OK and waiting.present_accepted_peer(71, old_revision) == OK
	waiting_ledger.leave(89)
	waiting_ledger.admit(97)
	checks["new_lobby_revision_cannot_cross_old_waiting_handoff"] = waiting.present_accepted_peer(97, old_revision) == ERR_UNAVAILABLE and waiting.present_accepted_peer(97, waiting_ledger.snapshot().revision) == ERR_UNAVAILABLE and waiting.snapshot().actor_count == 0
	checks["waiting_departure_drops_old_ready_without_spawning"] = waiting.release_departure(89) == OK and waiting.snapshot().phase == "STALE" and waiting.snapshot().ready.is_empty() and allocations.size() == count_before
	remove_child(waiting)
	waiting.queue_free()


func _physics_process(delta: float) -> void:
	if is_finishing:
		return
	tick += 1
	_step_two(initial, A, B, delta)
	_step_two(replacement, A, REPLACEMENT, delta)
	if tick == 18:
		checks["initial_actors_settle_grounded_at_assigned_markers"] = _grounded_at(initial, A, right) and _grounded_at(initial, B, left)
		_change_vacancy()
	elif tick == 35:
		checks["replacement_actors_settle_at_original_two_markers"] = _grounded_at(replacement, A, right) and _grounded_at(replacement, REPLACEMENT, left)
		_finish()


func _step_two(bridge: Node, a: int, b: int, delta: float) -> void:
	if not is_instance_valid(bridge):
		return
	for id: int in [a, b]:
		var actor: CharacterBody3D = bridge.actor_for_peer(id)
		if is_instance_valid(actor):
			actor.call("step_motion", delta, Vector2.ZERO)


func _change_vacancy() -> void:
	checks["authorized_departure_and_round_cleanup"] = ledger.leave(B) and initial.release_departure(B) == OK and initial.snapshot().phase == "ENDED" and initial.snapshot().terminal_reason == "participant left" and initial.snapshot().actor_count == 0 and initial.get_node_or_null("Peer_%d" % B) == null and initial.get_node_or_null("Peer_%d" % A) == null
	trace["first_terminal"] = _serialize_seats(initial.snapshot())
	var vacancy := ledger.snapshot()
	trace["vacancy"] = vacancy
	checks["surviving_lobby_team_not_removed_or_reassigned"] = vacancy.revision == 3 and vacancy.seats == [{"peer_id": A, "team": 1}] and releases.size() == 2
	checks["no_duplicate_departure_or_stale_ready"] = initial.release_departure(B) == ERR_UNAVAILABLE and initial.present_accepted_peer(B, 2) == ERR_UNAVAILABLE
	var fresh: Dictionary = ledger.admit(REPLACEMENT)
	var roster := ledger.snapshot()
	trace["replacement_lobby"] = roster
	checks["new_admitted_id_fills_only_vacancy"] = fresh.accepted and fresh.team == 2 and roster.revision == 4 and roster.seats == [{"peer_id": A, "team": 1}, {"peer_id": REPLACEMENT, "team": 2}]
	replacement = _new_handoff("ReplacementSeatOwner")
	if replacement.bind_accepted_pair(ledger, roster.revision, left, right) != OK:
		_abort("fresh G08 session would not bind accepted replacement roster")
		return
	checks["departed_and_refused_ids_do_not_gain_replacement_actor"] = replacement.present_accepted_peer(B, roster.revision) == ERR_DOES_NOT_EXIST and replacement.present_accepted_peer(REFUSED, roster.revision) == ERR_DOES_NOT_EXIST and replacement.actor_for_peer(B) == null
	checks["replacement_revision_needs_two_fresh_ready_members"] = replacement.present_accepted_peer(A, roster.revision) == OK and replacement.snapshot().actor_count == 0 and replacement.present_accepted_peer(REPLACEMENT, roster.revision) == OK and replacement.snapshot().actor_count == 2
	if replacement.actor_for_peer(A) == null or replacement.actor_for_peer(REPLACEMENT) == null:
		_abort("replacement produced no complete actor pair")
		return
	checks["no_ghost_actor_and_new_survivor_body_with_same_team"] = initial.snapshot().actor_count == 0 and replacement.actor_for_peer(A).get_instance_id() != round_one_actor_ids[A] and replacement.actor_for_peer(REPLACEMENT).get_instance_id() != round_one_actor_ids[B] and replacement.snapshot().participants[0].team == 1 and _actor_pose(replacement, A, right)
	trace["replacement_authority_seats"] = _serialize_seats(replacement.snapshot())
	checks["replacement_lobby_not_changed_by_second_allocation"] = ledger.snapshot() == roster


func _actor_pose(bridge: Node, peer_id: int, marker: Marker3D) -> bool:
	var actor: CharacterBody3D = bridge.actor_for_peer(peer_id)
	return is_instance_valid(actor) and actor.is_inside_tree() and actor.scene_file_path == "res://player/relay_player.tscn" and not actor.is_physics_processing() and not actor.is_processing_unhandled_input() and actor.get_multiplayer_authority() == 1 and actor.global_transform.is_equal_approx(marker.global_transform)


func _grounded_at(bridge: Node, peer_id: int, marker: Marker3D) -> bool:
	var actor: CharacterBody3D = bridge.actor_for_peer(peer_id)
	return is_instance_valid(actor) and actor.is_on_floor() and actor.velocity.is_zero_approx() and actor.global_position.distance_to(marker.global_position) < 0.002


func _xyz(value: Vector3) -> Array:
	return [value.x, value.y, value.z]


func _serialize_seats(handoff: Dictionary) -> Dictionary:
	var out := handoff.duplicate(true)
	for row: Dictionary in out.participants:
		row["spawn"] = _xyz(row.spawn.origin)
	return out


func _finish() -> void:
	is_finishing = true
	checks["final_departure_empty_round_and_lobby"] = ledger.leave(REPLACEMENT) and replacement.release_departure(REPLACEMENT) == OK and ledger.leave(A) and replacement.snapshot().phase == "ENDED" and replacement.snapshot().actor_count == 0 and ledger.size() == 0 and ledger.snapshot().revision == 6
	trace["second_terminal"] = _serialize_seats(replacement.snapshot())
	trace["final_lobby"] = ledger.snapshot()
	checks["no_extra_allocations_or_duplicate_release"] = allocations.size() == 4 and releases.size() == 4
	trace["allocations"] = allocations
	trace["releases"] = releases
	var ok := not checks.values().has(false)
	print("G41_HANDOFF " + JSON.stringify({"status": "PASS" if ok else "FAIL", "checks": checks, "trace": trace,
		"engine": Engine.get_version_info()["string"], "inputs": {
			"ledger_script": FileAccess.get_sha256("res://lobby/admission_ledger.gd"),
			"g08_session": FileAccess.get_sha256("res://authority_prep/relay_session.gd"),
			"g03_map": FileAccess.get_sha256("res://scenes/relay_slice.tscn"),
			"g04_player_scene": FileAccess.get_sha256("res://player/relay_player.tscn"),
			"g04_player_script": FileAccess.get_sha256("res://player/relay_player.gd"),
		}}))
	get_tree().quit(0 if ok else 1)


func _abort(reason: String) -> void:
	is_finishing = true
	push_error(reason)
	get_tree().quit(2)

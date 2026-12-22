extends Node3D
## Exact G08 lifecycle + G12 objective, with frozen authority-side body poses.
## No network, gameplay approval, user input, fuzzy player labels, or weapons.
const SHELL := preload("res://scenes/relay_slice.tscn")
const BODY := preload("res://player/relay_player.tscn")
const SESSION := preload("res://authority_prep/relay_session.gd")
const OBJECTIVE := preload("res://objective/relay_objective.gd")
const OWNER := preload("res://authority/relay_objective_authority.gd")

var checks: Dictionary = {}
var measured: Dictionary = {}
var start_left: Marker3D
var start_right: Marker3D
var center: Marker3D
var planted := false


func _ready() -> void:
	planted = OS.get_cmdline_user_args().has("--plant-outside-both")
	var shell := SHELL.instantiate()
	add_child(shell)
	start_left = shell.get_node("Markers/StartLeft") as Marker3D
	start_right = shell.get_node("Markers/StartRight") as Marker3D
	center = shell.get_node("Markers/EndCenter") as Marker3D
	_run_capture()
	_run_disconnect()
	_run_missing_body()
	var passed := not checks.values().has(false)
	print("G19_FROZEN " + JSON.stringify({"pass": passed, "engine": Engine.get_version_info().get("string"),
		"checks": checks, "measured": measured, "planted_outside_both": planted,
		"live_multiplayer_score_exercised": false, "f01_human_review": false}))
	get_tree().quit(0 if passed else 1)


func _rig(round_id: int, omit_peer: int = 0) -> Dictionary:
	var group := Node3D.new()
	add_child(group)
	var session := SESSION.new()
	var objective := OBJECTIVE.new()
	var owner := OWNER.new()
	group.add_child(session)
	group.add_child(objective)
	group.add_child(owner)
	var policy := PackedInt32Array([2, 1]) # Counterexample to implicit slot+1.
	var participants: Dictionary = {}
	var activated: Array[int] = []
	var awards: Array[Dictionary] = []
	var frames: Array[Dictionary] = []
	var registrations: Array[int] = []
	var authored_starts: Array[Transform3D] = [start_left.global_transform, start_right.global_transform]
	var setup: Error = session.configure(authored_starts)
	objective.center_marker_path = objective.get_path_to(center)
	objective.exclusive_hold_ticks = 3
	objective.allow_offline_diagnostic = true
	var offline_denied: Error = owner.bind_session(session, objective, round_id, policy)
	owner.allow_offline_fixture = true
	var invalid_policy: Error = owner.bind_session(session, objective, round_id, PackedInt32Array([1, 1]))
	var bound: Error = owner.bind_session(session, objective, round_id, policy)
	policy[0] = 1 # The host policy is copied at bind.
	owner.frame_committed.connect(func(frame: Dictionary) -> void:
		frames.append(frame.duplicate(true))
		frame["winner"] = 99 # Outbound signal copy must not alter the ledger.
	)
	owner.score_committed.connect(func(frame: Dictionary) -> void:
		awards.append(frame.duplicate(true))
		frame["winner"] = 77
	)
	session.player_spawned.connect(func(peer_id: int, _slot: int, spawn: Transform3D) -> void:
		if peer_id == omit_peer:
			return
		var actor := BODY.instantiate() as CharacterBody3D
		actor.local_input_enabled = false
		group.add_child(actor)
		actor.global_transform = spawn
		registrations.append(owner.register_body(peer_id, actor))
		participants[peer_id] = actor
		activated.append(peer_id)
	)
	session.player_removed.connect(func(peer_id: int) -> void:
		if participants.has(peer_id):
			var actor: Node = participants[peer_id]
			participants.erase(peer_id)
			actor.queue_free()
	)
	return {"session": session, "owner": owner, "objective": objective,
		"participants": participants, "activated": activated, "awards": awards, "frames": frames,
		"registrations": registrations, "setup": setup, "offline_denied": offline_denied,
		"invalid_policy": invalid_policy, "bound": bound}


func _position(rig: Dictionary, id: int, x_offset: float) -> void:
	var actor: CharacterBody3D = rig.participants[id]
	actor.global_position = center.global_position + Vector3(x_offset, 0.0, 0.0)


func _run_capture() -> void:
	var rig := _rig(17)
	var owner: Node = rig.owner
	var session: Node = rig.session
	checks["only_explicit_host_team_policy"] = rig.setup == OK and rig.bound == OK and rig.invalid_policy == ERR_INVALID_PARAMETER and rig.offline_denied == ERR_UNAUTHORIZED
	checks["waiting_cannot_sample"] = owner.sample_after_movement(100) == ERR_UNAVAILABLE and owner.frame_snapshot().is_empty()
	var one: Error = session.mark_peer_ready(41)
	checks["one_ready_cannot_score"] = one == OK and owner.sample_after_movement(100) == ERR_UNAVAILABLE and rig.activated.is_empty()
	var two: Error = session.mark_peer_ready(17)
	checks["g08_two_authored_bodies_registered"] = two == OK and rig.activated == [17, 41] and rig.registrations == [OK, OK]
	var neutral_code: Error = owner.sample_after_movement(100)
	var neutral: Dictionary = owner.frame_snapshot()
	checks["source_receiving_zone_at_endcenter"] = center.global_position.is_equal_approx(Vector3(0, 0, -3.1))
	checks["neutral_frozen_at_real_starts"] = neutral_code == OK and neutral.objective_phase == "neutral" and neutral.score_team1 == 0 and neutral.score_team2 == 0
	checks["teams_from_copied_server_policy_not_peer_order_formula"] = neutral.teams == [{"peer_id": 17, "team": 2}, {"peer_id": 41, "team": 1}]
	_position(rig, 17, -0.50)
	var step1: Error = owner.sample_after_movement(101)
	var step2: Error = owner.sample_after_movement(102)
	var holding: Dictionary = owner.frame_snapshot()
	checks["provisional_team2_holding_at_last_tick"] = step1 == OK and step2 == OK and holding.holding_team == 2 and holding.hold_ticks == 2 and holding.winner == 0
	_position(rig, 41, 0.50 if not planted else 1.20)
	if planted:
		_position(rig, 17, -1.20)
	var contested_code: Error = owner.sample_after_movement(103)
	var contested: Dictionary = owner.frame_snapshot()
	checks["same_authority_tick_contested_instead_of_award"] = contested_code == OK and contested.objective_phase == "contested" and contested.team1_present == 1 and contested.team2_present == 1 and contested.holding_team == 2 and contested.hold_ticks == 2 and rig.awards.is_empty()
	_position(rig, 17, -1.20)
	_position(rig, 41, 0.50)
	var first: Error = owner.sample_after_movement(104)
	var before: Dictionary = owner.frame_snapshot()
	var replay: Error = owner.sample_after_movement(104)
	var gap: Error = owner.sample_after_movement(106)
	checks["fixture_clock_guards_do_not_mutate"] = first == OK and replay == ERR_INVALID_DATA and gap == ERR_INVALID_DATA and owner.frame_snapshot() == before
	var second: Error = owner.sample_after_movement(105)
	var awarded: Error = owner.sample_after_movement(106)
	var output: Dictionary = owner.frame_snapshot()
	checks["no_reassignment_and_one_score_from_authority"] = second == OK and awarded == OK and output.objective_phase == "captured" and output.score_team1 == 1 and output.score_team2 == 0 and output.winner == 1 and output.server_tick == 106 and rig.awards.size() == 1 and rig.awards[0] == output
	var again: Error = owner.sample_after_movement(107)
	output["score_team1"] = 42
	output.teams[0]["team"] = 1
	var preserved: Dictionary = owner.frame_snapshot()
	checks["score_is_read_only_and_no_second_award"] = again == ERR_UNAVAILABLE and preserved.score_team1 == 1 and preserved.teams[0].team == 2 and rig.awards.size() == 1
	var ended: Error = session.end_round("frozen objective complete")
	var last: Dictionary = owner.frame_snapshot()
	checks["terminal_capture_has_no_ghost_bodies"] = ended == OK and last.session_phase == "ended" and last.winner == 1 and last.score_team1 == 1 and last.teams.is_empty() and rig.participants.is_empty()
	measured["authority_timeline"] = rig.frames
	measured["awards"] = rig.awards


func _run_disconnect() -> void:
	var rig := _rig(23)
	var session: Node = rig.session
	var owner: Node = rig.owner
	session.mark_peer_ready(17)
	session.mark_peer_ready(41)
	_position(rig, 17, -0.50)
	_position(rig, 41, 0.50)
	var accepted: Error = owner.sample_after_movement(880)
	var prior: Dictionary = owner.frame_snapshot()
	var remove: Error = session.remove_peer(41)
	var final: Dictionary = owner.frame_snapshot()
	checks["disconnected_contender_ends_instead_of_free_score"] = accepted == OK and prior.objective_phase == "contested" and remove == OK and owner.sample_after_movement(881) == ERR_UNAVAILABLE and final.session_phase == "ended" and final.terminal_reason == "participant left" and final.winner == 0 and final.team1_present == 0 and final.team2_present == 0 and final.teams.is_empty() and rig.awards.is_empty() and rig.participants.is_empty()
	measured["disconnect_control"] = rig.frames


func _run_missing_body() -> void:
	var rig := _rig(29, 41)
	var session: Node = rig.session
	var owner: Node = rig.owner
	session.mark_peer_ready(17)
	session.mark_peer_ready(41)
	var denied: Error = owner.sample_after_movement(900)
	checks["reject_active_roster_without_every_body"] = denied == ERR_UNAVAILABLE and owner.frame_snapshot().is_empty()
	owner.set_multiplayer_authority(71)
	checks["replica_cannot_sample"] = owner.sample_after_movement(901) == ERR_UNAUTHORIZED
	owner.set_multiplayer_authority(1)
	session.end_round("incomplete body diagnostic")
	var terminal: Dictionary = owner.frame_snapshot()
	checks["unsampled_terminal_does_not_invent_occupancy"] = terminal.objective_phase == "unsampled" and terminal.winner == 0 and terminal.teams.is_empty()

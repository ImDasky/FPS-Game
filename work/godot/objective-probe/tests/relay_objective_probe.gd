extends Node3D
## Headless Godot: deterministic rule cases plus two actual G04 controller walks
## through the G03 receiving scene. No weapon, network transport or approval.
const OBJECTIVE := preload("res://objective/relay_objective.gd")
const SLICE := preload("res://scenes/relay_slice.tscn")
const PLAYER := preload("res://player/relay_player.tscn")
const WALK_LIMIT_PER_ROUND := 315

var checks: Dictionary = {}
var samples: Dictionary = {}
var timeline: Array[Dictionary] = []
var round_wins: Array[Dictionary] = []
var planted_block := false
var clock := 0
var round_clock := 0
var round_index := 1
var entered_tick := -1
var floor_ticks := 0
var blocker_contacts := 0
var start: Marker3D
var target: Marker3D
var runner: CharacterBody3D
var judge: Node3D


func _ready() -> void:
	planted_block = OS.get_cmdline_user_args().has("--plant-route-blocker")
	_check_rules()
	var stage := SLICE.instantiate()
	add_child(stage)
	start = stage.get_node_or_null("Markers/StartCenter") as Marker3D
	target = stage.get_node_or_null("Markers/EndCenter") as Marker3D
	if start == null or target == null:
		checks["source_markers_present"] = false
		_finish()
		return
	checks["source_markers_present"] = true
	checks["source_markers_unchanged"] = start.global_position.is_equal_approx(Vector3(0, 0, 9)) and target.global_position.is_equal_approx(Vector3(0, 0, -3.1))
	if planted_block:
		_add_planted_blocker()
	runner = PLAYER.instantiate()
	runner.local_input_enabled = false
	add_child(runner)
	runner.global_transform = start.global_transform
	judge = _objective(target, true, 60, Vector3(0.65, 0.25, 0.55))
	judge.capture_awarded.connect(func(r: int, tick: int, team: int) -> void:
		round_wins.append({"round_id": r, "server_tick": tick, "team": team})
	)
	checks["route_round_one_initializes"] = judge.begin_round(1, 0)


func _objective(marker: Marker3D, permitted: bool, ticks: int, extent: Vector3) -> Node3D:
	var objective := OBJECTIVE.new()
	objective.allow_offline_diagnostic = permitted
	objective.exclusive_hold_ticks = ticks
	objective.half_extent_m = extent
	add_child(objective)
	objective.center_marker_path = objective.get_path_to(marker)
	return objective


func _witness(foot: Vector3) -> CharacterBody3D:
	var witness := CharacterBody3D.new()
	witness.position = foot
	add_child(witness)
	return witness


func _entry(id: int, team: int, body: CharacterBody3D) -> Dictionary:
	return {"peer_id": id, "team": team, "body": body}


func _check_rules() -> void:
	var mark := Marker3D.new()
	mark.position = Vector3(15.0, 0.0, 15.0)
	add_child(mark)
	var a := _witness(mark.position)
	var ally := _witness(mark.position + Vector3(-0.50, 0.0, 0.0))
	var b := _witness(mark.position + Vector3(0.50, 0.0, 0.0))
	var blue := _entry(2, 1, a)
	var blue_second := _entry(3, 1, ally)
	var red := _entry(4, 2, b)
	var extent := Vector3(0.50, 0.25, 0.50)
	var denied := _objective(mark, false, 3, extent)
	checks["offline_default_cannot_score"] = not denied.begin_round(1, 0) and denied.sample_tick(1, [blue]).reason == "not_authority"
	var replica := _objective(mark, true, 3, extent)
	replica.set_multiplayer_authority(909)
	checks["replica_cannot_mutate"] = not replica.begin_round(1, 0) and replica.sample_tick(1, [blue]).reason == "not_authority"
	var u := _objective(mark, true, 3, extent)
	var mirror := _objective(mark, true, 3, extent)
	var red_only := _objective(mark, true, 3, extent)
	checks["unit_round_opens_once"] = u.begin_round(1, 0) and not u.begin_round(2, 0)
	mirror.begin_round(1, 0)
	red_only.begin_round(1, 0)
	var first: Dictionary = u.sample_tick(1, [])
	var second: Dictionary = u.sample_tick(2, [blue])
	var third: Dictionary = u.sample_tick(3, [blue_second, blue])
	mirror.sample_tick(1, [])
	mirror.sample_tick(2, [blue])
	mirror.sample_tick(3, [blue, blue_second])
	var contested: Dictionary = u.sample_tick(4, [blue, red])
	var reverse: Dictionary = mirror.sample_tick(4, [red, blue])
	checks["empty_no_progress"] = first.applied and first.winner == 0 and first.hold_ticks == 0 and first.holding_team == 0
	checks["teammates_do_not_accelerate_hold"] = second.hold_ticks == 1 and third.hold_ticks == 2 and third.team1_in_zone == 2
	checks["same_tick_opponents_pause_at_last_tick"] = contested.applied and contested.team1_in_zone == 1 and contested.team2_in_zone == 1 and contested.winner == 0 and contested.hold_ticks == 2
	checks["batch_arrival_order_independent"] = contested == reverse
	var before: Dictionary = u.snapshot()
	var dup_peer: Dictionary = u.sample_tick(5, [blue, _entry(2, 2, b)])
	var dup_body: Dictionary = u.sample_tick(5, [blue, _entry(5, 2, a)])
	var invalid_body: Dictionary = u.sample_tick(5, [{"peer_id": 5, "team": 2, "body": Vector3.ONE}])
	var injected_position: Dictionary = u.sample_tick(5, [{"peer_id": 5, "team": 2, "body": b, "position": mark.position}])
	var oversized: Array = []
	oversized.resize(21)
	var cap: Dictionary = u.sample_tick(5, oversized)
	var gap: Dictionary = u.sample_tick(6, [blue])
	var replay: Dictionary = u.sample_tick(4, [blue])
	checks["bad_samples_do_not_advance"] = before == u.snapshot() and dup_peer.reason == "duplicate_occupant" and dup_body.reason == "duplicate_occupant" and invalid_body.reason == "invalid_roster" and injected_position.reason == "invalid_roster" and cap.reason == "over_capacity"
	checks["only_next_server_tick_accepted"] = gap.reason == "nonconsecutive_tick" and replay.reason == "nonconsecutive_tick"
	b.position.x += 0.015625
	var captured: Dictionary = u.sample_tick(5, [blue, red])
	checks["outside_boundary_does_not_contest"] = captured.applied and captured.team2_in_zone == 0 and captured.winner == 1 and captured.hold_ticks == 3
	checks["post_capture_no_double_score"] = u.sample_tick(6, [blue]).reason == "no_open_round" and u.snapshot().winner == 1
	checks["round_resets_occupancy_and_score"] = u.begin_round(2, 5) and u.snapshot().winner == 0 and u.snapshot().hold_ticks == 0 and u.snapshot().team1_in_zone == 0
	b.position.x = mark.position.x
	red_only.sample_tick(1, [blue, blue_second])
	red_only.sample_tick(2, [blue])
	var takeover: Dictionary = red_only.sample_tick(3, [red])
	red_only.sample_tick(4, [red])
	var leave: Dictionary = red_only.sample_tick(5, [])
	checks["change_of_team_starts_new_hold"] = takeover.holding_team == 2 and takeover.hold_ticks == 1 and takeover.winner == 0
	checks["empty_after_presence_clears_progress"] = leave.holding_team == 0 and leave.hold_ticks == 0 and leave.winner == 0
	b.position.y = mark.position.y + 0.30
	var height: Dictionary = red_only.sample_tick(6, [red])
	checks["other_elevation_not_on_objective"] = height.team2_in_zone == 0
	b.position.y = mark.position.y
	b.set_multiplayer_authority(4)
	var unowned: Dictionary = red_only.sample_tick(7, [red])
	checks["remote_owned_body_is_not_a_witness"] = unowned.reason == "invalid_roster"
	b.set_multiplayer_authority(1)
	var y1: Dictionary = red_only.sample_tick(7, [red])
	var y2: Dictionary = red_only.sample_tick(8, [red])
	var y3: Dictionary = red_only.sample_tick(9, [red])
	checks["second_team_can_capture_in_same_number_of_ticks"] = y1.hold_ticks == 1 and y2.hold_ticks == 2 and y3.hold_ticks == 3 and y3.winner == 2
	samples["unit_timeline"] = {"empty": first, "friendly_pair": third, "contested": contested, "reverse": reverse, "boundary_outside": captured, "takeover": takeover, "opposite_team_capture": y3}


func _add_planted_blocker() -> void:
	var wall := StaticBody3D.new()
	wall.position = Vector3(0.0, 1.40, 1.30)
	wall.collision_layer = 1
	var geom := BoxShape3D.new()
	geom.size = Vector3(2.20, 2.8, 0.2)
	var obstacle := CollisionShape3D.new()
	obstacle.shape = geom
	wall.add_child(obstacle)
	add_child(wall)


func _physics_process(delta: float) -> void:
	if runner == null or judge == null:
		return
	clock += 1
	round_clock += 1
	# The avatar is never teleported to the objective. Reset to the authored
	# start only between trials, and walk at G04's own production path.
	var input_axes := Vector2(0, 1) if runner.global_position.z > target.global_position.z + 0.04 else Vector2.ZERO
	runner.step_motion(delta, input_axes)
	if runner.is_on_floor():
		floor_ticks += 1
	for i in range(runner.get_slide_collision_count()):
		if runner.get_slide_collision(i).get_normal().z > 0.9:
			blocker_contacts += 1
	var observed: Dictionary = judge.sample_tick(clock, [_entry(2, round_index, runner)])
	if not observed.applied:
		checks["route_sample_rejected"] = false
		samples["route_sample_issue"] = observed
		_finish()
		return
	var occupants := int(observed.team1_in_zone) + int(observed.team2_in_zone)
	if occupants > 0 and entered_tick < 0:
		entered_tick = clock
	if observed.winner == 0 and round_clock < WALK_LIMIT_PER_ROUND:
		return
	var feet := runner.global_position
	timeline.append({"round_id": round_index, "entry_tick": entered_tick, "ending_tick": clock, "round_ticks": round_clock,
		"grounded_ticks": floor_ticks, "blocker_collision_samples": blocker_contacts, "winner": observed.winner,
		"hold_ticks": observed.hold_ticks, "end_position_m": [feet.x, feet.y, feet.z]})
	checks["round_%d_walk_reached_and_captured" % round_index] = entered_tick > 0 and observed.winner == round_index and clock - entered_tick == 59 and feet.distance_to(target.global_position) < 0.25 and floor_ticks >= round_clock - 4 and blocker_contacts == 0
	if round_index == 2 or observed.winner == 0:
		checks["two_rounds_once_per_team"] = round_wins.size() == 2 and round_wins[0].team == 1 and round_wins[1].team == 2
		_finish()
		return
	round_index += 1
	checks["route_round_two_resets"] = judge.begin_round(round_index, clock) and judge.snapshot().hold_ticks == 0
	round_clock = 0
	floor_ticks = 0
	entered_tick = -1
	blocker_contacts = 0
	runner.velocity = Vector3.ZERO
	runner.global_transform = start.global_transform


func _finish() -> void:
	set_physics_process(false)
	var passed := not checks.values().has(false)
	print("G12_OBJECTIVE " + JSON.stringify({"pass": passed, "engine": Engine.get_version_info().get("string"),
		"physics_ticks_per_second": Engine.physics_ticks_per_second, "marker_span_m": start.global_position.distance_to(target.global_position) if start != null and target != null else -1.0,
		"planted_route_blocker": planted_block, "checks": checks, "unit_samples": samples, "route_rounds": timeline,
		"capture_events": round_wins, "f01_human_review": false, "multiplayer_match_executed": false, "combat_executed": false}, "", true, true))
	get_tree().quit(0 if passed else 1)

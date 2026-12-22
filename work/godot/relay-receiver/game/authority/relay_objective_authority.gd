extends Node
## Thin G08 ↔ G12 composition for the two-seat Relay pilot. No sockets, RPC,
## body movement or client-provided team/score/pose. Call after authority motion.
signal frame_committed(frame: Dictionary)
signal score_committed(frame: Dictionary)

const SERVER_ID := 1

# Only the non-network frozen-input smoke enables this.
@export var allow_offline_fixture := false

var _session: Node
var _objective: Node
var _teams_by_slot := PackedInt32Array()
var _players: Dictionary = {}
var _round_id := 0
var _active := false
var _opened := false
var _last_frame: Dictionary = {}


func _is_authority() -> bool:
	if not is_inside_tree() or not multiplayer.has_multiplayer_peer() or not multiplayer.is_server():
		return false
	if multiplayer.get_unique_id() != SERVER_ID or not is_multiplayer_authority():
		return false
	var peer := multiplayer.multiplayer_peer
	if peer is OfflineMultiplayerPeer:
		return allow_offline_fixture
	return peer != null and peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED


## Host explicitly chooses a team for each authored seat. No assignment comes
## from peer ID or client input. The opposite teams are fixture scope, not N05.
func bind_session(session: Node, objective: Node, round_id: int, teams_by_slot: PackedInt32Array) -> Error:
	if not _is_authority():
		return ERR_UNAUTHORIZED
	if _session != null:
		return ERR_ALREADY_IN_USE
	if round_id < 1 or teams_by_slot.size() != 2 or not teams_by_slot.has(1) or not teams_by_slot.has(2):
		return ERR_INVALID_PARAMETER
	if not _valid_component(session) or not _valid_component(objective):
		return ERR_INVALID_PARAMETER
	if not session.has_method("snapshot") or not session.has_signal("round_started") or not session.has_signal("round_finished") or not session.has_signal("player_removed"):
		return ERR_INVALID_PARAMETER
	if not objective.has_method("begin_round") or not objective.has_method("sample_tick"):
		return ERR_INVALID_PARAMETER
	if session.snapshot().get("phase") != "WAITING":
		return ERR_UNAVAILABLE
	_session = session
	_objective = objective
	_round_id = round_id
	_teams_by_slot = teams_by_slot.duplicate()
	session.round_started.connect(_on_round_started)
	session.round_finished.connect(_on_round_finished)
	session.player_removed.connect(_on_player_removed)
	return OK


func _valid_component(component: Node) -> bool:
	return is_instance_valid(component) and component.is_inside_tree() and component.get_tree() == get_tree() and component.get_multiplayer_authority() == SERVER_ID


## Call from the server's existing G08 player_spawned handler, after adding
## the actual body at the supplied spawn transform. No new/unapproved spawn.
func register_body(peer_id: int, actor: CharacterBody3D) -> Error:
	if not _is_authority():
		return ERR_UNAUTHORIZED
	if not is_instance_valid(_session) or _active or _opened or peer_id <= SERVER_ID or not _valid_component(actor):
		return ERR_UNAVAILABLE
	if actor.is_queued_for_deletion() or not actor.global_position.is_finite():
		return ERR_INVALID_PARAMETER
	if _players.has(peer_id):
		return ERR_ALREADY_IN_USE
	for registered: Dictionary in _players.values():
		if registered.body == actor:
			return ERR_ALREADY_IN_USE
	var live: Dictionary = _session.snapshot()
	if live.get("phase") != "ACTIVE":
		return ERR_UNAVAILABLE
	for seat: Dictionary in live.seats:
		if int(seat.peer_id) != peer_id:
			continue
		var slot := int(seat.slot)
		var authored: Transform3D = seat.spawn
		if slot < 0 or slot >= _teams_by_slot.size() or actor.global_position.distance_to(authored.origin) > 0.002:
			return ERR_INVALID_PARAMETER
		_players[peer_id] = {"peer_id": peer_id, "team": _teams_by_slot[slot], "body": actor}
		return OK
	return ERR_DOES_NOT_EXIST


func _on_round_started() -> void:
	if _is_authority():
		var live: Dictionary = _session.snapshot()
		var every_body_owned: bool = live.phase == "ACTIVE" and live.seats.size() == 2 and _players.size() == 2
		for seat: Dictionary in live.seats:
			every_body_owned = every_body_owned and _players.has(seat.peer_id)
		_active = every_body_owned


func _on_player_removed(peer_id: int) -> void:
	if _is_authority():
		_players.erase(peer_id)


func _on_round_finished(reason: String) -> void:
	if not _is_authority():
		return
	_active = false
	_players.clear()
	var terminal := _last_frame.duplicate(true)
	if terminal.is_empty():
		terminal = {"server_tick": -1, "objective_phase": "unsampled", "holding_team": 0,
			"hold_ticks": 0, "winner": 0, "score_team1": 0, "score_team2": 0}
	terminal["round_id"] = _round_id
	terminal["session_phase"] = "ended"
	terminal["terminal_reason"] = reason
	terminal["teams"] = []
	terminal["team1_present"] = 0
	terminal["team2_present"] = 0
	_last_frame = terminal
	frame_committed.emit(terminal.duplicate(true))


## Freeze count state only after G16 has simulated this tick. Consumers of
## frame_committed may mirror meaningful transitions / terminal results.
func sample_after_movement(server_tick: int) -> Error:
	if not _is_authority():
		return ERR_UNAUTHORIZED
	if not _active or _players.size() != 2 or not _valid_component(_objective) or _last_frame.get("winner", 0) != 0:
		return ERR_UNAVAILABLE
	if server_tick < 1:
		return ERR_INVALID_PARAMETER
	if not _opened:
		if not _objective.begin_round(_round_id, server_tick - 1):
			return ERR_INVALID_DATA
		_opened = true
	var peer_ids := _players.keys()
	peer_ids.sort()
	var authority_roster: Array[Dictionary] = []
	var assigned_teams: Array[Dictionary] = []
	for peer_id: int in peer_ids:
		var participant: Dictionary = _players[peer_id]
		authority_roster.append(participant)
		assigned_teams.append({"peer_id": peer_id, "team": participant.team})
	var raw: Dictionary = _objective.sample_tick(server_tick, authority_roster)
	if not raw.get("applied", false):
		return ERR_INVALID_DATA
	var a := int(raw.team1_in_zone)
	var b := int(raw.team2_in_zone)
	var winner := int(raw.winner)
	var phase := "neutral"
	if winner != 0:
		phase = "captured"
	elif a > 0 and b > 0:
		phase = "contested"
	elif a > 0 or b > 0:
		phase = "holding"
	var committed := {"round_id": int(raw.round_id), "server_tick": int(raw.server_tick),
		"session_phase": "active", "objective_phase": phase, "teams": assigned_teams,
		"team1_present": a, "team2_present": b, "holding_team": int(raw.holding_team),
		"hold_ticks": int(raw.hold_ticks), "winner": winner,
		"score_team1": int(winner == 1), "score_team2": int(winner == 2)}
	_last_frame = committed
	frame_committed.emit(committed.duplicate(true))
	if winner != 0:
		score_committed.emit(committed.duplicate(true))
	return OK


## Outbound values are data only; consumers cannot mutate score or team mapping.
func frame_snapshot() -> Dictionary:
	return _last_frame.duplicate(true)

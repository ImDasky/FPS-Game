extends Node
## One-way G19 frame presenter. Both endpoints mount the same node name.
## No input/command/score-ingress RPC exists on this shared component.
signal state_observed(frame: Dictionary)

const SERVER_ID := 1
const SESSION_PHASES := ["active", "ended"]
const OBJECTIVE_PHASES := ["unsampled", "neutral", "holding", "contested", "captured"]

var _owner: Node
var _last: Dictionary = {}
var _last_signature: Array = []


func bind_authority(owner: Node) -> Error:
	if not _is_server():
		return ERR_UNAUTHORIZED
	if _owner != null:
		return ERR_ALREADY_IN_USE
	if not is_instance_valid(owner) or not owner.is_inside_tree() or owner.get_tree() != get_tree() or owner.get_multiplayer_authority() != SERVER_ID or not owner.has_signal("frame_committed"):
		return ERR_INVALID_PARAMETER
	_owner = owner
	_owner.frame_committed.connect(_on_authority_frame)
	return OK


func latest_frame() -> Dictionary:
	return _last.duplicate(true)


func _is_server() -> bool:
	return is_inside_tree() and multiplayer.has_multiplayer_peer() and multiplayer.is_server() and multiplayer.get_unique_id() == SERVER_ID and is_multiplayer_authority()


func _on_authority_frame(frame: Dictionary) -> void:
	if not _is_server() or not _valid_next(frame):
		return
	# State changes only: presentation gets neutral/holding/contested/captured/
	# ended, not a continuous hold-progress clock or per-tick network stream.
	var key := [frame.round_id, frame.session_phase, frame.objective_phase,
		frame.team1_present, frame.team2_present, frame.holding_team, frame.winner, frame.teams]
	if key == _last_signature:
		return
	_last_signature = key.duplicate(true)
	_last = frame.duplicate(true)
	for peer_id in multiplayer.get_peers():
		_receive_objective_frame.rpc_id(peer_id, _last)
	state_observed.emit(_last.duplicate(true))


@rpc("authority", "call_remote", "reliable")
func _receive_objective_frame(frame: Dictionary) -> void:
	if _is_server() or multiplayer.get_remote_sender_id() != SERVER_ID or not _valid_next(frame):
		return
	_last = frame.duplicate(true)
	state_observed.emit(_last.duplicate(true))


func _valid_next(frame: Dictionary) -> bool:
	for key: String in ["round_id", "server_tick", "winner", "score_team1", "score_team2",
			"holding_team", "team1_present", "team2_present"]:
		if typeof(frame.get(key)) != TYPE_INT:
			return false
	if frame.round_id <= 0 or frame.server_tick < -1 or not frame.get("session_phase") in SESSION_PHASES or not frame.get("objective_phase") in OBJECTIVE_PHASES:
		return false
	if not frame.get("teams") is Array or frame.winner < 0 or frame.winner > 2:
		return false
	if frame.score_team1 != int(frame.winner == 1) or frame.score_team2 != int(frame.winner == 2):
		return false
	if _last.is_empty() or frame.round_id > _last.round_id:
		return true
	if frame.round_id < _last.round_id or _last.session_phase == "ended":
		return false
	return frame.server_tick > _last.server_tick or (frame.server_tick == _last.server_tick and frame.session_phase == "ended")

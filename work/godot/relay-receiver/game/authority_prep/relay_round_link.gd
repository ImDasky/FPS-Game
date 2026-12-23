extends Node
## Existing generation-scoped local round transport, with compatibility before Ready.
## Sender never supplies its peer ID, seat/team, position or score.
const Profile := preload("res://authority_prep/relay_compatibility.gd")
signal round_opened(round_id: int)
signal state_observed(state: Dictionary)
signal ready_received(peer_id: int, round_id: int)
signal compatibility_decided(peer_id: int, build: String, map_path: String, decision: Dictionary)
signal compatibility_received(peer_id: int, decision: Dictionary)
signal compatibility_visible(decision: Dictionary)

const SERVER_ID := 1
const PHASES := ["WAITING","ACTIVE","ENDED"]

var _round_id := 0
var _phase := "ENDED"
var _map_path := ""
var _offered := false
var _local_decision: Dictionary = {}
var _decisions: Dictionary = {}
var _receipts: Dictionary = {}


func configure_compatibility(map_path: String) -> Error:
	if not _map_path.is_empty() or not map_path.begins_with("res://") or not map_path.ends_with(".tscn"):
		return ERR_INVALID_DATA
	_map_path = map_path
	return OK


func local_profile() -> Dictionary:
	return {"build":Profile.BUILD,"map":_map_path}


func local_compatibility() -> Dictionary:
	return _local_decision.duplicate(true)


func local_compatible() -> bool:
	return _local_decision.get("compatible", false)


func check_local_compatibility() -> Error:
	if _owns() or _offered or _map_path.is_empty() or not _connected():
		return ERR_UNAVAILABLE
	_offered = true
	return rpc_id(SERVER_ID, &"_offer_profile", Profile.BUILD, _map_path)


func retire_peer(peer_id: int) -> Dictionary:
	var decision: Dictionary = _decisions.get(peer_id, {})
	var received := _receipts.erase(peer_id)
	_decisions.erase(peer_id)
	return {"reason":decision.get("reason","unchecked"),"received":received,"remaining":_decisions.size()}


func _connected() -> bool:
	return multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED


func _owns() -> bool:
	return _connected() and multiplayer.is_server() and multiplayer.get_unique_id() == SERVER_ID and is_multiplayer_authority()


func _admissible(peer_id: int) -> bool:
	return _receipts.has(peer_id) and _decisions.has(peer_id) and _decisions[peer_id].compatible and multiplayer.get_peers().has(peer_id)


@rpc("any_peer", "call_remote", "reliable")
func _offer_profile(build: String, map_path: String) -> void:
	if not _owns():
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender <= SERVER_ID or not multiplayer.get_peers().has(sender) or _decisions.has(sender):
		return
	var decision := Profile.inspect(build, map_path, _map_path)
	_decisions[sender] = decision
	compatibility_decided.emit(sender, build, map_path, decision.duplicate(true))
	_receive_profile.rpc_id(sender, decision)


@rpc("authority", "call_remote", "reliable")
func _receive_profile(decision: Dictionary) -> void:
	if _owns() or not _offered or not _local_decision.is_empty() or multiplayer.get_remote_sender_id() != SERVER_ID:
		return
	_local_decision = decision.duplicate(true)
	compatibility_visible.emit(_local_decision.duplicate(true))
	_ack_profile.rpc_id(SERVER_ID, _local_decision)


@rpc("any_peer", "call_remote", "reliable")
func _ack_profile(decision: Dictionary) -> void:
	if not _owns():
		return
	var sender := multiplayer.get_remote_sender_id()
	if not multiplayer.get_peers().has(sender) or _receipts.has(sender) or not _decisions.has(sender) or _decisions[sender] != decision:
		return
	_receipts[sender] = true
	compatibility_received.emit(sender, decision.duplicate(true))
	if not decision.compatible:
		# Let the real client display and acknowledge the reason before releasing
		# its temporary transport slot. It never obtains a lobby seat.
		_disconnect_incompatible.call_deferred(sender)


func _disconnect_incompatible(peer_id: int) -> void:
	if _owns() and _receipts.has(peer_id) and _decisions.has(peer_id) and not _decisions[peer_id].compatible and multiplayer.get_peers().has(peer_id):
		multiplayer.multiplayer_peer.disconnect_peer(peer_id)


func open_round(round_id: int) -> Error:
	if not _owns():
		return ERR_UNAUTHORIZED
	if _phase != "ENDED" or round_id != _round_id + 1:
		return ERR_UNAVAILABLE
	_round_id = round_id
	_phase = "WAITING"
	for peer_id in multiplayer.get_peers():
		invite_connected_peer(peer_id)
	round_opened.emit(round_id)
	return OK


func invite_connected_peer(peer_id: int) -> void:
	if _owns() and _phase == "WAITING" and _round_id > 0 and _admissible(peer_id):
		_receive_round_open.rpc_id(peer_id, _round_id)


func signal_client_ready() -> Error:
	if multiplayer.is_server() or not local_compatible() or _round_id < 1 or _phase != "WAITING" or not _connected():
		return ERR_UNAVAILABLE
	return rpc_id(SERVER_ID, &"_receive_ready", _round_id)


@rpc("authority", "call_remote", "reliable")
func _receive_round_open(round_id: int) -> void:
	if multiplayer.is_server() or multiplayer.get_remote_sender_id() != SERVER_ID or not local_compatible() or _phase != "ENDED" or round_id != _round_id + 1:
		return
	_round_id = round_id
	_phase = "WAITING"
	round_opened.emit(round_id)


@rpc("any_peer", "call_remote", "reliable")
func _receive_ready(round_id: int) -> void:
	if not _owns() or round_id != _round_id or _phase != "WAITING":
		return
	var sender := multiplayer.get_remote_sender_id()
	if _admissible(sender):
		ready_received.emit(sender, round_id)


func publish_state(state: Dictionary) -> Error:
	if not _owns():
		return ERR_UNAUTHORIZED
	if not _valid_next(state):
		return ERR_INVALID_DATA
	_phase = state.phase
	for peer_id in multiplayer.get_peers():
		if _admissible(peer_id):
			_receive_state.rpc_id(peer_id, state)
	state_observed.emit(state)
	return OK


@rpc("authority", "call_remote", "reliable")
func _receive_state(state: Dictionary) -> void:
	if multiplayer.is_server() or multiplayer.get_remote_sender_id() != SERVER_ID or not local_compatible() or not _valid_next(state):
		return
	_phase = state.phase
	state_observed.emit(state)


func _valid_next(state: Dictionary) -> bool:
	var next_phase: String = state.get("phase", "")
	return state.get("round_id", 0) == _round_id and next_phase in PHASES and PHASES.find(next_phase) >= PHASES.find(_phase)

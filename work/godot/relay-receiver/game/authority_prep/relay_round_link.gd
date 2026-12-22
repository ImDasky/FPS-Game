extends Node
## Existing generation-scoped local round transport, with lobby-owned ready.
## Sender never supplies its peer ID, seat/team, position or score.
signal round_opened(round_id: int)
signal state_observed(state: Dictionary)
signal ready_received(peer_id: int, round_id: int)

const SERVER_ID := 1
const PHASES := ["WAITING","ACTIVE","ENDED"]

var _round_id := 0
var _phase := "ENDED"


func _owns() -> bool:
	return multiplayer.is_server() and multiplayer.get_unique_id() == SERVER_ID and is_multiplayer_authority()


func open_round(round_id: int) -> Error:
	if not _owns():
		return ERR_UNAUTHORIZED
	if _phase != "ENDED" or round_id != _round_id + 1:
		return ERR_UNAVAILABLE
	_round_id = round_id
	_phase = "WAITING"
	for peer_id in multiplayer.get_peers():
		_receive_round_open.rpc_id(peer_id, round_id)
	round_opened.emit(round_id)
	return OK


func invite_connected_peer(peer_id: int) -> void:
	if _owns() and _phase == "WAITING" and _round_id > 0 and multiplayer.get_peers().has(peer_id):
		_receive_round_open.rpc_id(peer_id, _round_id)


func signal_client_ready() -> Error:
	if multiplayer.is_server() or _round_id < 1 or _phase != "WAITING" or not multiplayer.multiplayer_peer or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
		return ERR_UNAVAILABLE
	return rpc_id(SERVER_ID, &"_receive_ready", _round_id)


@rpc("authority", "call_remote", "reliable")
func _receive_round_open(round_id: int) -> void:
	if multiplayer.is_server() or multiplayer.get_remote_sender_id() != SERVER_ID or _phase != "ENDED" or round_id != _round_id + 1:
		return
	_round_id = round_id
	_phase = "WAITING"
	round_opened.emit(round_id)


@rpc("any_peer", "call_remote", "reliable")
func _receive_ready(round_id: int) -> void:
	if not _owns() or round_id != _round_id or _phase != "WAITING":
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender > SERVER_ID and multiplayer.get_peers().has(sender):
		ready_received.emit(sender, round_id)


func publish_state(state: Dictionary) -> Error:
	if not _owns():
		return ERR_UNAUTHORIZED
	if not _valid_next(state):
		return ERR_INVALID_DATA
	_phase = state.phase
	for peer_id in multiplayer.get_peers():
		_receive_state.rpc_id(peer_id, state)
	state_observed.emit(state)
	return OK


@rpc("authority", "call_remote", "reliable")
func _receive_state(state: Dictionary) -> void:
	if multiplayer.is_server() or multiplayer.get_remote_sender_id() != SERVER_ID or not _valid_next(state):
		return
	_phase = state.phase
	state_observed.emit(state)


func _valid_next(state: Dictionary) -> bool:
	var next_phase: String = state.get("phase", "")
	return state.get("round_id", 0) == _round_id and next_phase in PHASES and PHASES.find(next_phase) >= PHASES.find(_phase)

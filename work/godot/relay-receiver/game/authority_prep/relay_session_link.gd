extends Node
## Authority adapter. Each peer places this Node at exactly the same scene path.
## Client supplies only a ready intent; no peer or slot claims and no position input.
signal state_observed(state: Dictionary)

var _owner: Node


func bind_authority(session: Node) -> Error:
	if not multiplayer.is_server() or get_multiplayer_authority() != 1:
		return ERR_UNAUTHORIZED
	if _owner != null or not is_instance_valid(session):
		return ERR_INVALID_PARAMETER
	_owner = session
	multiplayer.peer_disconnected.connect(_peer_left)
	return OK


func signal_client_ready() -> Error:
	if multiplayer.is_server() or not multiplayer.multiplayer_peer or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
		return ERR_UNAVAILABLE
	_receive_ready.rpc_id(1)
	return OK


@rpc("any_peer", "call_remote", "reliable")
func _receive_ready() -> void:
	if not multiplayer.is_server() or _owner == null:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender <= 1 or not multiplayer.get_peers().has(sender):
		return
	var result: Error = _owner.mark_peer_ready(sender)
	if result == OK:
		publish()


func _peer_left(peer_id: int) -> void:
	if not multiplayer.is_server() or _owner == null:
		return
	if _owner.remove_peer(peer_id) == OK:
		publish()


func publish() -> void:
	if multiplayer.is_server() and _owner != null:
		var data: Dictionary = _owner.snapshot()
		for remote in multiplayer.get_peers():
			_receive_state.rpc_id(remote, data)
		state_observed.emit(data)


@rpc("authority", "call_remote", "reliable")
func _receive_state(state: Dictionary) -> void:
	if not multiplayer.is_server() and multiplayer.get_remote_sender_id() == 1:
		state_observed.emit(state)

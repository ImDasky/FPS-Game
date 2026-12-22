extends Node
## Two-seat pilot adapter: the client supplies axes only; the authority owns and simulates the body.
## This diagnostic sends reliable pose snapshots, with no prediction or smoothing.
signal intent_observed(peer_id: int, axes: Vector2)
signal poses_observed(frame: int, positions: Dictionary)

var _bodies: Dictionary = {}
var _axes: Dictionary = {}
var _frame := 0
var _last_received := 0

func _authority() -> bool:
	return is_inside_tree() and multiplayer.has_multiplayer_peer() and multiplayer.is_server() and get_multiplayer_authority()==1

func register_body(peer_id: int, actor: CharacterBody3D) -> Error:
	if not _authority(): return ERR_UNAUTHORIZED
	if peer_id<=1 or not is_instance_valid(actor) or not actor.is_inside_tree() or not actor.has_method("step_motion") or actor.get("local_input_enabled") != false:
		return ERR_INVALID_PARAMETER
	if _bodies.has(peer_id) or _bodies.values().has(actor): return ERR_ALREADY_IN_USE
	_bodies[peer_id]=actor
	_axes[peer_id]=Vector2.ZERO
	return OK

func unregister_body(peer_id: int) -> Error:
	if not _authority(): return ERR_UNAUTHORIZED
	if not _bodies.has(peer_id): return ERR_DOES_NOT_EXIST
	_bodies.erase(peer_id); _axes.erase(peer_id)
	return OK

func clear_input_for(peer_id: int) -> Error:
	# A checkpoint/reset owner can clear remembered axes before skipping simulation for the reset tick.
	if not _authority(): return ERR_UNAUTHORIZED
	if not _bodies.has(peer_id): return ERR_DOES_NOT_EXIST
	_axes[peer_id]=Vector2.ZERO
	return OK

func axes_for(peer_id: int) -> Vector2:
	return _axes.get(peer_id, Vector2.ZERO)

func send_local_axes(axes: Vector2) -> Error:
	if _authority() or not multiplayer.has_multiplayer_peer() or multiplayer.multiplayer_peer.get_connection_status()!=MultiplayerPeer.CONNECTION_CONNECTED:
		return ERR_UNAVAILABLE
	if not axes.is_finite(): return ERR_INVALID_PARAMETER
	_receive_axes.rpc_id(1,axes.limit_length(1.0))
	return OK

@rpc("any_peer","call_remote","reliable")
func _receive_axes(axes: Vector2) -> void:
	if not _authority() or not axes.is_finite(): return
	var id:=multiplayer.get_remote_sender_id()
	if id<=1 or not _bodies.has(id) or not multiplayer.get_peers().has(id): return
	_axes[id] = axes.limit_length(1.0)
	intent_observed.emit(id,_axes[id])

func step_authority(delta: float) -> void:
	if not _authority(): return
	for id in _bodies:
		_bodies[id].step_motion(delta,_axes[id])

func current_positions() -> Dictionary:
	var positions: Dictionary = {}
	for id in _bodies:
		positions[id]=_bodies[id].global_position
	return positions

func publish_positions() -> int:
	if not _authority() or _bodies.is_empty(): return 0
	_frame += 1
	var positions:=current_positions()
	for id in _bodies:
		if multiplayer.get_peers().has(id): _receive_positions.rpc_id(id,_frame,positions)
	return _frame

@rpc("authority","call_remote","reliable")
func _receive_positions(frame: int, positions: Dictionary) -> void:
	if multiplayer.is_server() or multiplayer.get_remote_sender_id()!=1 or frame <= _last_received: return
	_last_received=frame
	poses_observed.emit(frame,positions)

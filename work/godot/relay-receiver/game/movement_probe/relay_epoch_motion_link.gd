extends Node
## G24: G16-compatible, server-owned two-seat movement for the composed pilot.
## One result→checkpoint fence, not a game-mode or rematch implementation.
## Use the same node path on authority and both client processes.

signal intent_observed(peer_id: int, axes: Vector2)
signal poses_observed(frame: int, positions: Dictionary)
signal stale_intent_discarded(peer_id: int, submitted_epoch: int, current_epoch: int)
signal reset_applied(report: Dictionary)
signal reset_observed(report: Dictionary)
signal reset_confirmed(report: Dictionary)
signal reset_fault(reason: String)

const CHECKPOINT := preload("res://player/relay_checkpoint.gd")
const SERVER_ID := 1
const CHECKPOINT_EPSILON_M := 0.002

var _bodies: Dictionary = {}
var _initial_feet: Dictionary = {}
var _axes: Dictionary = {}
var _epochs: Dictionary = {}
var _last_sequence: Dictionary = {}
var _next_epoch := 0
var _frame := 0
var _last_received := 0
var _client_positions: Dictionary = {}
var _local_epoch := 0
var _local_sequence := 0
var _last_client_reset_id := 0
var _client_reset: Dictionary = {}
var _client_acknowledged := false
var _queued_round := 0
var _reset_id := 0
var _last_reset_round := 0
var _post_reset_hold := false
var _awaiting_reset: Dictionary = {}
var _receipt_ids: Array[int] = []


func _authority() -> bool:
	return is_inside_tree() and multiplayer.has_multiplayer_peer() and multiplayer.is_server() and multiplayer.get_unique_id() == SERVER_ID and is_multiplayer_authority()


func _client_connected() -> bool:
	return is_inside_tree() and multiplayer.has_multiplayer_peer() and not multiplayer.is_server() and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED


func _from_authority() -> bool:
	return _client_connected() and multiplayer.get_remote_sender_id() == SERVER_ID


func _new_epoch() -> int:
	_next_epoch += 1
	return _next_epoch


func _connected_seat(peer_id: int) -> bool:
	return peer_id > SERVER_ID and multiplayer.get_peers().has(peer_id)


func _valid_player(actor: CharacterBody3D) -> bool:
	return is_instance_valid(actor) and actor.is_inside_tree() and actor.get_tree() == get_tree() and not actor.is_queued_for_deletion() and actor.get_multiplayer_authority() == SERVER_ID and actor.has_method("step_motion") and actor.get("local_input_enabled") == false and actor.get_node_or_null("Head") is Node3D


func register_body(peer_id: int, actor: CharacterBody3D) -> Error:
	if not _authority():
		return ERR_UNAUTHORIZED
	if not _connected_seat(peer_id) or not _valid_player(actor) or not CHECKPOINT._valid_marker(actor.global_transform):
		return ERR_INVALID_PARAMETER
	if _bodies.has(peer_id) or _bodies.values().has(actor):
		return ERR_ALREADY_IN_USE
	if _bodies.size() >= 2 or _post_reset_hold or _queued_round != 0:
		return ERR_UNAVAILABLE
	_bodies[peer_id] = actor
	_initial_feet[peer_id] = actor.global_transform
	_axes[peer_id] = Vector2.ZERO
	_epochs[peer_id] = _new_epoch()
	_last_sequence[peer_id] = 0
	var sent := rpc_id(peer_id, &"_receive_initial_epoch", _epochs[peer_id])
	if sent != OK:
		unregister_body(peer_id)
	return sent


func unregister_body(peer_id: int) -> Error:
	if not _authority():
		return ERR_UNAUTHORIZED
	if not _bodies.has(peer_id):
		return ERR_DOES_NOT_EXIST
	var interrupted := _queued_round != 0 or not _awaiting_reset.is_empty()
	_bodies.erase(peer_id)
	_initial_feet.erase(peer_id)
	_axes.erase(peer_id)
	_epochs.erase(peer_id)
	_last_sequence.erase(peer_id)
	if interrupted:
		_reset_failed("participant left before checkpoint receipt")
	if _bodies.is_empty():
		_post_reset_hold = false
	return OK


func clear_input_for(peer_id: int) -> Error:
	if not _authority():
		return ERR_UNAUTHORIZED
	if not _bodies.has(peer_id):
		return ERR_DOES_NOT_EXIST
	_axes[peer_id] = Vector2.ZERO
	return OK


func axes_for(peer_id: int) -> Vector2:
	return _axes.get(peer_id, Vector2.ZERO)


func has_local_input_epoch() -> bool:
	return _local_epoch > 0


## Capture the epoch at input sampling, not at eventual packet dispatch.
func capture_local_intent(axes: Vector2) -> Dictionary:
	if not _client_connected() or _local_epoch <= 0 or not axes.is_finite():
		return {}
	_local_sequence += 1
	return {"epoch": _local_epoch, "sequence": _local_sequence, "axes": axes.limit_length(1.0)}


## Suitable for a delayed input producer as well as immediate G21 intent.
## The authority validates the originating seat, epoch and ordering.
func send_captured_intent(sample: Dictionary) -> Error:
	if not _client_connected():
		return ERR_UNAVAILABLE
	if typeof(sample.get("epoch")) != TYPE_INT or typeof(sample.get("sequence")) != TYPE_INT or typeof(sample.get("axes")) != TYPE_VECTOR2:
		return ERR_INVALID_PARAMETER
	var epoch: int = sample.epoch
	var sequence: int = sample.sequence
	var axes: Vector2 = sample.axes
	if epoch < 1 or epoch > _local_epoch or sequence < 1 or not axes.is_finite():
		return ERR_INVALID_PARAMETER
	return rpc_id(SERVER_ID, &"_receive_epoch_axes", epoch, sequence, axes.limit_length(1.0))


func send_local_axes(axes: Vector2) -> Error:
	if not _client_connected() or _local_epoch <= 0:
		return ERR_UNAVAILABLE
	if not axes.is_finite():
		return ERR_INVALID_PARAMETER
	return send_captured_intent(capture_local_intent(axes))


@rpc("authority", "call_remote", "reliable")
func _receive_initial_epoch(epoch: int) -> void:
	if not _from_authority() or epoch <= _local_epoch:
		return
	_local_epoch = epoch
	_local_sequence = 0


@rpc("any_peer", "call_remote", "reliable")
func _receive_epoch_axes(epoch: int, sequence: int, axes: Vector2) -> void:
	if not _authority() or epoch < 1 or sequence < 1 or not axes.is_finite():
		return
	var peer_id := multiplayer.get_remote_sender_id()
	if not _connected_seat(peer_id) or not _bodies.has(peer_id):
		return
	var current: int = _epochs[peer_id]
	if epoch != current:
		if epoch < current:
			stale_intent_discarded.emit(peer_id, epoch, current)
		return
	if _queued_round != 0 or _post_reset_hold or sequence <= _last_sequence[peer_id]:
		return
	_last_sequence[peer_id] = sequence
	_axes[peer_id] = axes.limit_length(1.0)
	intent_observed.emit(peer_id, _axes[peer_id])


## This is not an RPC. Call only after the host has authenticated both result
## receipts and checked the original spawn markers are available. The next
## owned physics tick will checkpoint both seats instead of moving either one.
func queue_round_checkpoint(round_id: int) -> Error:
	if not _authority():
		return ERR_UNAUTHORIZED
	if round_id <= _last_reset_round or _queued_round != 0 or _post_reset_hold or _bodies.size() != 2:
		return ERR_UNAVAILABLE
	for peer_id: int in _bodies:
		if not _connected_seat(peer_id) or not _valid_player(_bodies[peer_id]) or not CHECKPOINT._valid_marker(_initial_feet[peer_id]):
			return ERR_INVALID_DATA
	_queued_round = round_id
	return OK


func step_authority(delta: float) -> void:
	if not _authority():
		return
	if _queued_round != 0:
		if not Engine.is_in_physics_frame():
			_reset_failed("checkpoint must run in the authoritative physics tick")
			return
		_apply_round_checkpoint()
		return
	if _post_reset_hold:
		return
	for peer_id: int in _bodies:
		_bodies[peer_id].step_motion(delta, _axes[peer_id])


func _apply_round_checkpoint() -> void:
	var round_id := _queued_round
	_queued_round = 0
	_post_reset_hold = true
	_last_reset_round = round_id
	var ids: Array[int] = []
	ids.assign(_bodies.keys())
	ids.sort()
	if ids.size() != 2:
		_reset_failed("two registered seats required at checkpoint")
		return
	for peer_id: int in ids:
		if not _connected_seat(peer_id) or not _valid_player(_bodies[peer_id]) or not CHECKPOINT._valid_marker(_initial_feet[peer_id]):
			_reset_failed("checkpoint seat disappeared or marker was invalid")
			return
	var prior_epochs := _epochs.duplicate()
	for peer_id: int in ids:
		var actor: CharacterBody3D = _bodies[peer_id]
		var marker: Transform3D = _initial_feet[peer_id]
		if not CHECKPOINT.apply(actor, marker) or actor.global_position.distance_to(marker.origin) > CHECKPOINT_EPSILON_M or not actor.velocity.is_zero_approx():
			_reset_failed("checkpoint did not settle at the authored marker")
			return
		clear_input_for(peer_id)
		_epochs[peer_id] = _new_epoch()
		_last_sequence[peer_id] = 0
	var reset_frame := publish_positions()
	_reset_id += 1
	_receipt_ids.clear()
	_awaiting_reset = {
		"round_id": round_id, "reset_id": _reset_id, "frame": reset_frame,
		"ids": ids.duplicate(), "poses": current_positions(), "previous_epochs": prior_epochs,
		"epochs": _epochs.duplicate(), "normal_movement_steps": 0,
	}
	for peer_id: int in ids:
		var status := rpc_id(peer_id, &"_receive_checkpoint_notice", round_id, _reset_id, reset_frame, ids, _epochs[peer_id])
		if status != OK:
			_reset_failed("could not send checkpoint to both seats")
			return
	reset_applied.emit(_awaiting_reset.duplicate(true))


func _reset_failed(reason: String) -> void:
	_queued_round = 0
	_awaiting_reset.clear()
	_receipt_ids.clear()
	_post_reset_hold = true
	reset_fault.emit(reason)


func current_positions() -> Dictionary:
	var positions: Dictionary = {}
	for peer_id: int in _bodies:
		positions[peer_id] = _bodies[peer_id].global_position
	return positions


func publish_positions() -> int:
	if not _authority() or _bodies.is_empty():
		return 0
	_frame += 1
	var positions := current_positions()
	for peer_id: int in _bodies:
		if _connected_seat(peer_id):
			_receive_positions.rpc_id(peer_id, _frame, positions)
	return _frame


@rpc("authority", "call_remote", "reliable")
func _receive_positions(frame: int, positions: Dictionary) -> void:
	if not _from_authority() or frame <= _last_received:
		return
	_last_received = frame
	_client_positions = positions.duplicate()
	poses_observed.emit(frame, positions.duplicate())


@rpc("authority", "call_remote", "reliable")
func _receive_checkpoint_notice(round_id: int, reset_id: int, frame: int, ids: Array[int], epoch: int) -> void:
	if not _from_authority() or reset_id <= _last_client_reset_id:
		return
	if round_id <= 0 or frame != _last_received or ids.size() != 2 or ids[0] == ids[1] or not ids.has(multiplayer.get_unique_id()) or not _client_positions.has_all(ids) or _client_positions.size() != 2 or epoch <= _local_epoch:
		reset_fault.emit("checkpoint notice lacked matching owner, epoch or pose frame")
		return
	var prior := _local_epoch
	_local_epoch = epoch
	_local_sequence = 0
	_last_client_reset_id = reset_id
	_client_acknowledged = false
	_client_reset = {"round_id": round_id, "reset_id": reset_id, "frame": frame,
		"ids": ids.duplicate(), "poses": _client_positions.duplicate(),
		"local_epoch": epoch, "previous_local_epoch": prior}
	reset_observed.emit(_client_reset.duplicate(true))


## Client passes actual visible anchor positions, not the received packet
## dictionary. The G21+G23 host must clear held controls before calling.
func acknowledge_checkpoint(round_id: int, reset_id: int, observed_replica_positions: Dictionary) -> Error:
	if not _client_connected() or _client_acknowledged or _client_reset.is_empty():
		return ERR_UNAVAILABLE
	if _client_reset.round_id != round_id or _client_reset.reset_id != reset_id or not _same_positions(observed_replica_positions, _client_reset.poses):
		return ERR_INVALID_DATA
	var sent := rpc_id(SERVER_ID, &"_receive_checkpoint_receipt", round_id, reset_id, _client_reset.frame, _local_epoch, observed_replica_positions)
	if sent == OK:
		_client_acknowledged = true
	return sent


func _same_positions(observed: Dictionary, expected: Dictionary) -> bool:
	if observed.size() != 2 or expected.size() != 2 or not observed.has_all(expected.keys()):
		return false
	for id: int in expected:
		var candidate: Variant = observed[id]
		var nominal: Variant = expected[id]
		if not candidate is Vector3 or not nominal is Vector3 or not candidate.is_finite() or candidate.distance_to(nominal) > CHECKPOINT_EPSILON_M:
			return false
	return true


@rpc("any_peer", "call_remote", "reliable")
func _receive_checkpoint_receipt(round_id: int, reset_id: int, frame: int, epoch: int, observed_replica_positions: Dictionary) -> void:
	if not _authority() or _awaiting_reset.is_empty():
		return
	var peer_id := multiplayer.get_remote_sender_id()
	if not _connected_seat(peer_id) or not _bodies.has(peer_id) or _receipt_ids.has(peer_id):
		return
	if round_id != _awaiting_reset.round_id or reset_id != _awaiting_reset.reset_id or frame != _awaiting_reset.frame or epoch != _epochs[peer_id] or not _same_positions(observed_replica_positions, _awaiting_reset.poses):
		return
	_receipt_ids.append(peer_id)
	if _receipt_ids.size() == 2:
		_receipt_ids.sort()
		var report := _awaiting_reset.duplicate(true)
		report["receipt_ids"] = _receipt_ids.duplicate()
		_awaiting_reset.clear()
		reset_confirmed.emit(report)

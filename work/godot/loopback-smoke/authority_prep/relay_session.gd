extends Node
## Server-owned two-participant Relay round. New node = new round. No RPCs on this state owner.
signal player_spawned(peer_id: int, slot: int, spawn: Transform3D)
signal player_removed(peer_id: int)
signal round_started()
signal round_finished(reason: String)

enum Phase { UNCONFIGURED, WAITING, ACTIVE, ENDED }
var _phase: Phase = Phase.UNCONFIGURED
var _spawns: Array[Transform3D] = []
var _pending: Array[int] = []
# ID=>slot is assigned once at start, immutable until terminal end.
var _slots_by_peer: Dictionary = {}
var _last_reason := ""


func _server_owns() -> bool:
	return is_inside_tree() and multiplayer.has_multiplayer_peer() and multiplayer.is_server() and multiplayer.get_unique_id() == 1 and get_multiplayer_authority() == 1


func configure(spawns: Array[Transform3D]) -> Error:
	if not _server_owns():
		return ERR_UNAUTHORIZED
	if _phase != Phase.UNCONFIGURED:
		return ERR_ALREADY_IN_USE
	if spawns.size() != 2 or not spawns[0].is_finite() or not spawns[1].is_finite() or spawns[0].origin.is_equal_approx(spawns[1].origin):
		return ERR_INVALID_PARAMETER
	_spawns.assign(spawns)
	_phase = Phase.WAITING
	return OK


func mark_peer_ready(peer_id: int) -> Error:
	if not _server_owns():
		return ERR_UNAUTHORIZED
	if peer_id <= 1:
		return ERR_INVALID_PARAMETER
	if _pending.has(peer_id) or _slots_by_peer.has(peer_id):
		return ERR_ALREADY_IN_USE
	if _phase != Phase.WAITING:
		return ERR_UNAVAILABLE
	_pending.append(peer_id)
	if _pending.size() < 2:
		return OK
	# Sorting the two accepted IDs makes assignment independent of message arrival order.
	_pending.sort()
	for i in range(_pending.size()):
		_slots_by_peer[_pending[i]] = i
	_pending.clear()
	_phase = Phase.ACTIVE
	for id in _slots_by_peer.keys():
		player_spawned.emit(int(id), int(_slots_by_peer[id]), _spawns[_slots_by_peer[id]])
	round_started.emit()
	return OK


func remove_peer(peer_id: int) -> Error:
	if not _server_owns():
		return ERR_UNAUTHORIZED
	if _phase == Phase.WAITING and _pending.has(peer_id):
		_pending.erase(peer_id)
		return OK
	if _phase == Phase.ACTIVE and _slots_by_peer.has(peer_id):
		# The pilot is two-player: losing a participant ends the round; no ghost/rejoin.
		return end_round("participant left")
	return ERR_DOES_NOT_EXIST


func end_round(reason: String = "completed") -> Error:
	if not _server_owns():
		return ERR_UNAUTHORIZED
	if _phase != Phase.ACTIVE:
		return ERR_UNAVAILABLE
	var departing := _slots_by_peer.keys()
	_slots_by_peer.clear()
	_pending.clear()
	_phase = Phase.ENDED
	_last_reason = reason
	for id in departing:
		player_removed.emit(int(id))
	round_finished.emit(reason)
	return OK


func snapshot() -> Dictionary:
	var seats: Array[Dictionary] = []
	for id in _slots_by_peer.keys():
		var slot: int = _slots_by_peer[id]
		seats.append({"peer_id": int(id), "slot": slot, "spawn": _spawns[slot]})
	return {"phase": Phase.keys()[_phase], "ready": _pending.duplicate(), "seats": seats, "reason": _last_reason}

extends Node
## Detached bridge from the host's G38 lobby ledger to one existing G08 round.
## Opens only a full two-seat roster on the receiving scene's authored markers.
## No RPC, client identity/acquisition, admission, reconnect or score ownership.

signal actor_allocated(peer_id: int, team: int, slot: int, actor: CharacterBody3D)
signal actor_released(peer_id: int, team: int, slot: int)

const LEDGER := preload("res://lobby/admission_ledger.gd")
const SESSION := preload("res://authority_prep/relay_session.gd")
const PLAYER := preload("res://player/relay_player.tscn")
const SERVER_ID := 1

@export var allow_offline_fixture := false
var _ledger: RefCounted
var _session: Node
var _revision := -1
var _frozen: Dictionary = {}
var _ready_ids: Dictionary = {}
var _bodies: Dictionary = {}
var _waiting_invalidated := false


func _owns_round() -> bool:
	if not is_inside_tree() or not multiplayer.has_multiplayer_peer() or not multiplayer.is_server() or multiplayer.get_unique_id() != SERVER_ID or not is_multiplayer_authority():
		return false
	var transport := multiplayer.multiplayer_peer
	if transport is OfflineMultiplayerPeer:
		return allow_offline_fixture
	return transport.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED


func _peer_is_present(peer_id: int) -> bool:
	return peer_id > SERVER_ID and ((allow_offline_fixture and multiplayer.multiplayer_peer is OfflineMultiplayerPeer) or multiplayer.get_peers().has(peer_id))


## Called by the authority with its own immutable readback of the G38 revision.
## Team-to-side is the existing Relay policy: Team 1 right; Team 2 left.
## The G08 slot remains keyed by numeric peer order, not by physical/team side.
func bind_accepted_pair(ledger: RefCounted, revision: int, start_left: Marker3D, start_right: Marker3D) -> Error:
	if not _owns_round():
		return ERR_UNAUTHORIZED
	if is_instance_valid(_session):
		return ERR_ALREADY_IN_USE
	if not is_instance_valid(ledger) or ledger.get_script() != LEDGER:
		return ERR_INVALID_PARAMETER
	if not _valid_markers(start_left,start_right):
		return ERR_INVALID_PARAMETER
	var roster: Dictionary = ledger.snapshot()
	if roster.get("revision") != revision or roster.seats.size() != 2 or roster.teams != [1, 1]:
		return ERR_UNAVAILABLE

	var rows: Array[Dictionary] = []
	rows.assign(roster.seats)
	rows.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return int(a.peer_id) < int(b.peer_id))
	var slots: Dictionary = {}
	var spawns: Array[Transform3D] = []
	for i in range(rows.size()):
		var row: Dictionary = rows[i]
		var peer_id := int(row.peer_id)
		var team := int(row.team)
		if not _peer_is_present(peer_id) or slots.has(peer_id) or team not in [1, 2]:
			return ERR_INVALID_DATA
		var feet := start_right.global_transform if team == 1 else start_left.global_transform
		spawns.append(feet)
		slots[peer_id] = {"team": team, "slot": i, "spawn": feet}

	var session := SESSION.new()
	session.name = "G08Session"
	add_child(session)
	var configured: Error = session.configure(spawns)
	if configured != OK:
		remove_child(session)
		session.queue_free()
		return configured
	_ledger = ledger
	_session = session
	_revision = revision
	_frozen = slots
	session.player_spawned.connect(_on_spawned)
	session.player_removed.connect(_on_removed)
	return OK


func _valid_markers(start_left: Marker3D, start_right: Marker3D) -> bool:
	if not is_instance_valid(start_left) or not is_instance_valid(start_right):
		return false
	if not start_left.is_inside_tree() or not start_right.is_inside_tree() or start_left.get_tree() != get_tree() or start_right.get_tree() != get_tree():
		return false
	if start_left.name != &"StartLeft" or start_right.name != &"StartRight" or start_left.get_parent() != start_right.get_parent():
		return false
	if not start_left.global_transform.is_finite() or not start_right.global_transform.is_finite():
		return false
	return not start_left.global_position.is_equal_approx(start_right.global_position)


## The ready sender ID is supplied by the owning server, never a claimed team,
## slot, or transform from a client. At most one accepted ready per reserved ID.
func present_accepted_peer(peer_id: int, revision: int) -> Error:
	if not _owns_round():
		return ERR_UNAUTHORIZED
	if _session == null:
		return ERR_UNCONFIGURED
	if _waiting_invalidated or revision != _revision or _ledger.snapshot().revision != _revision:
		return ERR_UNAVAILABLE
	if not _frozen.has(peer_id) or not _ledger.contains(peer_id) or not _peer_is_present(peer_id):
		return ERR_DOES_NOT_EXIST
	if _ready_ids.has(peer_id):
		return ERR_ALREADY_IN_USE

	# The second valid ready can synchronously emit both G08 spawn signals.
	_ready_ids[peer_id] = true
	var result: Error = _session.mark_peer_ready(peer_id)
	if result != OK:
		_ready_ids.erase(peer_id)
	return result


## External owner releases its normal lobby seat first; this observes, never
## changes, the G38 ledger. An active two-player departure ends the G08 round.
## A waiting revision cannot be salvaged by swapping in another accepted ID.
func release_departure(peer_id: int) -> Error:
	if not _owns_round():
		return ERR_UNAUTHORIZED
	if _session == null:
		return ERR_UNCONFIGURED
	if not _frozen.has(peer_id):
		return ERR_DOES_NOT_EXIST
	if _ledger.contains(peer_id):
		return ERR_UNAVAILABLE
	match _session.snapshot().phase:
		"ACTIVE":
			return _session.remove_peer(peer_id)
		"WAITING":
			if _waiting_invalidated:
				return ERR_UNAVAILABLE
			_waiting_invalidated = true
			for ready_id: int in _ready_ids:
				_session.remove_peer(ready_id)
			_ready_ids.clear()
			return OK
		_:
			return ERR_UNAVAILABLE


func actor_for_peer(peer_id: int) -> CharacterBody3D:
	return _bodies.get(peer_id) as CharacterBody3D if _owns_round() else null


func snapshot() -> Dictionary:
	if not _owns_round() or _session == null:
		return {}
	var round_state: Dictionary = _session.snapshot()
	var participants: Array[Dictionary] = []
	for seat: Dictionary in round_state.seats:
		var id := int(seat.peer_id)
		participants.append({"peer_id": id, "team": _frozen[id].team, "slot": seat.slot, "spawn": seat.spawn})
	return {"lobby_revision": _revision, "phase": "STALE" if _waiting_invalidated else round_state.phase,
		"ready": round_state.ready, "participants": participants, "actor_count": _bodies.size(),
		"terminal_reason": round_state.reason}


func _on_spawned(peer_id: int, slot: int, at: Transform3D) -> void:
	if not _owns_round() or not _ready_ids.has(peer_id) or not _frozen.has(peer_id) or _bodies.has(peer_id) or _frozen[peer_id].slot != slot or _frozen[peer_id].spawn != at:
		push_error("G41 session violated frozen seat identity")
		return
	var actor := PLAYER.instantiate() as CharacterBody3D
	actor.name = "Peer_%d" % peer_id
	actor.set("local_input_enabled", false)
	add_child(actor)
	actor.global_transform = at
	_bodies[peer_id] = actor
	actor_allocated.emit(peer_id, int(_frozen[peer_id].team), slot, actor)


func _on_removed(peer_id: int) -> void:
	if not _owns_round() or not _bodies.has(peer_id):
		push_error("G41 session released an unowned actor")
		return
	var actor: CharacterBody3D = _bodies[peer_id]
	_bodies.erase(peer_id)
	remove_child(actor)
	actor.queue_free()
	actor_released.emit(peer_id, int(_frozen[peer_id].team), int(_frozen[peer_id].slot))


## The receiving authority binds G19 before presenting the two ready seats.
## Neither accessor is exposed by the network read wire.
func session_for_authority() -> Node:
	return _session if _owns_round() else null


func teams_by_authority_slot() -> PackedInt32Array:
	var teams := PackedInt32Array()
	if not _owns_round() or _frozen.size() != 2:
		return teams
	teams.resize(2)
	for seat: Dictionary in _frozen.values():
		teams[seat.slot] = seat.team
	return teams

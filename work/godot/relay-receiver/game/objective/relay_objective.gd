extends Node3D
## Provisional, single-zone pilot scoring. Run only on the simulation authority.
## Nothing in this object is an RPC. Only authority code may assemble occupants
## from live, team-assigned bodies owned by the server, never from client positions.
signal capture_awarded(round_id: int, server_tick: int, team: int)

const MAX_PLAYERS := 20
const SERVER_ID := 1

@export var center_marker_path: NodePath
@export var half_extent_m := Vector3(0.65, 0.25, 0.55)
@export_range(1, 600, 1) var exclusive_hold_ticks := 60
## Test-only; leave off when mounting alongside the runtime server/clients.
@export var allow_offline_diagnostic := false

var _round_id := 0
var _tick := -1
var _team := 0
var _hold := 0
var _winner := 0
var _occupancy := Vector2i.ZERO
var _phase := "idle"
var _world_to_zone := Transform3D.IDENTITY
var _extent_m := Vector3.ZERO
var _goal_ticks := 0


func _can_mutate() -> bool:
	if not is_inside_tree() or not multiplayer.is_server() or not is_multiplayer_authority():
		return false
	var transport := multiplayer.multiplayer_peer
	if transport == null or transport is OfflineMultiplayerPeer:
		return allow_offline_diagnostic
	return transport.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED


## The authority calls this only after round selection. The sampled zone is
## frozen for the round: do not silently move its marker under live occupants.
func begin_round(round_id: int, previous_server_tick: int) -> bool:
	if not _can_mutate() or round_id <= _round_id or previous_server_tick < _tick or _phase == "open":
		return false
	var center := get_node_or_null(center_marker_path) as Marker3D
	if center == null or not center.global_transform.is_finite() or absf(center.global_basis.determinant()) < 0.000001:
		return false
	if not half_extent_m.is_finite() or minf(half_extent_m.x, minf(half_extent_m.y, half_extent_m.z)) <= 0.0:
		return false
	if exclusive_hold_ticks <= 0 or exclusive_hold_ticks > 600:
		return false
	_world_to_zone = center.global_transform.affine_inverse()
	_extent_m = half_extent_m
	_goal_ticks = exclusive_hold_ticks
	_round_id = round_id
	_tick = previous_server_tick
	_team = 0
	_hold = 0
	_winner = 0
	_occupancy = Vector2i.ZERO
	_phase = "open"
	return true


## A complete per-tick roster supplied by authority: [{"peer_id": int, "team":
## 1|2, "body": CharacterBody3D}, ...]. Spectators and inactive/disconnected
## bodies must be filtered by caller. Body origins are soles. Normalize both
## entrants at once; iteration order cannot award capture on a contested tick.
## Rejected samples never advance the clock or partially mutate round state.
func sample_tick(server_tick: int, live_roster: Array) -> Dictionary:
	if not _can_mutate():
		return {"applied": false, "reason": "not_authority"}
	if _phase != "open":
		return {"applied": false, "reason": "no_open_round"}
	if server_tick != _tick + 1:
		return {"applied": false, "reason": "nonconsecutive_tick"}
	if live_roster.size() > MAX_PLAYERS:
		return {"applied": false, "reason": "over_capacity"}
	var checked_ids: Dictionary = {}
	var checked_bodies: Dictionary = {}
	var occupancy := Vector2i.ZERO
	var transport := multiplayer.multiplayer_peer
	var networked := transport != null and not transport is OfflineMultiplayerPeer
	var active_peers := multiplayer.get_peers() if networked else PackedInt32Array()
	for input_row in live_roster:
		if not input_row is Dictionary or input_row.size() != 3:
			return {"applied": false, "reason": "invalid_roster"}
		var row: Dictionary = input_row
		var raw_peer: Variant = row.get("peer_id")
		var raw_team: Variant = row.get("team")
		var raw_body: Variant = row.get("body")
		if typeof(raw_peer) != TYPE_INT or typeof(raw_team) != TYPE_INT:
			return {"applied": false, "reason": "invalid_roster"}
		var peer_id := int(raw_peer)
		var team := int(raw_team)
		if peer_id <= SERVER_ID or (networked and not active_peers.has(peer_id)) or team < 1 or team > 2:
			return {"applied": false, "reason": "invalid_roster"}
		if typeof(raw_body) != TYPE_OBJECT or not is_instance_valid(raw_body) or not raw_body is CharacterBody3D:
			return {"applied": false, "reason": "invalid_roster"}
		var body := raw_body as CharacterBody3D
		if not body.is_inside_tree() or body.is_queued_for_deletion() or body.get_world_3d() != get_world_3d():
			return {"applied": false, "reason": "invalid_roster"}
		if body.get_multiplayer_authority() != SERVER_ID or not body.global_position.is_finite():
			return {"applied": false, "reason": "invalid_roster"}
		var body_id := body.get_instance_id()
		if checked_ids.has(peer_id) or checked_bodies.has(body_id):
			return {"applied": false, "reason": "duplicate_occupant"}
		checked_ids[peer_id] = true
		checked_bodies[body_id] = true
		var relative := (_world_to_zone * body.global_position).abs()
		if relative.x <= _extent_m.x and relative.y <= _extent_m.y and relative.z <= _extent_m.z:
			if team == 1:
				occupancy.x += 1
			else:
				occupancy.y += 1
	_tick = server_tick
	_occupancy = occupancy
	var awarded := false
	if occupancy == Vector2i.ZERO:
		_team = 0
		_hold = 0
	elif occupancy.x > 0 and occupancy.y > 0:
		pass # Contest pauses the current hold; neither team advances this tick.
	else:
		var sole_team := 1 if occupancy.x > 0 else 2
		_hold = _hold + 1 if sole_team == _team else 1
		_team = sole_team
		if _hold >= _goal_ticks:
			_winner = sole_team
			_phase = "captured"
			awarded = true
	var result := snapshot()
	result["applied"] = true
	if awarded:
		capture_awarded.emit(_round_id, _tick, _winner)
	return result


func snapshot() -> Dictionary:
	return {
		"round_id": _round_id, "server_tick": _tick, "phase": _phase,
		"team1_in_zone": _occupancy.x, "team2_in_zone": _occupancy.y,
		"holding_team": _team, "hold_ticks": _hold, "winner": _winner,
	}

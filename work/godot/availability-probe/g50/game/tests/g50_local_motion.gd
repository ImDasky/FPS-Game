extends "res://movement_probe/relay_epoch_motion_link.gd"
## Test-only input shim: actual G24 owner tables, epoch allocator, removal, axes
## and motion step. There are deliberately no sockets or network-accepted samples.

func _local_authority() -> bool:
	return _authority() and multiplayer.multiplayer_peer is OfflineMultiplayerPeer


func register_fixture_body(peer_id: int, actor: CharacterBody3D) -> bool:
	if not _local_authority() or peer_id<=SERVER_ID or _bodies.has(peer_id) or _bodies.size()>=2 or not _valid_player(actor) or not CHECKPOINT._valid_marker(actor.global_transform):
		return false
	# Same owned data as G24.register_body, with no network epoch grant.
	_bodies[peer_id]=actor
	_initial_feet[peer_id]=actor.global_transform
	_axes[peer_id]=Vector2.ZERO
	_epochs[peer_id]=_new_epoch()
	_last_sequence[peer_id]=0
	return true


func fixture_epoch(peer_id: int) -> int:
	return _epochs.get(peer_id,0)


func fixture_sequence(peer_id: int) -> int:
	return _last_sequence.get(peer_id,0)


func accept_fixture_sample(peer_id:int, epoch:int, sequence:int, axes:Vector2) -> String:
	if not _local_authority() or peer_id<=SERVER_ID or sequence<1 or epoch<1 or not axes.is_finite():
		return "invalid"
	if not _bodies.has(peer_id):
		return "unavailable"
	if _epochs[peer_id]!=epoch:
		return "stale_epoch"
	if sequence<=_last_sequence[peer_id]:
		return "stale_sequence"
	_last_sequence[peer_id]=sequence
	_axes[peer_id]=axes.limit_length(1.0)
	return "accepted"

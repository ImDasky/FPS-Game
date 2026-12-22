extends "res://authority/relay_objective_wire.gd"
## Retain G23's monotonic receive/authority frame fence across a fresh scorer.
## Only the ended authority owner may detach. Clients don't rebind this shared read-only wire.
func release_ended_authority(owner: Node) -> Error:
	if not _is_server():return ERR_UNAUTHORIZED
	if _owner!=owner or not is_instance_valid(owner) or _last.is_empty() or _last.session_phase!="ended":return ERR_UNAVAILABLE
	_owner.frame_committed.disconnect(_on_authority_frame)
	_owner=null
	return OK

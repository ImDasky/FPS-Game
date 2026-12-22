extends Node
## Persistent, generation-scoped local round link. The old one-round wire is not mounted here.
signal round_opened(round_id: int)
signal state_observed(state: Dictionary)

var _owner: Node
var _round_id := 0

func bind_round(session: Node,round_id: int) -> Error:
	if not multiplayer.is_server() or get_multiplayer_authority()!=1:
		return ERR_UNAUTHORIZED
	if not is_instance_valid(session) or not session.is_inside_tree() or session.snapshot().phase!="WAITING" or round_id!=_round_id+1:
		return ERR_INVALID_PARAMETER
	if _owner!=null and _owner.snapshot().phase!="ENDED":
		return ERR_ALREADY_IN_USE
	if _owner==null:
		multiplayer.peer_disconnected.connect(_peer_left)
	_owner=session
	_round_id=round_id
	return OK

func publish_open() -> void:
	if not multiplayer.is_server() or _owner==null or _owner.snapshot().phase!="WAITING":return
	for remote in multiplayer.get_peers():
		_receive_round_open.rpc_id(remote,_round_id)
	round_opened.emit(_round_id)

func invite_connected_peer(peer:int) -> void:
	# The initial two clients join after round 1 is prepared. There is no active-round replacement.
	if multiplayer.is_server() and _owner!=null and _owner.snapshot().phase=="WAITING" and multiplayer.get_peers().has(peer):
		_receive_round_open.rpc_id(peer,_round_id)

func signal_client_ready() -> Error:
	if multiplayer.is_server() or _round_id<1 or not multiplayer.multiplayer_peer or multiplayer.multiplayer_peer.get_connection_status()!=MultiplayerPeer.CONNECTION_CONNECTED:
		return ERR_UNAVAILABLE
	return rpc_id(1,&"_receive_ready",_round_id)

@rpc("authority","call_remote","reliable")
func _receive_round_open(round_id:int) -> void:
	if multiplayer.is_server() or multiplayer.get_remote_sender_id()!=1 or round_id!=_round_id+1:return
	_round_id=round_id
	round_opened.emit(round_id)

@rpc("any_peer","call_remote","reliable")
func _receive_ready(round_id:int) -> void:
	if not multiplayer.is_server() or _owner==null or round_id!=_round_id:return
	var sender:=multiplayer.get_remote_sender_id()
	if sender<=1 or not multiplayer.get_peers().has(sender):return
	if _owner.mark_peer_ready(sender)==OK:publish()

func _peer_left(peer:int) -> void:
	if multiplayer.is_server() and _owner!=null and _owner.remove_peer(peer)==OK:publish()

func publish() -> void:
	if not multiplayer.is_server() or _owner==null:return
	var snapshot:Dictionary=_owner.snapshot()
	snapshot["round_id"]=_round_id
	for remote in multiplayer.get_peers():
		_receive_state.rpc_id(remote,snapshot)
	state_observed.emit(snapshot)

@rpc("authority","call_remote","reliable")
func _receive_state(state:Dictionary) -> void:
	if multiplayer.is_server() or multiplayer.get_remote_sender_id()!=1 or state.get("round_id",0)!=_round_id:return
	state_observed.emit(state)

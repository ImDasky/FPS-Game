extends Node
## Detached local candidate: actual game networking messages over ordinary loopback only.
const Ledger := preload("res://admission_ledger.gd")
const HOST := "127.0.0.1"
var role := ""
var server_port := 0
var local_port := 0
var capacity := 0
var race_at := -1
var _net := ENetMultiplayerPeer.new()
var _ledger: RefCounted
var _pending: Array[int]=[]
var _results: Dictionary={}
var _acknowledged: Dictionary={}
var _race_done := false
var _race_pending_tick := -1
var _connected := false
var _requested := false
var _reply_seen := false
var _expires := 0
var _exiting:=false
var _join_flag:=OS.get_environment("G38_JOIN_FLAG")
var _quit_flag:=OS.get_environment("G38_QUIT_FLAG")
var _server_stop_flag:=OS.get_environment("G38_SERVER_STOP")

func record(event: String, info: Dictionary = {}) -> void:
	var row:=info.duplicate(true)
	row["event"]=event;row["role"]=role;row["ms"]=Time.get_ticks_msec();row["physics_frame"]=Engine.get_physics_frames()
	print("G38 "+JSON.stringify(row))

func done(status:int,why:String) -> void:
	if _exiting:return
	_exiting=true
	record("exit",{"status":status,"reason":why})
	if _net.get_connection_status()!=MultiplayerPeer.CONNECTION_DISCONNECTED:
		multiplayer.multiplayer_peer=null
		_net.close()
	get_tree().quit(status)

func _ready() -> void:
	var args:Dictionary={}
	for raw in OS.get_cmdline_user_args():
		var kv:=raw.trim_prefix("--").split("=",true,1)
		if not raw.begins_with("--") or kv.size()!=2 or not kv[0] in ["role","port","bind-port","capacity","race-at"] or args.has(kv[0]):
			done(2,"invalid arguments");return
		args[kv[0]]=kv[1]
	role=str(args.get("role",""))
	server_port=int(str(args.get("port","0")))
	local_port=int(str(args.get("bind-port","0")))
	capacity=int(str(args.get("capacity","0")))
	race_at=int(str(args.get("race-at","-1")))
	if server_port<1024 or server_port>65535 or not role in ["authority","client"]:
		done(2,"expected private authority or client mode");return
	if role=="client" and (local_port<1024 or local_port>65535 or local_port==server_port or _join_flag.is_empty() or _quit_flag.is_empty()):
		done(2,"client requires explicit IPv4-loopback local bind and test readiness");return
	if role=="authority" and (capacity<2 or capacity>Ledger.MAX_PLAYERS or race_at<1 or race_at>=capacity or _server_stop_flag.is_empty()):
		done(2,"invalid fixture-only lobby budget");return
	_expires=Time.get_ticks_msec()+105000
	(multiplayer as SceneMultiplayer).server_relay=false
	_net.set_bind_ip(HOST)
	if role=="authority":
		_ledger=Ledger.new(capacity)
	multiplayer.connected_to_server.connect(_on_connected)
	multiplayer.connection_failed.connect(func():done(3,"ordinary connection failed"))
	multiplayer.server_disconnected.connect(func():done(3,"server closed before the client"))
	multiplayer.peer_disconnected.connect(_on_left)
	var error:=_net.create_server(server_port,capacity+1) if role=="authority" else _net.create_client(HOST,server_port,0,0,0,local_port)
	if error!=OK:
		done(3,"could not open private socket");return
	multiplayer.multiplayer_peer=_net
	record("bound",{"address":HOST,"port":server_port if role=="authority" else local_port,
		"build":"g38-admission-source","scene":scene_file_path,"engine":Engine.get_version_info()["string"]})
	if role=="authority":record("ready",{"authority_id":1,"ledger_capacity":capacity,"transport_capacity":capacity+1,"fixture_boundary":race_at})

func _on_connected() -> void:
	if role!="client":return
	_connected=true
	record("connected",{"id":multiplayer.get_unique_id()})

func _process(_delta:float) -> void:
	if _exiting:return
	if Time.get_ticks_msec()>_expires:
		done(4,"fixture time budget expired");return
	if role=="client":
		if _connected and not _requested and FileAccess.file_exists(_join_flag):
			_requested=true
			record("join_sent",{"id":multiplayer.get_unique_id()})
			_request_join.rpc_id(1)
		if _reply_seen and FileAccess.file_exists(_quit_flag):done(0,"ordinary client leave")
	elif role=="authority" and FileAccess.file_exists(_server_stop_flag):
		if _ledger.size()!=0 or not multiplayer.get_peers().is_empty() or not _pending.is_empty() or not _results.is_empty():
			done(5,"leftover active transport or roster");return
		done(0,"empty lobby reached")

@rpc("any_peer","call_remote","reliable")
func _request_join() -> void:
	if role!="authority":return
	var peer:=multiplayer.get_remote_sender_id()
	if peer<=1 or not multiplayer.get_peers().has(peer) or _pending.has(peer) or _results.has(peer):return
	_pending.append(peer)
	record("join_request",{"id":peer,"occupied_before":_ledger.size(),"queued_count":_pending.size()})

func _physics_process(_delta:float) -> void:
	if role!="authority" or _pending.is_empty() or _exiting:return
	# Test scheduling barrier only: ensure two independently received normal
	# joins on the test boundary are pending together, then drain in one owner tick.
	if not _race_done and _ledger.size()==race_at:
		if _race_pending_tick<0:_race_pending_tick=Time.get_ticks_msec()
		if _pending.size()!=2:
			if Time.get_ticks_msec()-_race_pending_tick>3000:done(5,"second normal challenger missed fixture window")
			return
		_race_done=true
		record("boundary_batch",{"pending":_pending.duplicate(),"before":_ledger.snapshot()})
	var queued:=_pending.duplicate()
	_pending.clear()
	for peer:int in queued:
		if not multiplayer.get_peers().has(peer):continue
		var outcome:Dictionary=_ledger.admit(peer)
		_results[peer]=outcome
		record("decision",{"id":peer,"result":outcome,"after":_ledger.snapshot()})
		_receive_join.rpc_id(peer,outcome)
		if outcome.accepted:_publish_roster()

@rpc("authority","call_remote","reliable")
func _receive_join(result:Dictionary) -> void:
	if role!="client" or multiplayer.get_remote_sender_id()!=1 or _reply_seen or not _requested:return
	_reply_seen=true
	record("reply",{"id":multiplayer.get_unique_id(),"result":result})
	_confirm_reply.rpc_id(1,result)

@rpc("any_peer","call_remote","reliable")
func _confirm_reply(result:Dictionary) -> void:
	if role!="authority":return
	var peer:=multiplayer.get_remote_sender_id()
	if not _results.has(peer) or _acknowledged.has(peer) or _results[peer]!=result:return
	_acknowledged[peer]=true
	record("reply_ack",{"id":peer,"accepted":result.accepted,"reason":result.reason})

func _publish_roster() -> void:
	var summary:Dictionary=_ledger.snapshot()
	record("roster",{"data":summary})
	for row:Dictionary in summary.seats:
		if multiplayer.get_peers().has(int(row.peer_id)):_receive_roster.rpc_id(int(row.peer_id),summary)

@rpc("authority","call_remote","reliable")
func _receive_roster(data:Dictionary) -> void:
	if role!="client" or multiplayer.get_remote_sender_id()!=1:return
	record("roster",{"id":multiplayer.get_unique_id(),"data":data})

func _on_left(peer:int) -> void:
	if role!="authority":return
	_pending.erase(peer)
	_results.erase(peer)
	_acknowledged.erase(peer)
	var dropped:bool=_ledger.leave(peer)
	record("disconnected",{"id":peer,"was_admitted":dropped,"after":_ledger.snapshot()})
	if dropped:_publish_roster()

extends Node3D
## Deliberately detached from the existing Relay receiver. Ordinary ENet pair checks only.
const Profile:=preload("res://compatibility_profile.gd")
const Session:=preload("res://authority_prep/relay_session.gd")
const Ledger:=preload("res://lobby/admission_ledger.gd")
const BodyScene:=preload("res://player/relay_player.tscn")
const HOST:="127.0.0.1"
var role := ""
var variant := ""
var _net := ENetMultiplayerPeer.new()
var _session:Node
var _lobby:RefCounted
var _checks:Dictionary={}
var _acknowledgements:Dictionary={}
var _actors:Dictionary={}
var _my_profile:Dictionary={}
var _connected:=false
var _sent_profile:=false
var _sent_ready:=false
var _done:=false
var _expires:=0
var _send_profile_flag:=OS.get_environment("G57_SEND_PROFILE")
var _ready_flag:=OS.get_environment("G57_READY")
var _leave_flag:=OS.get_environment("G57_LEAVE")
var _stop_flag:=OS.get_environment("G57_STOP")

func emit_row(event:String,data:Dictionary={}) -> void:
	var row:=data.duplicate(true)
	row["role"]=role;row["event"]=event;row["t"]=Time.get_ticks_msec()
	print("G57 "+JSON.stringify(row))

func quit_probe(code:int,reason:String) -> void:
	if _done:return
	_done=true
	emit_row("exit",{"code":code,"reason":reason})
	if _net.get_connection_status()!=MultiplayerPeer.CONNECTION_DISCONNECTED:
		multiplayer.multiplayer_peer=null
		_net.close()
	get_tree().quit(code)

func _ready() -> void:
	var args:Dictionary={}
	for raw in OS.get_cmdline_user_args():
		var p:=raw.trim_prefix("--").split("=",true,1)
		if not raw.begins_with("--") or p.size()!=2 or not p[0] in ["role","port","bind-port","variant"] or args.has(p[0]):
			quit_probe(2,"invalid private probe arguments");return
		args[p[0]]=p[1]
	role=str(args.get("role",""))
	variant=str(args.get("variant","supported"))
	var port:=int(str(args.get("port","0")))
	var local_port:=int(str(args.get("bind-port","0")))
	if role not in ["authority","client"] or port<1024 or port>65535 or variant not in ["supported","stale-build","wrong-map"]:
		quit_probe(2,"invalid role, port, or fixture profile");return
	if role=="client" and (local_port<1024 or local_port>65535 or local_port==port or _send_profile_flag.is_empty() or _ready_flag.is_empty() or _leave_flag.is_empty()):
		quit_probe(2,"fixture client requires a distinct nonzero loopback bind and local test gates");return
	if role=="authority" and _stop_flag.is_empty():
		quit_probe(2,"fixture authority missing stop marker");return
	(multiplayer as SceneMultiplayer).server_relay=false
	_net.set_bind_ip(HOST)
	multiplayer.connected_to_server.connect(_on_connected)
	multiplayer.server_disconnected.connect(func():quit_probe(4,"host closed before the client"))
	multiplayer.connection_failed.connect(func():quit_probe(3,"normal connect failed"))
	multiplayer.peer_disconnected.connect(_on_left)
	var error:=_net.create_server(port,2) if role=="authority" else _net.create_client(HOST,port,0,0,0,local_port)
	if error!=OK:quit_probe(3,"unable to bind the private socket");return
	multiplayer.multiplayer_peer=_net
	if role=="authority":
		_lobby=Ledger.new(2)
		_session=Session.new()
		_session.name="FixtureSession"
		add_child(_session)
		var starts:Array[Transform3D]=[$RelaySlice/Markers/StartLeft.global_transform,$RelaySlice/Markers/StartRight.global_transform]
		if _session.configure(starts)!=OK:
			quit_probe(5,"source receiving marker pair invalid");return
		_session.player_spawned.connect(_spawn_peer)
		_session.player_removed.connect(_remove_peer)
	_expires=Time.get_ticks_msec()+40000
	emit_row("bound",{"address":HOST,"port":port if role=="authority" else local_port,
		"scene":scene_file_path,"engine":Engine.get_version_info()["string"]})
	if role=="authority":
		emit_row("ready",{"id":1,"expected_build":Profile.BUILD,"expected_map":Profile.MAP,"actual_fixture_scene":$RelaySlice.scene_file_path})

func _on_connected() -> void:
	if role!="client":return
	_connected=true
	emit_row("connected",{"id":multiplayer.get_unique_id(),"variant":variant})

func _process(_delta:float) -> void:
	if _done:return
	if Time.get_ticks_msec()>_expires:
		quit_probe(4,"bounded fixture time ended");return
	if role=="authority":
		if FileAccess.file_exists(_stop_flag):
			var clean:bool=_checks.is_empty() and _lobby.size()==0 and _actors.is_empty() and multiplayer.get_peers().is_empty()
			quit_probe(0 if clean else 5,"empty compatibility, lobby and actor state" if clean else "fixture state remained")
		return
	if _connected and not _sent_profile and FileAccess.file_exists(_send_profile_flag):
		_sent_profile=true
		var supplied_build:="relay-fixture-v0" if variant=="stale-build" else Profile.BUILD
		var supplied_map:="relay-fixture-map-b" if variant=="wrong-map" else Profile.MAP
		emit_row("profile_sent",{"id":multiplayer.get_unique_id(),"build":supplied_build,"map":supplied_map})
		_request_profile.rpc_id(1,supplied_build,supplied_map)
	if _my_profile.get("compatible",false) and not _sent_ready and FileAccess.file_exists(_ready_flag):
		_sent_ready=true
		emit_row("ready_sent",{"id":multiplayer.get_unique_id()})
		_request_ready.rpc_id(1)
	if not _my_profile.is_empty() and FileAccess.file_exists(_leave_flag):
		quit_probe(0,"ordinary local client departure")

@rpc("any_peer","call_remote","reliable")
func _request_profile(build:String,map_id:String) -> void:
	if role!="authority":return
	var id:=multiplayer.get_remote_sender_id()
	if id<=1 or not multiplayer.get_peers().has(id) or _checks.has(id):return
	var decision:=Profile.inspect(build,map_id)
	_checks[id]=decision
	emit_row("profile_decision",{"id":id,"offered_build":build,"offered_map":map_id,
		"result":decision,"lobby_count":_lobby.size(),"actors":_actors.size()})
	_receive_profile.rpc_id(id,decision)

@rpc("authority","call_remote","reliable")
func _receive_profile(decision:Dictionary) -> void:
	if role!="client" or multiplayer.get_remote_sender_id()!=1 or not _my_profile.is_empty():return
	_my_profile=decision
	emit_row("profile_seen",{"id":multiplayer.get_unique_id(),"variant":variant,"result":decision})
	_ack_profile.rpc_id(1,decision)

@rpc("any_peer","call_remote","reliable")
func _ack_profile(decision:Dictionary) -> void:
	if role!="authority":return
	var id:=multiplayer.get_remote_sender_id()
	if _checks.has(id) and not _acknowledgements.has(id) and _checks[id]==decision:
		_acknowledgements[id]=true
		emit_row("profile_ack",{"id":id,"compatible":decision.compatible,"reason":decision.reason})

@rpc("any_peer","call_remote","reliable")
func _request_ready() -> void:
	if role!="authority":return
	var id:=multiplayer.get_remote_sender_id()
	if not multiplayer.get_peers().has(id) or not _acknowledgements.has(id) or not _checks[id].compatible:
		return
	if _lobby.contains(id):return
	var decision:Dictionary=_lobby.admit(id)
	if not decision.accepted:quit_probe(5,"supported peer could not take test seat");return
	emit_row("ordinary_ready_admitted",{"id":id,"roster":_lobby.snapshot(),"actors_before":_actors.size()})
	if _session.mark_peer_ready(id)!=OK:
		quit_probe(5,"native ready did not reach the fixture session");return
	_publish()

func _spawn_peer(id:int,slot:int,at:Transform3D) -> void:
	var body:=BodyScene.instantiate() as CharacterBody3D
	body.name="ProbePeer%d"%id
	body.set("local_input_enabled",false)
	add_child(body)
	body.global_transform=at
	_actors[id]=body
	emit_row("spawn",{"id":id,"slot":slot,"type":body.get_class(),"feet":[at.origin.x,at.origin.y,at.origin.z]})

func _remove_peer(id:int) -> void:
	if not _actors.has(id):return
	var body:Node=_actors[id]
	_actors.erase(id)
	remove_child(body)
	body.queue_free()
	emit_row("removed",{"id":id})

func _publish() -> void:
	var snapshot:Dictionary=_session.snapshot()
	var ids:Array[int]=[]
	for seat:Dictionary in snapshot.seats:ids.append(seat.peer_id)
	var current:Dictionary={"phase":snapshot.phase,"active_ids":ids,"roster":_lobby.snapshot(),"actors":_actors.size()}
	emit_row("round",current)
	for row:Dictionary in current.roster.seats:
		if multiplayer.get_peers().has(row.peer_id):_observe_round.rpc_id(row.peer_id,current)

@rpc("authority","call_remote","reliable")
func _observe_round(state:Dictionary) -> void:
	if role=="client" and multiplayer.get_remote_sender_id()==1:
		emit_row("round",state)

func _on_left(id:int) -> void:
	if role!="authority":return
	var known:bool=_checks.has(id)
	_checks.erase(id);_acknowledgements.erase(id)
	var had_seat:bool=_lobby.leave(id)
	if had_seat:_session.remove_peer(id)
	emit_row("left",{"id":id,"supplied_profile":known,"had_seat":had_seat,"roster":_lobby.snapshot(),"actors":_actors.size()})
	if had_seat:_publish()

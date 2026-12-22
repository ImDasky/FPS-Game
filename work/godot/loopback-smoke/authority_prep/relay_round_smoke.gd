extends Node3D
## A real loopback test receiver using the actual Godot G03/G04 source fixtures, not public networking.
const Session = preload("res://authority_prep/relay_session.gd")
const Adapter = preload("res://authority_prep/relay_session_link.gd")
const BodyScene = preload("res://player/relay_player.tscn")
const HOST := "127.0.0.1"
var role := ""
var port: int
var local_port: int
var net := ENetMultiplayerPeer.new()
var state := Session.new()
var link := Adapter.new()
var bodies: Dictionary = {}
var registered: Array[int] = []
var saw_active: Array[int] = []
var saw_ended: Array[int] = []
var grounded_ticks := 0
var did_end := false
var waiting_ready := false
var exiting := false
var deadline: int
var ticks := 0
var client_active_ids: Array[int] = []
var client_views: Dictionary = {}

func event(kind: String, fields: Dictionary = {}) -> void:
	var out := fields.duplicate()
	out["role"] = role
	out["event"] = kind
	print("G08 " + JSON.stringify(out))

func stop(code: int, detail: String) -> void:
	if exiting: return
	exiting = true
	event("exit", {"code":code, "detail":detail})
	multiplayer.multiplayer_peer = null
	net.close()
	get_tree().quit(code)

func _ready() -> void:
	var args: Dictionary = {}
	for val in OS.get_cmdline_user_args():
		var pair := val.trim_prefix("--").split("=",true,1)
		if pair.size() != 2 or not pair[0] in ["role","port","bind-port"] or args.has(pair[0]):
			stop(2,"invalid argument"); return
		args[pair[0]]=pair[1]
	role = str(args.get("role",""))
	port = int(args.get("port","0"))
	local_port = int(args.get("bind-port","0"))
	if not role in ["authority","client"] or port < 1024 or port > 65535 or (role=="client" and (local_port < 1024 or local_port > 65535 or local_port == port)):
		stop(2,"invalid loopback configuration"); return
	(multiplayer as SceneMultiplayer).server_relay = false
	net.set_bind_ip(HOST)
	var result := net.create_server(port, 2) if role=="authority" else net.create_client(HOST,port,0,0,0,local_port)
	if result != OK: stop(3,"could not bind"); return
	multiplayer.multiplayer_peer=net
	link.name="RelaySessionLink"
	add_child(link)
	link.state_observed.connect(_observe)
	multiplayer.peer_disconnected.connect(_left)
	multiplayer.server_disconnected.connect(func(): stop(3,"unexpected authority disconnect"))
	multiplayer.connection_failed.connect(func(): stop(3,"connection failed"))
	deadline = Time.get_ticks_msec() + 25000
	if role == "authority":
		state.name="Session"
		add_child(state)
		var spawn_points: Array[Transform3D] = [$RelaySlice/Markers/StartLeft.global_transform, $RelaySlice/Markers/StartRight.global_transform]
		if state.configure(spawn_points)!=OK or link.bind_authority(state)!=OK:
			stop(3, "could not configure state"); return
		state.player_spawned.connect(_spawn_body)
		state.player_removed.connect(_remove_body)
		event("ready", {"id":multiplayer.get_unique_id(),"map":"relay_slice.tscn","engine":Engine.get_version_info()["string"]})
	else:
		# Clients do not own an authoritative state node. Free the unattached object.
		state.free()
		multiplayer.connected_to_server.connect(_connected)
	event("bound", {"address":HOST,"port":port if role=="authority" else local_port})

func _connected() -> void:
	waiting_ready = true
	event("connected", {"id":multiplayer.get_unique_id()})

func _process(_delta: float) -> void:
	if waiting_ready and FileAccess.file_exists(OS.get_environment("G08_START_FLAG")):
		waiting_ready = false
		if link.signal_client_ready()!=OK:
			stop(4,"unable to send ready")
	if not exiting and deadline!=0 and Time.get_ticks_msec() > deadline:
		stop(4,"timeout")

func _spawn_body(peer_id: int, slot: int, at: Transform3D) -> void:
	if bodies.has(peer_id): stop(5,"duplicate body"); return
	var actor := BodyScene.instantiate() as CharacterBody3D
	actor.name="Peer_%d" % peer_id
	actor.set("local_input_enabled",false)
	add_child(actor)
	actor.global_transform=at
	bodies[peer_id]=actor
	registered.append(peer_id)
	event("spawn", {"id":peer_id,"slot":slot,"at":[at.origin.x,at.origin.y,at.origin.z],"class":actor.get_class()})

func _remove_body(peer_id: int) -> void:
	if not bodies.has(peer_id): stop(5,"missing body"); return
	var actor: Node = bodies[peer_id]
	bodies.erase(peer_id)
	remove_child(actor)
	actor.queue_free()
	event("removed",{"id":peer_id})

func _observe(data: Dictionary) -> void:
	var ids: Array[int] = []
	var positions: Array = []
	for seat: Dictionary in data["seats"]:
		var frame: Transform3D=seat.spawn
		ids.append(int(seat.peer_id))
		positions.append([frame.origin.x,frame.origin.y,frame.origin.z])
	event("state", {"phase":data.phase,"ids":ids,"positions":positions})
	if role!="client": return
	if data.phase=="ACTIVE":
		if ids.size()!=2 or not ids.has(multiplayer.get_unique_id()) or ids[0]>=ids[1] or not client_views.is_empty():
			stop(5,"bad spawn roster"); return
		client_active_ids=ids.duplicate()
		for seat: Dictionary in data["seats"]:
			# A passive visual transform only. No client input, simulation or final player art.
			var visual := Node3D.new()
			visual.name="PeerView_%d" % int(seat.peer_id)
			add_child(visual)
			visual.global_transform = seat.spawn
			client_views[seat.peer_id]=visual
		confirm_state.rpc_id(1,"ACTIVE",ids)
	elif data.phase=="ENDED":
		if not ids.is_empty() or client_views.size()!=2:
			stop(5,"bad end roster"); return
		for obj: Node in client_views.values():
			remove_child(obj); obj.queue_free()
		client_views.clear()
		confirm_state.rpc_id(1,"ENDED",ids)

@rpc("any_peer","call_remote","reliable")
func confirm_state(which: String, ids: Array[int]) -> void:
	if role!="authority": return
	var sender := multiplayer.get_remote_sender_id()
	if not registered.has(sender): stop(5,"ack from unknown participant"); return
	if which=="ACTIVE" and ids==registered and not saw_active.has(sender):
		saw_active.append(sender)
	elif which=="ENDED" and did_end and ids.is_empty() and not saw_ended.has(sender):
		saw_ended.append(sender)
		if saw_ended.size()==2: allow_client_exit.rpc_id(registered[0])
	else:
		stop(5,"bad state acknowledgement")

func _physics_process(delta: float) -> void:
	if role!="authority" or did_end or bodies.size()!=2 or exiting: return
	var grounded := true
	for actor: CharacterBody3D in bodies.values():
		actor.call("step_motion",delta,Vector2.ZERO)
		grounded = grounded and actor.is_on_floor()
	ticks += 1
	grounded_ticks = grounded_ticks + 1 if grounded else 0
	if grounded_ticks < 10 or saw_active.size()!=2: return
	var settled: Array = []
	for peer_id in registered:
		var p: Vector3 = bodies[peer_id].global_position
		settled.append({"id":peer_id,"feet":[p.x,p.y,p.z],"on_floor":bodies[peer_id].is_on_floor()})
	event("settled", {"bodies":settled,"same_floor_ticks":grounded_ticks,"elapsed_ticks":ticks})
	did_end=true
	if state.end_round("bootstrap completed")!=OK:
		stop(5,"close failed"); return
	link.publish()

@rpc("authority","call_remote","reliable")
func allow_client_exit() -> void:
	if role=="client" and client_views.is_empty() and client_active_ids.size()==2:
		stop.call_deferred(0,"terminal snapshot acknowledged")

func _left(peer_id: int) -> void:
	if role!="authority": return
	if not did_end or saw_ended.size()!=2 or not registered.has(peer_id):
		stop(5,"peer departed early"); return
	event("left", {"id":peer_id})
	var still := multiplayer.get_peers()
	if still.is_empty():
		stop.call_deferred(0,"two clients left, no live bodies")
	else:
		allow_client_exit.rpc_id(still[0])

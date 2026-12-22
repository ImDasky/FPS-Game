extends Node
## Dedicated loopback diagnostic only. No gameplay, authentication, external hosts or accounts.
const LOOPBACK := "127.0.0.1"
const MATCH_ID := "relay-bootstrap-fixture"
const BUILD_ID := "g05.1"
const CLIENTS := 2

var role: String
var server_port: int
var client_port: int
var peer := ENetMultiplayerPeer.new()
var declarations: Dictionary = {}
var receipts: Dictionary = {}
var known_roster: Array[int] = []
var departing := false
var exiting := false
var deadline_ms: int
var waiting_to_declare := false
var audit_flag := OS.get_environment("G05_START_FLAG")


func log_event(event: String, fields: Dictionary = {}) -> void:
	var row := fields.duplicate()
	row["event"] = event
	row["role"] = role
	print("G05 " + JSON.stringify(row))


func finish(code: int, why: String) -> void:
	if exiting:
		return
	exiting = true
	log_event("exit", {"code": code, "reason": why})
	if multiplayer.multiplayer_peer == peer:
		multiplayer.multiplayer_peer = null
		peer.close()
	get_tree().quit(code)


func _ready() -> void:
	var options: Dictionary = {}
	for arg in OS.get_cmdline_user_args():
		var pair := arg.trim_prefix("--").split("=", true, 1)
		if pair.size() != 2 or not pair[0] in ["role", "port", "bind-port"] or options.has(pair[0]):
			finish(2, "unsupported or duplicate option")
			return
		options[pair[0]] = pair[1]
	role = str(options.get("role", ""))
	server_port = str(options.get("port", "")).to_int()
	client_port = str(options.get("bind-port", "")).to_int()
	if server_port < 1024 or server_port > 65535 or not role in ["authority", "client"]:
		finish(2, "role or port invalid")
		return
	if role == "client" and (client_port < 1024 or client_port > 65535 or client_port == server_port):
		finish(2, "distinct explicit client bind port required")
		return
	deadline_ms = Time.get_ticks_msec() + 20000
	peer.set_bind_ip(LOOPBACK)
	# Clients use the authority-owned roster, not a client-to-client relay.
	(multiplayer as SceneMultiplayer).server_relay = false
	multiplayer.connected_to_server.connect(_on_connected)
	multiplayer.connection_failed.connect(func(): finish(3, "connection failed"))
	multiplayer.server_disconnected.connect(func(): finish(0 if departing else 3, "authority disconnected"))
	multiplayer.peer_disconnected.connect(_on_peer_left)
	var code: int
	if role == "authority":
		code = peer.create_server(server_port, CLIENTS)
	else:
		# A zero client port bypasses the explicit local bind in ENetMultiplayerPeer.
		code = peer.create_client(LOOPBACK, server_port, 0, 0, 0, client_port)
	if code != OK:
		finish(3, "ENet initialization failed: %d" % code)
		return
	multiplayer.multiplayer_peer = peer
	log_event("bound", {"address": LOOPBACK, "port": server_port if role == "authority" else client_port,
		"build": BUILD_ID, "map": MATCH_ID, "engine": Engine.get_version_info()["string"]})
	if role == "authority":
		log_event("ready", {"id": multiplayer.get_unique_id(), "build": BUILD_ID, "map": MATCH_ID})


func _process(_delta: float) -> void:
	if waiting_to_declare and (audit_flag.is_empty() or FileAccess.file_exists(audit_flag)):
		waiting_to_declare = false
		declare_ready.rpc_id(1, BUILD_ID, MATCH_ID)
	if not exiting and deadline_ms != 0 and Time.get_ticks_msec() > deadline_ms:
		finish(4, "timeout")


func _on_connected() -> void:
	if role == "client":
		log_event("connected", {"id": multiplayer.get_unique_id(), "authority": 1})
		waiting_to_declare = true


@rpc("any_peer", "call_remote", "reliable")
func declare_ready(build: String, map_id: String) -> void:
	if role != "authority":
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender <= 1 or not multiplayer.get_peers().has(sender) or declarations.has(sender) or build != BUILD_ID or map_id != MATCH_ID:
		finish(5, "unexpected participant or fixture identity")
		return
	declarations[sender] = true
	log_event("peer_ready", {"id": sender})
	if declarations.size() == CLIENTS:
		known_roster.assign(declarations.keys())
		known_roster.sort()
		log_event("roster", {"ids": known_roster, "build": BUILD_ID, "map": MATCH_ID})
		for id in known_roster:
			receive_roster.rpc_id(id, known_roster, BUILD_ID, MATCH_ID)


@rpc("authority", "call_remote", "reliable")
func receive_roster(ids: Array[int], build: String, map_id: String) -> void:
	if role != "client" or multiplayer.get_remote_sender_id() != 1 or ids.size() != CLIENTS:
		finish(5, "unexpected roster envelope")
		return
	if ids[0] <= 1 or ids[1] <= ids[0] or not ids.has(multiplayer.get_unique_id()) or build != BUILD_ID or map_id != MATCH_ID:
		finish(5, "roster or fixture mismatch")
		return
	known_roster = ids.duplicate()
	log_event("roster", {"ids": known_roster, "build": build, "map": map_id})
	acknowledge_roster.rpc_id(1, known_roster)


@rpc("any_peer", "call_remote", "reliable")
func acknowledge_roster(ids: Array[int]) -> void:
	if role != "authority":
		return
	var sender := multiplayer.get_remote_sender_id()
	if not declarations.has(sender) or receipts.has(sender) or ids != known_roster:
		finish(5, "unexpected roster receipt")
		return
	receipts[sender] = true
	log_event("receipt", {"id": sender})
	if receipts.size() == CLIENTS:
		departing = true
		log_event("all_seen", {"ids": known_roster})
		release_client.rpc_id(known_roster[0])


@rpc("authority", "call_remote", "reliable")
func release_client() -> void:
	if role == "client" and multiplayer.get_remote_sender_id() == 1 and known_roster.size() == CLIENTS:
		departing = true
		log_event("released", {"id": multiplayer.get_unique_id()})
		finish(0, "released by authority")


func _on_peer_left(id: int) -> void:
	if role != "authority":
		return
	if not departing or not declarations.has(id):
		finish(5, "participant left before receipts")
		return
	declarations.erase(id)
	log_event("peer_left", {"id": id})
	if declarations.is_empty():
		finish.call_deferred(0, "both clients released")
	elif declarations.size() == 1:
		release_client.rpc_id(int(declarations.keys()[0]))

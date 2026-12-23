extends Node3D
## Single default local Relay receiver. No Internet host, game-logic client RPC, or fixture subclass.
const Lobby := preload("res://lobby/admission_ledger.gd")
const SeatHandoff := preload("res://authority_prep/relay_seat_handoff.gd")
const Link := preload("res://authority_prep/relay_round_link.gd")
const Motion := preload("res://movement_probe/relay_epoch_motion_link.gd")
const Objective := preload("res://objective/relay_objective.gd")
const GoalOwner := preload("res://authority/relay_objective_authority.gd")
const GoalWire := preload("res://authority/relay_round_objective_wire.gd")
const LocalView := preload("res://interactive/relay_local_view.gd")
const Remote := preload("res://interactive/relay_remote_avatar.gd")
const LOOPBACK := "127.0.0.1"
signal checkpoint_seen_before_receipt(report: Dictionary)
signal objective_seen_before_receipt(frame: Dictionary)

const ROUNDS := 2
const INTERMISSION_MS := 1800
const LOBBY_CAPACITY := 2 # Same two authored Relay starts and two loopback peers.

var _enet := ENetMultiplayerPeer.new()
var _role := ""
var _game_port := 0
var _local_port := 0
var _connected := false
var _had_lobby_seat := false
var _declared_round := 0
var _round_id := 0
var _next_round_at := 0
var _restart_ids := PackedInt32Array()
var _stopping := false
var _tick := 0
var _received_frame := 0
var _phase := "WAITING"
var _next_finish := ""
var _last_axes := Vector2.ZERO
var _test_ready_flag := OS.get_environment("RELAY_READY_FLAG")
var _session: Node
var _lobby: RefCounted
var _seat_handoff: Node
var _round_readies: Array[int]=[]
var _accepted_teams: Dictionary={}
var _link: Node
var _motion: Node
var _objective: Node3D
var _goal_owner: Node
var _wire: Node
var _bodies: Dictionary = {}
var _replicas: Dictionary = {}
var _view: Node3D
var _other_id := 0
var _hud: Label
var _goal_frame: Dictionary = {}
var _expected_result: Dictionary = {}
var _result_receipts: Array[int] = []
var _checkpoint_queued := false
@onready var _goal := $RelaySlice/Markers/EndCenter as Marker3D

func _ready() -> void:
	_make_hud()
	_make_goal_indicator()
	var args: Dictionary = {}
	for raw in OS.get_cmdline_user_args():
		var parts := raw.trim_prefix("--").split("=",true,1)
		if not raw.begins_with("--") or parts.size()!=2 or not parts[0] in ["role","port","bind-port"] or args.has(parts[0]):
			_fail("invalid localhost launcher arguments");return
		args[parts[0]]=parts[1]
	if args.is_empty():
		_set_hud("Relay local pilot\nStart both players with the provided localhost launcher.")
		set_process(false);set_physics_process(false)
		return
	_role=str(args.get("role",""))
	var port_text:=str(args.get("port",""));var local_text:=str(args.get("bind-port",""))
	if not _role in ["authority","client"] or not port_text.is_valid_int() or (_role=="client" and not local_text.is_valid_int()) or (_role=="authority" and args.has("bind-port")):
		_fail("invalid role or port");return
	_game_port=int(port_text);_local_port=int(local_text)
	if _game_port<1024 or _game_port>65535 or (_role=="client" and (_local_port<1024 or _local_port>65535 or _local_port==_game_port)):
		_fail("each socket needs a valid explicit and distinct loopback port");return
	(multiplayer_api()).server_relay=false
	_enet.set_bind_ip(LOOPBACK)
	var err:=_enet.create_server(_game_port,LOBBY_CAPACITY) if _role=="authority" else _enet.create_client(LOOPBACK,_game_port,0,0,0,_local_port)
	if err!=OK:_fail("ENet could not bind");return
	multiplayer.multiplayer_peer=_enet
	_link=_mount(Link,"RelaySessionLink")
	if _link.configure_compatibility($RelaySlice.scene_file_path)!=OK:
		_fail("cannot resolve this Relay compatibility map");return
	_motion=_mount(Motion,"RelayMotion")
	_wire=_mount(GoalWire,"RelayObjectiveWire")
	_link.state_observed.connect(_on_session_frame)
	_link.round_opened.connect(_round_opened)
	_link.ready_received.connect(_ready_from_peer)
	_link.compatibility_decided.connect(_compatibility_decided)
	_link.compatibility_received.connect(_compatibility_received)
	_link.compatibility_visible.connect(_compatibility_visible)
	_motion.poses_observed.connect(_on_positions)
	_motion.intent_observed.connect(_on_ingress)
	_motion.reset_applied.connect(_reset_applied)
	_motion.reset_observed.connect(_reset_visible)
	_motion.reset_confirmed.connect(_reset_confirmed)
	_motion.reset_fault.connect(_reset_fault)
	_motion.stale_intent_discarded.connect(func(id:int,previous:int,current:int):
		_log("old_epoch_discarded",{"id":id,"previous":previous,"current":current})
	)
	_wire.state_observed.connect(_on_objective)
	multiplayer.peer_disconnected.connect(_peer_left)
	multiplayer.connected_to_server.connect(_connected_to_authority)
	multiplayer.connection_failed.connect(func():_fail("could not connect to localhost authority"))
	multiplayer.server_disconnected.connect(func():
		_connected=false
		_clear_replicas()
		var decision:Dictionary=_link.local_compatibility()
		if not decision.is_empty() and not decision.compatible:
			_log("compatibility_closed",{"reason":decision.reason,"actor_count":_replicas.size()})
		else:
			_set_hud("The local authority closed.")
		_log("authority_disconnected",{})
	)
	if _role=="authority":
		_lobby=Lobby.new(LOBBY_CAPACITY)
		if not _prepare_round(1):return
	_log("bound",{"host":LOOPBACK,"port":_game_port if _role=="authority" else _local_port,"main":scene_file_path,
		"configured_main":ProjectSettings.get_setting("application/run/main_scene"),"engine":Engine.get_version_info()["string"]})
	if _role=="authority":_log("ready",{"id":1,"map":$RelaySlice.scene_file_path,"build":_link.local_profile().build,"objective":_xyz(_goal.global_position)})
	else:_set_hud("Relay · connecting to local authority…")


func multiplayer_api() -> SceneMultiplayer:
	return multiplayer as SceneMultiplayer

func _mount(script: GDScript,label:String) -> Node:
	var instance:Node=script.new()
	instance.name=label
	add_child(instance)
	return instance

func _prepare_round(round_id:int) -> bool:
	# Keep the connection's admitted seats, the motion epoch link and the
	# score wire. The next G08/score owners are fresh, after the old ones end.
	if _goal_owner!=null and (_wire.release_ended_authority(_goal_owner)!=OK or not _bodies.is_empty()):
		_fail("prior round was not terminal");return false
	for prior in [_seat_handoff,_objective,_goal_owner]:
		if is_instance_valid(prior):
			remove_child(prior);prior.queue_free()
	_session=null
	_seat_handoff=null
	_objective=null
	_goal_owner=null
	_expected_result={}
	_result_receipts.clear()
	_round_readies.clear()
	_checkpoint_queued=false
	_next_finish=""
	_goal_frame={}
	if _link.open_round(round_id)!=OK:
		_fail("round does not have an available two-seat generation");return false
	return true

func _compatibility_decided(id:int,build:String,map_path:String,decision:Dictionary) -> void:
	_log("compatibility_decided",{"id":id,"build":build,"map":map_path,"decision":decision,
		"lobby":_lobby.snapshot(),"actor_count":_bodies.size()})

func _compatibility_received(id:int,decision:Dictionary) -> void:
	_log("compatibility_receipt",{"id":id,"decision":decision,"lobby":_lobby.snapshot(),"actor_count":_bodies.size()})
	if decision.compatible and (_round_id==1 or _restart_ids.has(id)):
		_link.invite_connected_peer(id)

func _compatibility_visible(decision:Dictionary) -> void:
	if _role!="client":return
	_log("compatibility_visible",{"id":multiplayer.get_unique_id(),"decision":decision})
	if not decision.compatible:
		_set_hud(decision.message+"\nClose this window to leave.")

func _round_opened(round_id:int) -> void:
	if round_id!=_round_id+1:return
	_round_id=round_id
	_phase="WAITING"
	_goal_frame={}
	_accepted_teams.clear()
	_cached_team=0
	_log("round_open",{"new_round_id":round_id,"server_tick":_tick})
	if _role=="client":
		_set_hud("Round %d · waiting for players…"%round_id)

func _ready_from_peer(peer_id:int, round_id:int) -> void:
	if _role!="authority" or round_id!=_round_id or _phase!="WAITING" or _round_readies.has(peer_id):
		return
	if round_id>1 and not _restart_ids.has(peer_id):
		return
	# The actual Godot sender has already been resolved by the round link.
	# A fresh round needs readiness again, not a second lobby admission.
	if not _lobby.contains(peer_id):
		var decision:Dictionary=_lobby.admit(peer_id)
		if not decision.accepted:
			_log("lobby_refused",{"id":peer_id,"reason":decision.reason})
			return
		_had_lobby_seat=true
		_log("lobby_admitted",{"id":peer_id,"team":decision.team,"ledger":_lobby.snapshot()})
	_round_readies.append(peer_id)
	var roster:Dictionary=_lobby.snapshot()
	_log("seat_ready",{"id":peer_id,"revision":roster.revision,"actor_count":_bodies.size()})
	if _round_readies.size()<LOBBY_CAPACITY:
		_publish_session()
		return
	if not _bind_accepted_round(roster.revision):
		return
	_publish_session()

func _bind_accepted_round(revision:int) -> bool:
	_seat_handoff=_mount(SeatHandoff,"SeatHandoff%d"%_round_id)
	_seat_handoff.actor_allocated.connect(_accept_authority_actor)
	_seat_handoff.actor_released.connect(_release_authority_actor)
	if _seat_handoff.bind_accepted_pair(_lobby,revision,$RelaySlice/Markers/StartLeft,$RelaySlice/Markers/StartRight)!=OK:
		_fail("cannot freeze the accepted two-seat lobby generation");return false
	_session=_seat_handoff.session_for_authority()
	if _session==null:
		_fail("accepted seats did not obtain a session");return false
	_session.name="RelaySession%d"%_round_id
	_objective=_mount(Objective,"RelayObjective%d"%_round_id) as Node3D
	_goal_owner=_mount(GoalOwner,"RelayObjectiveAuthority%d"%_round_id)
	_objective.center_marker_path=_objective.get_path_to(_goal)
	var accepted_teams:PackedInt32Array=_seat_handoff.teams_by_authority_slot()
	if _goal_owner.bind_session(_session,_objective,_round_id,accepted_teams)!=OK or _wire.bind_authority(_goal_owner)!=OK:
		_fail("objective owner cannot use the accepted team of each sorted slot");return false
	_goal_owner.score_committed.connect(_capture_awarded)
	_log("round_prepared",{"next_round_id":_round_id,"server_tick":_tick,"fresh_session":_session.name,"fresh_scorer":_goal_owner.name,
		"lobby_revision":revision,"teams_by_slot":Array(accepted_teams)})
	for id:int in _round_readies:
		if _seat_handoff.present_accepted_peer(id,revision)!=OK or _stopping:
			_fail("native ready no longer matches a live accepted seat");return false
	return _bodies.size()==LOBBY_CAPACITY

func _publish_session() -> void:
	var seated:Dictionary=_seat_handoff.snapshot() if is_instance_valid(_seat_handoff) else {}
	var state:Dictionary={"round_id":_round_id,"phase":seated.get("phase","WAITING"),"seats":seated.get("participants",[]),"lobby":_lobby.snapshot()}
	if _link.publish_state(state)!=OK:
		_fail("could not publish the authority's generation-scoped roster")

func _capture_awarded(frame:Dictionary) -> void:
	_expected_result=frame.duplicate(true)
	_log("award",{"data":frame,"positions":_positions(),"zone":_xyz(_goal.global_position)})

@rpc("any_peer","call_remote","reliable")
func _confirm_result(frame:Dictionary) -> void:
	if _role!="authority":return
	var peer_id:=multiplayer.get_remote_sender_id()
	if not _bodies.has(peer_id) or not multiplayer.get_peers().has(peer_id):return
	if typeof(frame.get("round_id"))==TYPE_INT and int(frame.round_id)<_round_id:
		_log("old_round_result_ignored",{"id":peer_id,"submitted_round":frame.round_id,
			"expected_round":_round_id,"live_capture_waiting":not _expected_result.is_empty()})
		return
	if _expected_result.is_empty() or frame!=_expected_result or _result_receipts.has(peer_id):return
	_result_receipts.append(peer_id)
	_log("score_receipt",{"id":peer_id,"data":frame})
	if _result_receipts.size()==2:
		if _motion.queue_round_checkpoint(int(frame.round_id))!=OK:_fail("authority could not queue checkpoint");return
		_checkpoint_queued=true

func _reset_report(report:Dictionary) -> Dictionary:
	var readback:=report.duplicate(true)
	var poses:Dictionary={}
	for id in report.poses:
		poses[str(id)]=_xyz(report.poses[id])
	readback["poses"]=poses
	return readback

func _reset_applied(report:Dictionary) -> void:
	_log("reset_applied",{"data":_reset_report(report),"positions":_positions(),"tick":_tick})

func _reset_visible(report:Dictionary) -> void:
	if _role!="client" or not is_instance_valid(_view) or report.frame!=_received_frame:
		_fail("checkpoint lacks current owned camera and pose frame");return
	_view.release_controls()
	_view.rotation=Vector3.ZERO
	_view.camera.rotation=Vector3.ZERO
	_last_axes=Vector2.ZERO
	var observed:Dictionary={}
	for id in _replicas:
		observed[id]=_replicas[id].global_position
	var me:=multiplayer.get_unique_id()
	var eye:Camera3D=_view.camera
	var camera_ok:bool=get_viewport().get_camera_3d()==eye and _replicas[me].is_ancestor_of(eye) and eye.global_position.distance_to(observed[me]+Vector3.UP*LocalView.EYE)<0.001
	if not camera_ok or not _view.held.is_empty():
		_fail("client checkpoint did not restore camera or clear input");return
	_log("reset_visible",{"data":_reset_report(report),"id":me,"camera_owned":camera_ok,
		"camera":_xyz(eye.global_position),"held_inputs":_view.held.size()})
	# The normal launcher has no listeners. A private QA autoload may observe before ACK.
	checkpoint_seen_before_receipt.emit(report.duplicate(true))
	if _motion.acknowledge_checkpoint(report.round_id,report.reset_id,observed)!=OK:
		_fail("client checkpoint receipt failed")

func _reset_confirmed(report:Dictionary) -> void:
	if _role!="authority":return
	_log("reset_confirmed",{"data":_reset_report(report),"positions":_positions(),"tick":_tick})
	_next_finish="objective captured; checkpoints restored"

func _reset_fault(reason:String) -> void:
	if _role=="authority" and _session.snapshot().phase=="ENDED":
		_log("checkpoint_interrupted",{"reason":reason})
	else:_fail(reason)

func _connected_to_authority() -> void:
	_connected=true
	var profile:Dictionary=_link.local_profile()
	_log("connected",{"id":multiplayer.get_unique_id(),"build":profile.build,"map":profile.map})
	_set_hud("Relay · checking build and map…")
	if _link.check_local_compatibility()!=OK:_fail("could not check local build and map")

func _accept_authority_actor(peer_id:int,team:int,slot:int,actor:CharacterBody3D) -> void:
	if _bodies.has(peer_id):
		_fail("duplicate accepted-seat actor");return
	_bodies[peer_id]=actor
	if _motion.register_body(peer_id,actor)!=OK or _goal_owner.register_body(peer_id,actor)!=OK:
		_fail("accepted actor could not join motion and objective authority");return
	_log("spawn",{"id":peer_id,"slot":slot,"team":team,"pose":_xyz(actor.global_position)})

func _release_authority_actor(peer_id:int,team:int,slot:int) -> void:
	if not _bodies.has(peer_id) or _motion.unregister_body(peer_id)!=OK:
		_fail("accepted actor was not registered at retirement");return
	_bodies.erase(peer_id)
	_log("removed",{"id":peer_id,"team":team,"slot":slot})

func _seats_for_log(seats:Array) -> Array[Dictionary]:
	var out:Array[Dictionary]=[]
	for seat:Dictionary in seats:
		out.append({"peer_id":seat.peer_id,"slot":seat.slot,"team":seat.team,"spawn":_xyz(seat.spawn.origin)})
	return out

func _team_style(team:int) -> String:
	return "teal" if team==1 else "coral"

func _teams_in_active_state(data:Dictionary) -> Dictionary:
	var teams:Dictionary={}
	if data.seats.size()!=LOBBY_CAPACITY or data.lobby.seats.size()!=LOBBY_CAPACITY:
		return {}
	for row:Dictionary in data.lobby.seats:
		var id:=int(row.peer_id)
		var team:=int(row.team)
		if id<=1 or teams.has(id) or team not in [1,2] or teams.values().has(team):return {}
		teams[id]=team
	for i in range(data.seats.size()):
		var seat:Dictionary=data.seats[i]
		var marker:Marker3D=$RelaySlice/Markers/StartRight if seat.team==1 else $RelaySlice/Markers/StartLeft
		if seat.slot!=i or not teams.has(seat.peer_id) or teams[seat.peer_id]!=seat.team or seat.spawn!=marker.global_transform:
			return {}
	if not teams.has(multiplayer.get_unique_id()):return {}
	return teams

func _on_session_frame(data:Dictionary) -> void:
	_phase=str(data.phase)
	var ids:Array=[]
	for seat:Dictionary in data.seats:ids.append(int(seat.peer_id))
	_log("session",{"phase":_phase,"ids":ids,"seats":_seats_for_log(data.seats),"lobby":data.lobby})
	if _role=="authority":return
	if _phase=="ENDED":
		_clear_replicas()
		return
	if _phase!="ACTIVE" or not _replicas.is_empty():return
	_accepted_teams=_teams_in_active_state(data)
	if _accepted_teams.size()!=LOBBY_CAPACITY:
		_fail("active roster is not the accepted teams and authored origins");return
	var me:=multiplayer.get_unique_id()
	_cached_team=int(_accepted_teams[me])
	for seat:Dictionary in data.seats:
		var id:int=seat.peer_id
		var root:=Node3D.new();root.name="PeerView_%d"%id
		add_child(root);root.global_transform=seat.spawn;_replicas[id]=root
		if id==me:
			_view=LocalView.new();_view.name="LocalView";_view.base_frame=seat.spawn.basis
			root.add_child(_view)
		else:
			_other_id=id
			var other:=Remote.new();other.name="RemotePresentation"
			# G21 build() takes an art-variant index, NOT the sorted G08 slot.
			root.add_child(other);other.build(1 if _accepted_teams[id]==1 else 0)
	if not is_instance_valid(_view) or not _replicas.has(_other_id):
		_fail("missing local or remote presentation");return
	var avatar:Node3D=_replicas[_other_id].get_node("RemotePresentation")
	var anchor_feet:Dictionary={}
	for id in _replicas:
		anchor_feet[str(id)]=_xyz(_replicas[id].global_position)
	_log("view_bound",{"local_id":me,"remote_id":_other_id,"camera":str(_view.camera.get_path()),
		"local_team":_cached_team,"remote_team":_accepted_teams[_other_id],"replica_feet":anchor_feet,
		"remote_style":str(avatar.style),"remote_meshes":avatar.get_child_count(),"eye_m":LocalView.EYE})
	if DisplayServer.get_name()!="headless":
		DisplayServer.window_set_title("Relay · Team %d (%s)"%[_cached_team,_team_style(_cached_team)])

func _clear_replicas() -> void:
	if is_instance_valid(_view):_view.release_controls()
	_view=null;_other_id=0;_last_axes=Vector2.ZERO
	for anchor:Node3D in _replicas.values():
		remove_child(anchor);anchor.queue_free()
	_replicas.clear()

func _on_positions(label:int,positions:Dictionary) -> void:
	if _role!="client" or _phase!="ACTIVE" or _view==null:return
	if positions.size()!=2 or not positions.has_all(_replicas.keys()):_fail("authority pose set changed");return
	for id in _replicas:
		_replicas[id].global_position=positions[id]
	_received_frame=label
	if label%2==0:_client_probe()

func _client_probe() -> void:
	var id:=multiplayer.get_unique_id()
	var cam:Camera3D=_view.camera
	var my_root:Node3D=_replicas[id]
	var other_root:Node3D=_replicas[_other_id]
	var avatar:Node3D=other_root.get_node("RemotePresentation")
	_log("client_poses",{"id":id,"remote_id":_other_id,"frame":_received_frame,"self":_xyz(my_root.global_position),
		"other":_xyz(other_root.global_position),"eye":_xyz(cam.global_position),
		"camera_matches_root":get_viewport().get_camera_3d()==cam and my_root.is_ancestor_of(cam) and not other_root.is_ancestor_of(cam),
		"remote_visible":avatar.is_visible_in_tree(),"remote_in_view":cam.is_position_in_frustum(other_root.global_position+Vector3.UP*1.1),
		"mouse_events":_view.observed_mouse_events,"key_events":_view.observed_key_events})

func _on_ingress(id:int,axes:Vector2) -> void:
	_log("authority_axes",{"id":id,"axes":[axes.x,axes.y],"tick":_tick})

func _positions() -> Dictionary:
	var result:Dictionary={}
	for id in _bodies:
		var p:CharacterBody3D=_bodies[id]
		result[str(id)]={"feet":_xyz(p.global_position),"velocity":_xyz(p.velocity),"grounded":p.is_on_floor()}
	return result

func _on_objective(frame:Dictionary) -> void:
	_goal_frame=frame.duplicate(true)
	_log("objective",{"data":frame})
	if _role!="client":return
	if frame.session_phase=="active":
		var teams:Dictionary={}
		for member:Dictionary in frame.teams:teams[member.peer_id]=member.team
		if teams!=_accepted_teams:
			_fail("objective teams differ from the admitted presentation roster");return
	if frame.session_phase=="active" and frame.objective_phase=="captured":
		objective_seen_before_receipt.emit(frame.duplicate(true))
		_confirm_result.rpc_id(1,frame.duplicate(true))
	if frame.session_phase=="ended":
		var suffix:="Next round starts shortly." if frame.winner!=0 and _round_id<ROUNDS else "Close the window to leave."
		_set_terminal_hud(frame,suffix)
		return
	var label:=_score_line(frame)
	if frame.objective_phase=="neutral":
		_set_hud(label+"\nReach the marked zone beyond the doors.\nClick to look · WASD to move · Esc releases mouse")
	elif frame.objective_phase=="holding":
		_set_hud(label+"\nTeam %d is holding the zone."%frame.holding_team)
	elif frame.objective_phase=="contested":
		_set_hud(label+"\nObjective contested.")
	else:
		_set_hud(label+"\nTeam %d captured Relay."%frame.winner)

func _score_line(frame:Dictionary) -> String:
	return "Round %d  |  Team %d  |  Score %d : %d"%[int(frame.round_id),_cached_team,frame.score_team1,frame.score_team2]

func _set_terminal_hud(frame:Dictionary,suffix:String) -> void:
	var outcome:="Session ended." if frame.winner==0 else "Team %d captured Relay."%frame.winner
	_set_hud(_score_line(frame)+"\n"+outcome+"  "+suffix)

# The authority owns the intermission decision. Clients do not receive
# each other's ENet departure signals with server_relay disabled.
@rpc("authority","call_remote","reliable")
func _receive_intermission_cancelled(ended_round:int) -> void:
	if _role!="client" or multiplayer.get_remote_sender_id()!=1 or ended_round!=_round_id or ended_round<1 or ended_round>=ROUNDS or _phase!="ENDED":
		return
	if _goal_frame.get("round_id",0)!=ended_round or _goal_frame.get("session_phase","")!="ended" or _goal_frame.get("winner",0)==0:
		return
	_set_terminal_hud(_goal_frame,"Next round canceled because the other player left.")
	_log("intermission_cancelled",{"ended_round_id":ended_round})

var _cached_team:=0
func _set_hud(message:String) -> void:
	if not is_instance_valid(_hud) or _hud.text==message:return
	_hud.text=message
	_log("hud",{"text":message})

func _process(_delta:float) -> void:
	if _stopping:return
	if _role=="authority":
		if _next_round_at>0 and Time.get_ticks_msec()>=_next_round_at:
			_next_round_at=0
			var local_peers:=multiplayer.get_peers();local_peers.sort()
			if local_peers==_restart_ids and _round_id<ROUNDS:
				_prepare_round(_round_id+1)
		return
	if _role!="client":return
	if _connected and _link.local_compatible() and _round_id>_declared_round and (_test_ready_flag.is_empty() or FileAccess.file_exists(_test_ready_flag)):
		_declared_round=_round_id
		if _link.signal_client_ready()!=OK:_fail("client ready failed")
		else:_log("client_ready_sent",{"id":multiplayer.get_unique_id()})
	if is_instance_valid(_view) and _motion.has_local_input_epoch() and _goal_frame.get("winner",0)==0:
		var want:Vector2=_view.desired_axes()
		if not want.is_equal_approx(_last_axes):
			_last_axes=want
			if _motion.send_local_axes(want)!=OK:_fail("client input was not accepted for sending")

func _physics_process(delta:float) -> void:
	if _role!="authority" or _stopping or _bodies.size()!=2:return
	_tick+=1
	if not _next_finish.is_empty():
		var reason:=_next_finish;_next_finish=""
		if _session.end_round(reason)!=OK:_fail("authority could not close scored round");return
		_publish_session()
		if _round_id<ROUNDS and _result_receipts.size()==2 and not _expected_result.is_empty():
			_restart_ids=multiplayer.get_peers()
			_restart_ids.sort()
			if _restart_ids.size()==2:
				_next_round_at=Time.get_ticks_msec()+INTERMISSION_MS
		return
	if _expected_result.is_empty() or _checkpoint_queued:
		_motion.step_authority(delta)
	if _tick%3==0 and _expected_result.is_empty():_motion.publish_positions()
	if _tick%6==0:_log("authority_poses",{"tick":_tick,"positions":_positions()})
	if _expected_result.is_empty() and _goal_owner.sample_after_movement(_tick)!=OK:
		_fail("objective authority failed to sample live bodies")

func _peer_left(id:int) -> void:
	if _role!="authority":return
	_log("peer_left",{"id":id})
	var retired:Dictionary=_link.retire_peer(id)
	var cancelled_intermission:=_next_round_at>0 and _phase=="ENDED" and _round_id<ROUNDS and _restart_ids.has(id)
	if _restart_ids.has(id):
		_next_round_at=0 # Only a missing participant cancels a pending second round.
	_round_readies.erase(id)
	var left:bool=_lobby.leave(id)
	if left:
		_log("lobby_released",{"id":id,"ledger":_lobby.snapshot()})
		if _phase=="ACTIVE":
			if _seat_handoff.release_departure(id)!=OK:
				_fail("accepted departure could not retire the two-seat authority");return
			_publish_session()
		elif _phase=="WAITING":
			_publish_session()
	if cancelled_intermission:
		var remaining:=multiplayer.get_peers()
		for peer_id in _restart_ids:
			if peer_id!=id and remaining.has(peer_id):
				_receive_intermission_cancelled.rpc_id(peer_id,_round_id)
				_log("intermission_cancelled",{"ended_round_id":_round_id,"departed_id":id,"surviving_id":peer_id})
	_log("compatibility_left",{"id":id,"decision":retired,"had_seat":left,
		"lobby":_lobby.snapshot(),"actor_count":_bodies.size()})
	# An initial mismatch must not shut down an otherwise empty local listener.
	# After actual admission, the existing no-replacement shutdown remains.
	if _had_lobby_seat and multiplayer.get_peers().is_empty():
		_log("exit",{"code":0,"reason":"all private peers left"})
		get_tree().quit()

func _make_hud() -> void:
	var layer:=CanvasLayer.new();add_child(layer)
	_hud=Label.new();_hud.name="RelayStatus";_hud.position=Vector2(24,20)
	_hud.add_theme_color_override("font_color",Color("#f2e9d8"))
	_hud.add_theme_color_override("font_shadow_color",Color("#161c21"))
	_hud.add_theme_constant_override("shadow_offset_x",1)
	_hud.add_theme_constant_override("shadow_offset_y",2)
	_hud.add_theme_font_size_override("font_size",22)
	layer.add_child(_hud)

func _make_goal_indicator() -> void:
	var mat:=StandardMaterial3D.new();mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color=Color("#aab9aa")
	for x in [-.65,.65]:
		for z in [-.55,.55]:
			var mesh:=BoxMesh.new();mesh.size=Vector3(.14,.009,.14)
			var corner:=MeshInstance3D.new();corner.mesh=mesh;corner.material_override=mat
			_goal.add_child(corner);corner.position=Vector3(x,.012,z)

func _log(event:String,fields:Dictionary) -> void:
	var r:=fields.duplicate(true);r["event"]=event;r["role"]=_role;r["round_id"]=_round_id
	print("G25 "+JSON.stringify(r))

func _fail(problem:String) -> void:
	if _stopping:return
	_stopping=true
	_log("exit",{"code":3,"reason":problem})
	get_tree().quit(3)

func _xyz(p:Vector3) -> Array:
	return [p.x,p.y,p.z]

func _exit_tree() -> void:
	if _enet.get_connection_status()!=MultiplayerPeer.CONNECTION_DISCONNECTED:
		_enet.close()

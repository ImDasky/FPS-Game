extends Node
## Optional read-only test observer. Load only via a disposable override.cfg.
## Does not inject input, set positions/scores, start networking, or touch the game files.
## Logs a G22OBS line into the test process's stdout. Disabled unless G22_OBSERVE=1.
var active := false
var seq := 0
var role := ""
var observed_main := ""
var phase := ""
var score_signature := ""
var wire_signature := ""
var client_frame_id: int = 0
var seen_bodies: Dictionary = {}
var seen_remote: Dictionary = {}
var seen_ui: Dictionary = {}
var prior_hud := ""

func _ready() -> void:
	active=OS.get_environment("G22_OBSERVE")=="1"
	if not active:
		set_process(false);set_physics_process(false);set_process_input(false)
		return
	role=OS.get_environment("G22_ROLE")
	get_tree().node_added.connect(_watch)
	_watch(get_tree().root)
	_emit("monitor",{"headless":DisplayServer.get_name()=="headless","configured_main":ProjectSettings.get_setting("application/run/main_scene","")})

func _emit(kind:String, data:Dictionary)->void:
	seq+=1
	print("G22OBS "+JSON.stringify({"seq":seq,"role":role,"pid":OS.get_process_id(),"kind":kind,
		"local_engine_physics_frame":Engine.get_physics_frames(),"data":data}))

func _v(pos:Vector3)->Array: return [pos.x,pos.y,pos.z]

func _watch(n:Node)->void:
	if n is Marker3D and n.name in ["StartLeft","StartRight","EndCenter"]:
		_marker.call_deferred(n.get_instance_id())
	var group:Dictionary={}
	if n is CharacterBody3D and n.name.begins_with("Peer_"):
		group=seen_bodies
	elif n is Node3D and n.name=="RemotePresentation":
		group=seen_remote
	elif n is Label:
		group=seen_ui
	else:
		_wire_signals(n)
		return
	var id:=n.get_instance_id()
	group[id]=n
	n.tree_exiting.connect(func():group.erase(id),CONNECT_ONE_SHOT)
	_wire_signals(n)

func _wire_signals(n:Node)->void:
	var script=n.get_script()
	if not script is Script:return
	# Only known game component signals; do not log arbitrary resources.
	var src:String=script.resource_path
	if src.ends_with("/relay_session.gd"):
		n.player_spawned.connect(func(peer:int,slot:int,pose:Transform3D)->void: _emit("authority_spawn",{"id":peer,"slot":slot,"at":_v(pose.origin)}))
		n.player_removed.connect(func(peer:int)->void:_emit("authority_remove",{"id":peer}))
	if src.ends_with("/relay_session_link.gd") or src.ends_with("/relay_round_link.gd"):
		n.state_observed.connect(_session_frame)
	if src.ends_with("/relay_motion_link.gd") or src.ends_with("/relay_epoch_motion_link.gd"):
		n.intent_observed.connect(func(peer:int,axes:Vector2)->void:_emit("authority_axes",{"id":peer,"axes":[axes.x,axes.y]}))
		n.poses_observed.connect(func(frame:int,poses:Dictionary)->void:
			client_frame_id=frame
			if frame % 6==0:
				var world:Dictionary={}
				for id in poses:world[str(id)]=_v(poses[id])
				_emit("client_authority_poses",{"frame":frame,"world":world})
		)
	if src.ends_with("/relay_objective_authority.gd"):
		n.frame_committed.connect(_objective_frame)
		n.score_committed.connect(func(frame:Dictionary)->void:_emit("score_signal",_score_payload(frame)))

	if src.ends_with("/relay_objective_wire.gd") or src.ends_with("/relay_round_objective_wire.gd"):
		n.state_observed.connect(_wire_frame)

func _marker(id:int)->void:
	var n=instance_from_id(id)
	if is_instance_valid(n) and n.is_inside_tree() and n is Marker3D:
		_emit("world_marker",{"name":str(n.name),"global_pos":_v(n.global_position),"path":str(n.get_path())})

func _wire_frame(raw:Dictionary)->void:
	var signature:="%s/%s/%s/%s/%s" % [raw.get("session_phase",""),raw.get("objective_phase",""),raw.get("team1_present",-1),raw.get("team2_present",-1),raw.get("winner",-1)]
	if signature!=wire_signature or (int(raw.get("hold_ticks",0))>0 and int(raw.hold_ticks)%15==0):
		wire_signature=signature
		_emit("objective_wire_state",_score_payload(raw))

func _session_frame(info:Dictionary)->void:
	var ids:Array=[]
	for s in info.get("seats",[]):ids.append(s.get("peer_id",-1))
	phase=str(info.get("phase","?"))
	_emit("live_session_state",{"phase":phase,"ids":ids})

func _score_payload(raw:Dictionary)->Dictionary:
	var o:Dictionary={}
	for k in ["round_id","server_tick","session_phase","objective_phase","team1_present","team2_present","holding_team","hold_ticks","winner","score_team1","score_team2","teams","terminal_reason"]:
		if raw.has(k):o[k]=raw[k]
	return o

func _objective_frame(raw:Dictionary)->void:
	var signa:="%s/%s/%s/%s/%s" % [raw.get("session_phase",""),raw.get("objective_phase",""),raw.get("team1_present",-1),raw.get("team2_present",-1),raw.get("winner",-1)]
	var hold:int=int(raw.get("hold_ticks",0))
	if signa!=score_signature or (hold>0 and hold%15==0):
		score_signature=signa
		_emit("live_authority_objective",_score_payload(raw))

func _input(e:InputEvent)->void:
	if not active or not e is InputEventKey or e.echo:return
	var code:int=e.physical_keycode
	if code in [KEY_W,KEY_A,KEY_S,KEY_D]:
		_emit("native_move_key",{"physical_key":OS.get_keycode_string(code),"pressed":e.pressed})

func _physics_process(_dt:float)->void:
	if not active:return
	var scene=get_tree().current_scene
	if not scene:return
	if observed_main!=scene.scene_file_path:
		observed_main=scene.scene_file_path
		_emit("actual_main",{"path":observed_main})
	# Snapshot actual nodes, not the sender's claims. Avoid scanning the full art tree each frame.
	if Engine.get_physics_frames()%6!=0:return
	var sample:Dictionary={}
	var bodies:Dictionary={}
	for n in seen_bodies.values():
		if n.name.trim_prefix("Peer_").is_valid_int():
			bodies[n.name.trim_prefix("Peer_")]={"feet":_v(n.global_position),"velocity":_v(n.velocity),"grounded":n.is_on_floor()}
	if not bodies.is_empty():sample["authority_bodies"]=bodies
	var cam=get_viewport().get_camera_3d()
	if cam and cam.name=="FirstPersonCamera":
		var anchor:Node3D=cam.get_parent().get_parent()
		if anchor.name.begins_with("PeerView_"):
			var mine:=int(str(anchor.name).trim_prefix("PeerView_"))
			var remote:Dictionary={}
			for n in seen_remote.values():
				var other=n.get_parent()
				if other.name.begins_with("PeerView_"):
					var at:Vector3=other.global_position
					remote[str(other.name).trim_prefix("PeerView_")]={"feet":_v(at),"mesh_nodes":n.find_children("*","MeshInstance3D",true,false).size(),
					"visible_in_tree":n.is_visible_in_tree(),"point_in_view":cam.is_position_in_frustum(at+Vector3.UP*1.1)}
			var controls=cam.get_parent()
			sample["native_client_view"]={"owner":mine,"local_key_events":controls.get("observed_key_events"),"local_mouse_events":controls.get("observed_mouse_events"),"camera_path":str(scene.get_path_to(cam)),"eye_world":_v(cam.global_position),
				"owner_feet":_v(anchor.global_position),"remote":remote,"last_pose_frame":client_frame_id}
	# UI copy is evidence of state being shown, not pixel confirmation.
	var labels:Array[String]=[]
	for node in seen_ui.values():
		if node.is_visible_in_tree() and node.text.length()<180:
			var s:String=node.text.to_lower()
			if ["round","score","team","objective","win","won","victory","restart","capture","hold"].any(func(w):return w in s):
				labels.append(node.text)
	var joined:="|".join(labels)
	if joined!=prior_hud:
		prior_hud=joined;_emit("visible_ui_state",{"labels":labels})
	if not sample.is_empty():_emit("nodes",sample)

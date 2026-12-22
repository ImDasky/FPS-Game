extends "res://authority_prep/relay_round_smoke.gd"
const Motion = preload("res://movement_probe/relay_motion_link.gd")
const MOVE_TICKS := 16
var motion := Motion.new()
var stage := "settle"
var arm_index := 0
var before: Dictionary = {}
var applied_ticks := 0
var command_axes := Vector2.ZERO
var moving_peer := 0
var final_frame := 0
var label_serial := 0
var receipt_ids: Array[int]=[]
var last_view_frame := 0
var final_poses: Dictionary = {}
var sent_commands: Array = []
var client_frame_count := 0

func _ready() -> void:
	super._ready()
	if exiting: return
	motion.name="RelayMotion"
	add_child(motion)
	motion.intent_observed.connect(_saw_input)
	motion.poses_observed.connect(_on_poses)

func _spawn_body(peer_id: int, slot: int, at: Transform3D) -> void:
	super._spawn_body(peer_id,slot,at)
	if motion.register_body(peer_id,bodies[peer_id])!=OK:
		stop(5,"authority could not allocate movement owner")

func _remove_body(peer_id: int) -> void:
	if motion.unregister_body(peer_id)!=OK:
		stop(5,"authority lost movement owner"); return
	super._remove_body(peer_id)

func _saw_input(id: int, axes: Vector2) -> void:
	event("input_applied",{"id":id,"axes":[axes.x,axes.y],"tick":ticks})

func _on_poses(frame:int, positions:Dictionary) -> void:
	if role!="client" or client_views.is_empty(): return
	if not positions.has_all(client_active_ids) or positions.size()!=client_views.size():
		stop(5,"incomplete authority pose set"); return
	for id in client_views:
		client_views[id].global_position=positions[id]
	last_view_frame=frame
	client_frame_count+=1

func serial_poses(positions: Dictionary) -> Array:
	var out:Array=[]
	var ids:=positions.keys()
	ids.sort()
	for id in ids:
		var pos:Vector3=positions[id]
		out.append([int(id),pos.x,pos.y,pos.z])
	return out

func _begin_phase() -> void:
	moving_peer=registered[arm_index]
	command_axes = Vector2(0,1) if arm_index==0 else Vector2(1,0)
	applied_ticks=0
	before=motion.current_positions()
	label_serial+=1
	stage="await_axes"
	request_local_input.rpc_id(moving_peer,command_axes,label_serial)
	event("phase_start",{"actor":moving_peer,"index":arm_index,"at_tick":ticks,"start":serial_poses(before)})

@rpc("authority","call_remote","reliable")
func request_local_input(axes:Vector2, serial:int) -> void:
	if role!="client" or multiplayer.get_remote_sender_id()!=1 or not client_views.has(multiplayer.get_unique_id()):
		stop(5,"not eligible for local control"); return
	if motion.send_local_axes(axes)!=OK: stop(5,"could not send local axes"); return
	sent_commands.append([axes.x,axes.y])
	event("local_axes",{"id":multiplayer.get_unique_id(),"axes":[axes.x,axes.y],"command":serial})

func _physics_process(delta:float) -> void:
	if role!="authority" or did_end or bodies.size()!=2 or exiting: return
	ticks+=1
	motion.step_authority(delta)
	if ticks % 3 == 0 and stage!="await_fence":
		motion.publish_positions()
	var all_grounded:=true
	for actor:CharacterBody3D in bodies.values(): all_grounded=all_grounded and actor.is_on_floor()
	if stage=="settle":
		grounded_ticks = grounded_ticks + 1 if all_grounded else 0
		if grounded_ticks>=10 and saw_active.size()==2: _begin_phase()
		return
	if not all_grounded: stop(5,"lost grounding in short input segment"); return
	if stage=="await_axes":
		if motion.axes_for(moving_peer).is_equal_approx(command_axes):
			applied_ticks=1; stage="moving"
	elif stage=="moving":
		applied_ticks+=1
		if applied_ticks>=MOVE_TICKS:
			label_serial+=1
			request_local_input.rpc_id(moving_peer,Vector2.ZERO,label_serial)
			stage="await_release"
	elif stage=="await_release":
		if motion.axes_for(moving_peer).is_zero_approx(): stage="brake"
	elif stage=="brake":
		var actor:CharacterBody3D=bodies[moving_peer]
		if Vector2(actor.velocity.x,actor.velocity.z).length()>0.0001: return
		var after:=motion.current_positions()
		var other:=registered[1-arm_index]
		var a:Vector3=after[moving_peer]
		var b:Vector3=before[moving_peer]
		var d:=a-b
		if (arm_index==0 and (-d.z<0.40 or absf(d.x)>0.002)) or (arm_index==1 and (d.x<0.40 or absf(d.z)>0.002)):
			stop(5,"active body did not follow own input"); return
		if after[other].distance_to(before[other])>0.002: stop(5,"inactive body moved"); return
		event("phase_end",{"actor":moving_peer,"index":arm_index,"at_tick":ticks,"start":serial_poses(before),"end":serial_poses(after),"both_grounded":all_grounded})
		if arm_index==0: arm_index=1; _begin_phase()
		else:
			stage="await_fence"
			final_poses=after
			final_frame=motion.publish_positions()
			for id in registered: request_pose_receipt.rpc_id(id,final_frame)
	elif stage=="await_fence" and receipt_ids.size()==2:
		var settled:Array=[]
		for id in registered:
			var actor:CharacterBody3D=bodies[id]
			settled.append({"id":id,"feet":[actor.position.x,actor.position.y,actor.position.z],"on_floor":actor.is_on_floor()})
		event("movement_settled",{"bodies":settled,"ticks":ticks,"frame":final_frame})
		did_end=true
		if state.end_round("G16 complete")!=OK: stop(5,"end failed"); return
		link.publish()

@rpc("authority","call_remote","reliable")
func request_pose_receipt(frame:int) -> void:
	if role!="client" or multiplayer.get_remote_sender_id()!=1: return
	if frame!=last_view_frame or client_views.size()!=2 or client_frame_count<2:
		stop(5,"final pose view not received"); return
	var observed:Dictionary={}
	for id in client_views: observed[id]=client_views[id].global_position
	event("view_final",{"local_id":multiplayer.get_unique_id(),"frame":frame,"count":client_frame_count,"poses":serial_poses(observed)})
	confirm_pose.rpc_id(1,frame,observed)

@rpc("any_peer","call_remote","reliable")
func confirm_pose(frame:int,observed:Dictionary) -> void:
	if role!="authority": return
	var id:=multiplayer.get_remote_sender_id()
	if stage!="await_fence" or not registered.has(id) or receipt_ids.has(id) or frame!=final_frame or observed.size()!=2:
		stop(5,"unexpected pose receipt"); return
	for member in registered:
		if not observed.has(member) or not observed[member].is_equal_approx(final_poses[member]):
			stop(5, "client view did not match authority"); return
	receipt_ids.append(id)

extends "res://receiving/relay_game.gd"
## Dedicated, test-only G44 composition. Unchanged runtime scripts serve the
## ordinary two-seat localhost handshake. No controls for absence leave the authority.
const AVAILABILITY_VIEW:=preload("res://tests/g58_availability_view.gd")
const G50_OBJECTIVE:=preload("res://tests/g50_eligibility_projection.gd")
const G13:=preload("res://player/relay_checkpoint.gd")
const PAUSE_AT:=30
const RETURN_AT:=101
const FRESH_AT:=105
const FINAL_AT:=116
const FENCES:=[1,29,30,100,101,105,116]

var view:Node3D
var view_stage:SubViewport
var chosen_target:=0
var other_seat:=0
var roster_cards:Array[Dictionary]=[]
var roster_revision:=0
var returned_fresh_epoch:=0
var prior_epoch:=0
var other_epoch:=0
var stale_sample:Dictionary={}
var absent:=false
var frozen_pose:=Transform3D.IDENTITY
var original_spawn:=Transform3D.IDENTITY
var saved_layer:=0
var saved_mask:=0
var reports:Dictionary={}
var echoes:Dictionary={}
var observed_stale:=false
var last_applied_view_tick:=0
var pre_pause_other_pos:=Vector3.ZERO
var final_sent:=false
var frames_sent:=0
var null_pose_ticks:=0
var native_score_routes:=0
var quit_flag:=OS.get_environment("G64_QUIT_FLAG")

func _mount(script:GDScript,label:String)->Node:
	return super._mount(G50_OBJECTIVE,label) if script==Objective else super._mount(script,label)

func _ready()->void:
	super._ready()
	if _stopping:return
	if _motion==null:
		_fail("this fixture requires a private localhost role");return
	_motion.stale_intent_discarded.connect(_on_old_intent)
	_trace("fixture_boot",{"test_scene":scene_file_path,"display":DisplayServer.get_name()})

func _on_session_frame(data:Dictionary)->void:
	if _role=="authority" or data.phase!="ACTIVE":
		super._on_session_frame(data)
		if data.phase=="ENDED":
			_trace("terminal_roster",{"ids":data.seats,"last_view_tick":last_applied_view_tick})
			if is_instance_valid(view_stage):
				view_stage.queue_free()
				view=null
		return
	# Deliberately don't create the legacy always-present pose replicas.
	# G58 is the only actor presentation in this detached receiver.
	_phase="ACTIVE"
	_accepted_teams=_teams_in_active_state(data)
	var me:=multiplayer.get_unique_id()
	if _accepted_teams.size()!=2 or not _accepted_teams.has(me):
		_fail("active G44 roster did not carry accepted teams");return
	_cached_team=int(_accepted_teams[me])
	roster_cards=[]
	for row:Dictionary in data.seats:
		roster_cards.append(row.duplicate(true))
		if row.team==1:chosen_target=int(row.peer_id)
		else:other_seat=int(row.peer_id)
	roster_revision=int(data.lobby.revision)
	view_stage=SubViewport.new();view_stage.own_world_3d=true;view_stage.render_target_update_mode=SubViewport.UPDATE_DISABLED
	add_child(view_stage)
	view=AVAILABILITY_VIEW.new()
	view_stage.add_child(view)
	if not view.bind(_round_id,roster_revision,1,me,roster_cards):
		_fail("G58 did not bind the received immutable roster");return
	view.score_projected.connect(func(_score:Dictionary):native_score_routes+=1)
	_trace("bound_view",{"id":me,"team":_cached_team,"roster_revision":roster_revision,
		"target":chosen_target,"other_actor":other_seat,"seen_roster":_seats_for_log(roster_cards)})

func _select_roster()->bool:
	var state:Dictionary=_seat_handoff.snapshot()
	roster_revision=int(state.lobby_revision)
	for row:Dictionary in state.participants:
		roster_cards.append(row.duplicate(true))
		if row.team==1:
			chosen_target=int(row.peer_id);original_spawn=row.spawn
		else:other_seat=int(row.peer_id)
	if chosen_target<=1 or other_seat<=1 or chosen_target==other_seat or roster_cards.size()!=2:
		return false
	var start_right:Marker3D=$RelaySlice/Markers/StartRight
	if original_spawn!=start_right.global_transform:return false
	prior_epoch=int(_motion._epochs[chosen_target])
	other_epoch=int(_motion._epochs[other_seat])
	_trace("authority_roster",{"target":chosen_target,"other_actor":other_seat,"seats":_seats_for_log(roster_cards),
		"target_epoch":prior_epoch,"other_epoch":other_epoch,"revision":roster_revision})
	return true

func _process(delta:float)->void:
	super._process(delta)
	if _role=="client" and not quit_flag.is_empty() and FileAccess.file_exists(quit_flag):
		_trace("normal_exit",{"last_view_tick":last_applied_view_tick})
		get_tree().quit(0)

func _physics_process(delta:float)->void:
	if _role!="authority" or _stopping or final_sent or _bodies.size()!=2:return
	if chosen_target==0 and not _select_roster():
		_fail("could not identify accepted team markers");return
	# Reliable checkpoints are counted before advancing the declared clock.
	if _tick in FENCES and echoes.get(_tick,[]).size()!=2:return
	if _tick==1 and (_motion.axes_for(chosen_target).is_zero_approx() or _motion.axes_for(other_seat).is_zero_approx()):return
	if _tick==RETURN_AT and not observed_stale:return
	if _tick==FRESH_AT and _motion.axes_for(chosen_target).is_zero_approx():return
	if _tick==FINAL_AT:
		final_sent=true
		_trace("verified_round_done",{"frames":frames_sent,"absent_frames":null_pose_ticks,"both_final_echoes":echoes[FINAL_AT],
			"stale_epoch_rejected":observed_stale})
		if _session.end_round("G64 availability fixture verified")!=OK:
			_fail("G08 fixture teardown failed");return
		_publish_session()
		return

	_tick+=1
	if _tick==PAUSE_AT and not _authority_pause():
		_fail("abstract authority event did not revoke movement registration");return
	_motion.step_authority(delta)
	if _tick==18 and not G13.apply(_bodies[chosen_target],_goal.global_transform):
		_fail("could not place pre-absence native occupancy control");return
	if _tick==RETURN_AT and not _authority_return():
		_fail("native G13 return or G24 registration failed");return
	if _goal_owner.sample_after_movement(_tick)!=OK:
		_fail("native G19 authority did not sample proposed availability tick");return
	var score:Dictionary=_goal_owner.frame_snapshot()
	if score.winner!=0:
		_fail("unavailable actor incorrectly scored");return
	if absent:
		var body:CharacterBody3D=_bodies[chosen_target]
		var other:CharacterBody3D=_bodies[other_seat]
		if body.global_transform!=frozen_pose or not body.velocity.is_zero_approx() or body.visible or body.collision_layer!=0 or score.team1_present!=0 or score.hold_ticks!=0:
			_fail("unavailable actor still created motion, geometry or objective input");return
		if _motion._epochs[other_seat]!=other_epoch or _motion.axes_for(other_seat).is_zero_approx() or other.velocity.z>=0.0:
			_fail("availability event unintentionally affected the other seat");return
		null_pose_ticks+=1
	if _tick==FINAL_AT:
		var target:CharacterBody3D=_bodies[chosen_target]
		var remaining:CharacterBody3D=_bodies[other_seat]
		if not target.is_on_floor() or target.global_position.z>=8.9 or remaining.global_position.z>=pre_pause_other_pos.z-1.0:
			_fail("fresh movement or unaffected other motion was not physically observed");return
		_trace("last_native_poses",{"target":_xyz(target.global_position),"other":_xyz(remaining.global_position)})
	_publish_availability(score)

func _authority_pause()->bool:
	var actor:CharacterBody3D=_bodies[chosen_target]
	var stayed:CharacterBody3D=_bodies[other_seat]
	frozen_pose=actor.global_transform
	pre_pause_other_pos=stayed.global_position
	saved_layer=actor.collision_layer;saved_mask=actor.collision_mask
	if not Engine.is_in_physics_frame() or _motion.axes_for(chosen_target).is_zero_approx() or _motion.unregister_body(chosen_target)!=OK:return false
	actor.velocity=Vector3.ZERO
	actor.collision_layer=0;actor.collision_mask=0;actor.hide()
	_objective.omitted_peer_id=chosen_target
	absent=true
	_trace("abstract_authority_pause",{"id":chosen_target,"epoch_before":prior_epoch,"other_epoch":other_epoch,
		"target_removed_from_motion":not _motion._bodies.has(chosen_target),"old_intent_cleared":_motion.axes_for(chosen_target).is_zero_approx(),
		"parked_fixture_pose":_xyz(actor.global_position)})
	return true

func _authority_return()->bool:
	var actor:CharacterBody3D=_bodies[chosen_target]
	if not Engine.is_in_physics_frame() or not absent:return false
	actor.collision_layer=saved_layer;actor.collision_mask=saved_mask
	if not G13.apply(actor,original_spawn) or _motion.register_body(chosen_target,actor)!=OK:
		return false
	actor.show()
	_objective.omitted_peer_id=0
	absent=false
	returned_fresh_epoch=int(_motion._epochs[chosen_target])
	_trace("abstract_authority_return",{"id":chosen_target,"epoch":returned_fresh_epoch,"pose":_xyz(actor.global_position),
		"neutral":_motion.axes_for(chosen_target).is_zero_approx(),"other_epoch":_motion._epochs[other_seat]})
	return returned_fresh_epoch>prior_epoch and _motion._epochs[other_seat]==other_epoch and actor.global_position.distance_to(original_spawn.origin)<0.002

func _publish_availability(score:Dictionary)->void:
	var rows:Array[Dictionary]=[]
	for seat:Dictionary in roster_cards:
		var id:int=seat.peer_id
		var removed:=id==chosen_target and absent
		rows.append({"peer_id":id,"team":seat.team,"kind":"unavailable" if removed else ("returned" if id==chosen_target and _tick==RETURN_AT else "present"),
			"return_tick":RETURN_AT if removed else 0,"epoch":prior_epoch if removed else _motion._epochs[id],
			"pose":null if removed else _bodies[id].global_position})
	var frame:Dictionary={"schema":1,"round_id":_round_id,"roster_revision":roster_revision,"tick":_tick,"seats":rows,"score":score}
	if _tick in FENCES:
		reports[_tick]=frame.duplicate(true)
		echoes[_tick]=[]
		_trace("availability_fence_sent",{"state":_wire_log(frame)})
	for id in _bodies:
		if rpc_id(id,&"_receive_availability",frame)!=OK:
			_fail("native v1 availability send did not queue");return
	frames_sent+=1

@rpc("authority","call_remote","reliable")
func _receive_availability(frame:Dictionary)->void:
	if _role!="client" or multiplayer.get_remote_sender_id()!=1 or not is_instance_valid(view):
		return
	var decision:String=view.apply_frame(frame)
	if decision!="applied":
		_fail("real client rejected authoritative availability frame: "+decision);return
	last_applied_view_tick=int(frame.tick)
	var me:=multiplayer.get_unique_id()
	if frame.tick==1:
		if me==chosen_target:
			stale_sample=_motion.capture_local_intent(Vector2(0,1))
			if stale_sample.is_empty():
				_fail("could not capture ordinary prior epoch-intent");return
		if _motion.send_local_axes(Vector2(0,0.25 if me==chosen_target else 0.35))!=OK:
			_fail("ordinary opening input was not sent");return
	if frame.tick==RETURN_AT and me==chosen_target:
		if stale_sample.is_empty() or _motion.send_captured_intent(stale_sample)!=OK:
			_fail("ordinary delayed input was not sent under its original epoch");return
		_trace("sent_retained_old_epoch",{"id":me,"original_epoch":stale_sample.epoch,"new_local_epoch":_motion._local_epoch})
	if frame.tick==FRESH_AT and me==chosen_target:
		if _motion.send_local_axes(Vector2(0,0.35))!=OK:
			_fail("fresh returned input was not sent");return
	if frame.tick in FENCES:
		var v:Dictionary=view.state_snapshot()
		var seen:Array[Dictionary]=[]
		for row:Dictionary in frame.seats:
			var node:Dictionary=view.native_view(row.peer_id)
			seen.append({"peer_id":row.peer_id,"team":node.team,"pose":node.pose,"visible":node.visible,"epoch":v.seats[row.peer_id].epoch,"anchor_id":node.anchor_id})
		var local:Dictionary=view.native_view(me)
		var answer:Dictionary={"tick":frame.tick,"round_id":v.round_id,"roster_revision":v.roster_revision,"views":seen,
			"local_team":local.team,"camera_current":local.local_camera_current,"score":v.score,"score_frame_count":native_score_routes}
		_trace("client_availability_receipt",{"id":me,"seen":_echo_log(answer)})
		if rpc_id(1,&"_receive_availability_ack",answer)!=OK:
			_fail("native availability receipt could not send")

@rpc("any_peer","call_remote","reliable")
func _receive_availability_ack(answer:Dictionary)->void:
	if _role!="authority":return
	var id:=multiplayer.get_remote_sender_id()
	var index:int=answer.get("tick",0)
	if not _bodies.has(id) or not multiplayer.get_peers().has(id) or not reports.has(index) or echoes[index].has(id):
		_fail("invalid or repeated availability echo");return
	var sent:Dictionary=reports[index]
	var observed:Array=answer.get("views",[])
	if answer.get("round_id")!=_round_id or answer.get("roster_revision")!=roster_revision or answer.get("score_frame_count")!=index or answer.get("score")!=sent.score or observed.size()!=2:
		_fail("echo changed the live round, roster or score frame");return
	var matched_local:=false
	for i in range(sent.seats.size()):
		var seat:Dictionary=sent.seats[i]
		var row:Dictionary=observed[i]
		var visible_now:bool=seat.kind!="unavailable"
		if row.peer_id!=seat.peer_id or row.team!=seat.team or row.pose!=seat.pose or row.visible!=visible_now or row.epoch!=seat.epoch or int(row.anchor_id)<=0:
			_fail("client replica identity or pose was not the published availability");return
		if row.peer_id==id and answer.local_team==seat.team and answer.camera_current==visible_now:
			matched_local=true
	if not matched_local:
		_fail("own view camera or accepted team was not retained");return
	echoes[index].append(id)
	_trace("authority_availability_echo",{"id":id,"logical_tick":index,"count":echoes[index].size()})

func _on_old_intent(id:int,old:int,current:int)->void:
	if _role!="authority":return
	if _tick!=RETURN_AT or id!=chosen_target or old!=prior_epoch or current!=returned_fresh_epoch or observed_stale:
		_fail("wrong retained prior sample in availability fixture");return
	observed_stale=true
	_trace("stale_route_ignored",{"id":id,"old_epoch":old,"current_epoch":current,
		"target_axes_still_zero":_motion.axes_for(id).is_zero_approx()})

func _wire_log(frame:Dictionary)->Dictionary:
	var q:=frame.duplicate(true)
	for seat:Dictionary in q.seats:
		if seat.pose!=null:seat.pose=_xyz(seat.pose)
	return q

func _echo_log(answer:Dictionary)->Dictionary:
	var q:=answer.duplicate(true)
	for row:Dictionary in q.views:
		if row.pose!=null:row.pose=_xyz(row.pose)
	return q

func _trace(event:String,data:Dictionary)->void:
	var row:=data.duplicate(true)
	row["event"]=event;row["role"]=_role;row["tick"]=_tick
	print("G64 "+JSON.stringify(row))

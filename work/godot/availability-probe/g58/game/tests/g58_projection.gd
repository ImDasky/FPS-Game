extends "res://tests/g50_respawn.gd"
## Two native view simulations, not two network peers. Observe unchanged G50
## authority physics; negative packets are local fixture copies only.
const PROJECTION:=preload("res://tests/g58_availability_view.gd")

var views:Array[Node3D]=[]
var receipts:Array[Dictionary]=[]
var good_ticks:=0
var absent_ticks:=0
var own_absent_camera_ticks:=0
var early_frame:Dictionary={}
var view_checks:Dictionary={}
var rejected:Dictionary={}
var initial_ids:Array[int]=[]
var return_pose:Variant=null
var projected_scores:Array[int]=[0,0]
var authority_before_pause:Dictionary={}
var other_poses_match:=true
var all_round_rosters_match:=true
var scores_match_authority:=true
var no_actors_disconnected:=true

func _ready()->void:
	super._ready()
	if failed or mode!="prototype":
		_abort("G58 requires the validated G50 prototype arm");return
	var pair:Dictionary=bridge.snapshot()
	for index in range(2):
		var v:=SubViewport.new()
		v.own_world_3d=true
		v.render_target_update_mode=SubViewport.UPDATE_DISABLED
		add_child(v)
		var projection:=PROJECTION.new()
		v.add_child(projection)
		var id:=TARGET if index==0 else OTHER
		if not projection.bind(ROUND_ID,pair.lobby_revision,1,id,pair.participants):
			_abort("could not bind frozen authoritative view identity");return
		projection.score_projected.connect(func(_row:Dictionary): projected_scores[index]+=1)
		views.append(projection)
		initial_ids.append(int(projection.native_view(TARGET).anchor_id))
	view_checks["two_native_independent_viewports"]=(views[0].native_view(TARGET).viewport_id!=views[1].native_view(TARGET).viewport_id)

func _physics_process(delta:float)->void:
	super._physics_process(delta)
	if not failed and tick<END_TICK:
		_observe_tick()

func _frame()->Dictionary:
	var rows:Array[Dictionary]=[]
	for id:int in [TARGET,OTHER]:
		var absent:=id==TARGET and suspended
		var state:="unavailable" if absent else ("returned" if id==TARGET and tick==RETURN_TICK else "present")
		rows.append({"peer_id":id,"team":1 if id==TARGET else 2,"kind":state,
			"epoch":old_epoch if absent else motion.fixture_epoch(id),"return_tick":RETURN_TICK if absent else 0,
			"pose":null if absent else _body(id).global_position})
	return {"schema":1,"round_id":ROUND_ID,"roster_revision":ledger.snapshot().revision,"tick":tick,
		"seats":rows,"score":scoring_owner.frame_snapshot()}

func _negative(label:String, packet:Dictionary, want:String)->void:
	var codes:Array[String]=[]
	var clean:=true
	for i in range(views.size()):
		var view:=views[i]
		var prior:Dictionary=view.state_snapshot()
		var pose:Dictionary=view.native_view(TARGET)
		var called:=projected_scores[i]
		var code:String=view.apply_frame(bytes_to_var(var_to_bytes(packet)))
		codes.append(code)
		clean=clean and code==want and prior==view.state_snapshot() and pose==view.native_view(TARGET) and called==projected_scores[i]
	rejected[label]={"codes":codes,"atomic_rejection":clean}
	view_checks[label]=clean

func _observe_tick()->void:
	var packet:=_frame()
	if tick==29:
		early_frame=packet.duplicate(true)
		authority_before_pause=packet.score.duplicate(true)
	match tick:
		1:
			var wrong:=packet.duplicate(true);wrong.schema=2
			_negative("unsupported_version",wrong,"unsupported_schema")
		30:
			var missing:=packet.duplicate(true);missing.seats.remove_at(0)
			_negative("one_pose_is_not_a_valid_roster",missing,"incomplete_roster")
			var ghost:=packet.duplicate(true);ghost.seats[0].pose=_body(TARGET).global_position
			_negative("absent_actor_must_have_no_pose",ghost,"absent_pose")
			var route:=packet.duplicate(true);route.score=authority_before_pause.duplicate(true)
			_negative("old_score_cannot_attach_to_current_tick",route,"score_route_changed")
			var occupancy:=packet.duplicate(true);occupancy.score.team1_present=1
			_negative("unavailable_occupant_cannot_appear_on_current_score",occupancy,"unavailable_occupancy")
		31:
			var capture:=packet.duplicate(true)
			capture.score.winner=1
			capture.score.score_team1=1
			capture.score.objective_phase="captured"
			_negative("retimestamped_unavailable_capture_cannot_display",capture,"bad_score_occupancy")
		50:
			var old_pose:=packet.duplicate(true);old_pose.seats[0]=early_frame.seats[0].duplicate(true)
			_negative("old_actor_epoch_does_not_restore_body",old_pose,"stale_epoch")
			var unannounced:=old_pose.duplicate(true);unannounced.seats[0].epoch=old_epoch+2
			_negative("higher_epoch_pose_alone_does_not_restore_body",unannounced,"explicit_return_required")
		51:
			var early:=packet.duplicate(true);early.seats[0].kind="returned";early.seats[0].epoch=old_epoch+2
			early.seats[0].pose=start_right.global_position;early.seats[0].return_tick=0
			_negative("explicit_return_before_declared_tick_rejected",early,"return_not_due")
		52:
			var rescheduled:=packet.duplicate(true);rescheduled.seats[0].return_tick=RETURN_TICK+1
			_negative("moving_agreed_return_tick_rejected",rescheduled,"return_tick_changed")
			var gap:=packet.duplicate(true);gap.tick=tick+1
			_negative("publication_gap_cannot_advance_clock",gap,"unexpected_tick")
		90:
			_negative("earlier_complete_report_is_stale",early_frame,"unexpected_tick")
		101:
			var spot:=packet.duplicate(true);spot.seats[0].pose=start_left.global_position
			_negative("return_claim_to_other_teams_marker_rejected",spot,"wrong_return_marker")
		102:
			var stale:=packet.duplicate(true);stale.seats[0].epoch=old_epoch
			_negative("old_epoch_after_valid_return_ignored",stale,"stale_epoch")
		103:
			var swap:=packet.duplicate(true);swap.seats[0].team=2
			_negative("new_team_claim_cannot_rewrite_roster",swap,"wrong_seat_or_team")
		104:
			var wrong_round:=packet.duplicate(true);wrong_round.score.round_id=ROUND_ID-1
			_negative("wrong_round_score_not_rendered",wrong_round,"score_route_changed")

	var decoded:Dictionary=bytes_to_var(var_to_bytes(packet))
	for index in range(views.size()):
		var view:=views[index]
		var decision:String=view.apply_frame(decoded)
		if decision!="applied":
			_abort("current authority frame rejected at tick %d: %s"%[tick,decision]);return
		var current:Dictionary=view.state_snapshot()
		var first:Dictionary=view.native_view(TARGET)
		var second:Dictionary=view.native_view(OTHER)
		other_poses_match=other_poses_match and second.visible and second.pose==_body(OTHER).global_position and second.style=="coral"
		all_round_rosters_match=all_round_rosters_match and current.tick==tick and current.seats.size()==2 and first.team==1 and second.team==2 and first.style=="teal"
		no_actors_disconnected=no_actors_disconnected and first.anchor_id==initial_ids[index]
		scores_match_authority=scores_match_authority and current.score==packet.score and "Score 0 : 0" in first.hud_text
		if suspended:
			if first.visible or first.pose!=null or current.seats[TARGET].pose!=null:
				_abort("native view published an absent actor's pose");return
			if index==0 and not first.local_camera_current:
				own_absent_camera_ticks+=1
			if index==1 and not second.local_camera_current:
				_abort("other owned camera was paused");return
	if suspended:
		absent_ticks+=1
	if tick==RETURN_TICK:
		return_pose=views[0].native_view(TARGET).pose
		view_checks["both_native_views_show_return_exactly_at_authored_marker"]=return_pose==start_right.global_position and views[1].native_view(TARGET).pose==return_pose and views[0].native_view(TARGET).visible and views[1].native_view(TARGET).visible and views[0].native_view(TARGET).local_camera_current
	if tick in [1,29,30,100,101,102,105,END_TICK]:
		var selected:Dictionary=views[0].state_snapshot()
		var p:Variant=selected.seats[TARGET].pose
		receipts.append({"tick":tick,"actor_state":selected.seats[TARGET].kind,"actor_epoch":selected.seats[TARGET].epoch,
			"target_team":selected.seats[TARGET].team,"other_team":selected.seats[OTHER].team,
			"actor_pose":_xyz(p) if p!=null else null,"occupancy":selected.score.team1_present,
			"hold":selected.score.hold_ticks,"winner":selected.score.winner,
			"roster_count":selected.seats.size(),"both_views_match":selected==views[1].state_snapshot()})
	good_ticks+=1

func _finish()->void:
	_observe_tick()
	if failed:return
	view_checks["exact_116_current_frames_routed_to_each_view"]=good_ticks==116 and projected_scores==[116,116]
	view_checks["71_missing_actor_ticks_with_retained_seat_identity"]=absent_ticks==71 and own_absent_camera_ticks==71 and no_actors_disconnected
	view_checks["all_frames_keep_accepted_teams_and_two_seat_roster"]=all_round_rosters_match
	view_checks["other_actor_remains_current_visible_and_moves"]=other_poses_match and _body(OTHER).global_position.z<7.0
	view_checks["same_current_score_reaches_both_views_including_while_absent"]=scores_match_authority and receipts.all(func(row:Dictionary):return row.both_views_match)
	var passed:=not view_checks.values().has(false)
	print("G58_VIEW "+JSON.stringify({"status":"PASS" if passed else "FAIL","checks":view_checks,
		"cases":rejected,"samples":receipts,"ticks":good_ticks,"absent_ticks":absent_ticks,
		"scoring_frames_per_view":projected_scores,"return_pose":_xyz(return_pose) if return_pose!=null else null,
		"transport":"two local SceneTree view projections with Godot Variant serialization; no sockets",
		"engine":Engine.get_version_info()["string"]}))
	if not passed:
		checks["g58_projection_contract"]=false
	super._finish()

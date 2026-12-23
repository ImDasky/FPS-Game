extends Node3D
## Abstract actor unavailable only: no harm, hit, weapon, target damage or network.
const LEDGER:=preload("res://lobby/admission_ledger.gd")
const BRIDGE:=preload("res://authority_prep/relay_seat_handoff.gd")
const CHECKPOINT:=preload("res://player/relay_checkpoint.gd")
const MOTION:=preload("res://tests/g50_local_motion.gd")
const OBJECTIVE:=preload("res://tests/g50_eligibility_projection.gd")
const OWNER:=preload("res://authority/relay_objective_authority.gd")
const WIRE:=preload("res://authority/relay_round_objective_wire.gd")
const TARGET:=11
const OTHER:=29
const ROUND_ID:=41
const PAUSE_TICK:=30
const RETURN_TICK:=101
const END_TICK:=116

@onready var start_left:Marker3D=$RelaySlice/Markers/StartLeft
@onready var start_right:Marker3D=$RelaySlice/Markers/StartRight
@onready var goal:Marker3D=$RelaySlice/Markers/EndCenter
var ledger:=LEDGER.new(2)
var bridge:=BRIDGE.new()
var motion:=MOTION.new()
var objective:=OBJECTIVE.new()
var scoring_owner:=OWNER.new()
var wire:=WIRE.new()
var session:Node
var bodies:Dictionary={}
var authored:Dictionary={}
var checks:Dictionary={}
var metrics:Dictionary={}
var other_trace:Array=[]
var authority_frames:Array=[]
var awards:Array=[]
var accepted_teams:Array=[]
var retired:Array[int]=[]
var held_before_pause:Dictionary={}
var old_epoch:=0
var other_epoch:=0
var updates:=0
var tick:=0
var mode:="prototype"
var suspended:=false
var paused_pose:=Transform3D.IDENTITY
var old_layer:=0
var old_mask:=0
var prior_absent_count:=0
var failed:=false

func _ready()->void:
	var params:=OS.get_cmdline_user_args()
	if not params.is_empty():
		if params.size()!=1 or not params[0].begins_with("--arm="):
			_abort("invalid probe arguments");return
		mode=params[0].trim_prefix("--arm=")
	if mode not in ["prototype","no-event","plant-no-eligibility-filter"]:
		_abort("unknown probe arm");return
	multiplayer.multiplayer_peer=OfflineMultiplayerPeer.new()
	bridge.allow_offline_fixture=true
	objective.allow_offline_diagnostic=true
	objective.plant_omission_disabled=mode=="plant-no-eligibility-filter"
	scoring_owner.allow_offline_fixture=true
	add_child(bridge);add_child(motion);add_child(objective);add_child(scoring_owner);add_child(wire)
	objective.center_marker_path=objective.get_path_to(goal)
	var first:Dictionary=ledger.admit(TARGET)
	var second:Dictionary=ledger.admit(OTHER)
	checks["accepted_teams_inverted_from_legacy_slot_order"]=first.team==1 and second.team==2
	var revision:int=ledger.snapshot().revision
	if bridge.bind_accepted_pair(ledger,revision,start_left,start_right)!=OK:
		_abort("G44 handoff could not freeze actual accepted seats");return
	session=bridge.session_for_authority()
	if session==null or scoring_owner.bind_session(session,objective,ROUND_ID,bridge.teams_by_authority_slot())!=OK or wire.bind_authority(scoring_owner)!=OK:
		_abort("G19/G23 did not bind original G08");return
	bridge.actor_allocated.connect(_allocated)
	bridge.actor_released.connect(_released)
	scoring_owner.score_committed.connect(func(frame:Dictionary):awards.append(frame.duplicate(true)))
	wire.state_observed.connect(func(_state:Dictionary):updates+=1)
	if bridge.present_accepted_peer(OTHER,revision)!=OK or bridge.present_accepted_peer(TARGET,revision)!=OK or bodies.size()!=2:
		_abort("G44 handoff failed to allocate the real two players");return
	var roster:Dictionary=bridge.snapshot()
	accepted_teams=roster.participants.map(func(row:Dictionary): return {"team":row.team,"peer_id":row.peer_id})
	checks["original_two_authored_start_assignments"]=authored[TARGET]==start_right.global_transform and authored[OTHER]==start_left.global_transform and accepted_teams==[{"team":1,"peer_id":TARGET},{"team":2,"peer_id":OTHER}]
	checks["exact_stock_body_and_local_authority"]=multiplayer.get_peers().is_empty() and bodies[TARGET].scene_file_path=="res://player/relay_player.tscn" and bodies[OTHER].scene_file_path=="res://player/relay_player.tscn"

func _allocated(peer_id:int,_team:int,_slot:int,actor:CharacterBody3D)->void:
	bodies[peer_id]=actor
	authored[peer_id]=actor.global_transform
	if not motion.register_fixture_body(peer_id,actor) or scoring_owner.register_body(peer_id,actor)!=OK:
		_abort("local actual player could not register with movement and scoring owners")

func _released(peer_id:int,_team:int,_slot:int)->void:
	if motion.unregister_body(peer_id)!=OK:
		_abort("round cleanup lost an actor")
		return
	bodies.erase(peer_id)
	retired.append(peer_id)

func _body(id:int)->CharacterBody3D:
	return bodies[id] as CharacterBody3D

func _unavailable(id:int)->bool:
	# Only the authority may apply this abstract fixture event, on its physics tick.
	if not Engine.is_in_physics_frame() or id!=TARGET or suspended or motion.fixture_epoch(id)==0:
		return false
	var player:=_body(id)
	paused_pose=player.global_transform
	old_layer=player.collision_layer
	old_mask=player.collision_mask
	if motion.unregister_body(id)!=OK:return false
	player.velocity=Vector3.ZERO
	player.collision_layer=0
	player.collision_mask=0
	player.hide()
	objective.omitted_peer_id=id
	suspended=true
	return true

func _respawn(id:int)->bool:
	if not Engine.is_in_physics_frame() or id!=TARGET or not suspended:
		return false
	var player:=_body(id)
	player.collision_mask=old_mask
	player.collision_layer=old_layer
	if not CHECKPOINT.apply(player,authored[id]) or not motion.register_fixture_body(id,player):
		return false
	player.show()
	objective.omitted_peer_id=0
	suspended=false
	return true

func _physics_process(delta:float)->void:
	if failed or bodies.size()!=2:return
	tick+=1
	match tick:
		2:
			old_epoch=motion.fixture_epoch(TARGET)
			other_epoch=motion.fixture_epoch(OTHER)
			checks["other_actor_has_own_moving_command"]=motion.accept_fixture_sample(OTHER,other_epoch,1,Vector2(0,0.35))=="accepted"
		18:
			# A deterministic scoring-zone test placement, NOT another spawn.
			if not CHECKPOINT.apply(_body(TARGET),goal.global_transform):
				_abort("could not set the native goal occupancy control");return
		19:
			checks["target_has_live_nonzero_intent_before_pause"]=motion.accept_fixture_sample(TARGET,old_epoch,1,Vector2(0,0.25))=="accepted"
		PAUSE_TICK:
			held_before_pause=scoring_owner.frame_snapshot()
			checks["actual_eligible_target_was_holding_not_awarded"]=held_before_pause.get("holding_team")==1 and held_before_pause.get("hold_ticks",0)>0 and held_before_pause.get("winner",0)==0 and held_before_pause.get("team1_present")==1
			if mode=="no-event":
				motion.accept_fixture_sample(TARGET,old_epoch,2,Vector2.ZERO)
			else:
				checks["event_only_exact_target_once"]=not _unavailable(OTHER) and _unavailable(TARGET) and not _unavailable(TARGET)
				checks["only_target_cleared_hidden_collisionless"]=motion.fixture_epoch(TARGET)==0 and motion.fixture_sequence(TARGET)==0 and motion.axes_for(TARGET).is_zero_approx() and _body(TARGET).velocity.is_zero_approx() and not _body(TARGET).visible and _body(TARGET).collision_layer==0 and _body(TARGET).collision_mask==0
				checks["other_epoch_input_and_team_unchanged_after_pause"]=motion.fixture_epoch(OTHER)==other_epoch and motion.fixture_sequence(OTHER)==1 and motion.axes_for(OTHER)==Vector2(0,0.35) and _body(OTHER).visible
		31:
			if mode!="no-event":
				checks["delayed_route_while_none_rejected"]=motion.accept_fixture_sample(TARGET,old_epoch,3,Vector2(0,1))=="unavailable"
		102:
			if mode!="no-event":
				checks["prior_life_route_rejected_after_respawn"]=motion.accept_fixture_sample(TARGET,old_epoch,3,Vector2(0,1))=="stale_epoch" and motion.axes_for(TARGET).is_zero_approx()
		103:
			if mode!="no-event":
				var before:=wire.latest_frame()
				var emits:=updates
				wire._on_authority_frame(held_before_pause.duplicate(true))
				checks["older_actual_objective_frame_not_republished"]=before.server_tick>held_before_pause.server_tick and wire.latest_frame()==before and updates==emits
		105:
			if mode!="no-event":
				checks["authored_return_stayed_still_until_fresh_input"]=_body(TARGET).global_position.distance_to(start_right.global_position)<0.002 and _body(TARGET).velocity.is_zero_approx()
				var fresh:=motion.fixture_epoch(TARGET)
				checks["fresh_epoch_input_accepted_once"]=motion.accept_fixture_sample(TARGET,fresh,1,Vector2(0,0.35))=="accepted" and motion.accept_fixture_sample(TARGET,fresh,1,Vector2(1,0))=="stale_sequence"

	# The other body always receives exactly the same G24 motion tick. On
	# return tick, target is still absent for this regular step.
	motion.step_authority(delta)
	if tick==RETURN_TICK and mode!="no-event":
		if not _respawn(TARGET):
			_abort("G13 failed to restore the exact accepted marker");return
		metrics["old_target_epoch"]=old_epoch
		metrics["returned_target_epoch"]=motion.fixture_epoch(TARGET)
		metrics["other_epoch"]=motion.fixture_epoch(OTHER)
		checks["returns_at_assigned_marker_with_fresh_epoch_and_zero_input"]=_body(TARGET).global_transform.is_equal_approx(start_right.global_transform) and _body(TARGET).velocity.is_zero_approx() and motion.axes_for(TARGET).is_zero_approx() and motion.fixture_sequence(TARGET)==0 and motion.fixture_epoch(TARGET)>old_epoch and _body(TARGET).visible and _body(TARGET).collision_mask==old_mask and _body(TARGET).collision_layer==old_layer
		checks["other_epoch_not_reissued_on_return"]=motion.fixture_epoch(OTHER)==other_epoch and motion.axes_for(OTHER)==Vector2(0,0.35)
	if scoring_owner.frame_snapshot().get("winner",0)==0 and scoring_owner.sample_after_movement(tick)!=OK:
		_abort("G19 authority frame did not advance at tick %d"%tick);return
	var snapshot:Dictionary=scoring_owner.frame_snapshot()
	if suspended:
		prior_absent_count+=1
		authority_frames.append([tick,snapshot.team1_present,snapshot.holding_team,snapshot.hold_ticks,snapshot.winner])
		if tick==PAUSE_TICK:
			checks["unavailable_target_excluded_same_tick"]=snapshot.team1_present==0 and snapshot.hold_ticks==0 and snapshot.winner==0
		if not _body(TARGET).global_transform.is_equal_approx(paused_pose) or not _body(TARGET).velocity.is_zero_approx():
			checks["target_pose_never_moves_during_absence"]=false
	if tick==PAUSE_TICK and mode!="no-event":
		if not checks.has("target_pose_never_moves_during_absence"):checks["target_pose_never_moves_during_absence"]=true
	var other:=_body(OTHER)
	other_trace.append([tick,_xyz(other.global_position),_xyz(other.velocity),other.is_on_floor(),motion.fixture_epoch(OTHER),[motion.axes_for(OTHER).x,motion.axes_for(OTHER).y]])
	if tick==END_TICK:
		_finish()

func _finish()->void:
	if mode!="no-event":
		checks["no_capture_from_suspended_body"]=awards.is_empty() and authority_frames.all(func(row:Array)->bool: return row[1]==0 and row[2]==0 and row[3]==0 and row[4]==0)
		checks["same_round_and_teams_retained_across_absence"]=bridge.snapshot().phase=="ACTIVE" and scoring_owner.frame_snapshot().round_id==ROUND_ID and scoring_owner.frame_snapshot().teams==accepted_teams and ledger.snapshot().revision==2
		checks["fresh_motion_reaches_only_returned_player"]=_body(TARGET).global_position.z<8.9 and _body(TARGET).is_on_floor()
	else:
		checks["still_present_control_really_scores"]=awards.size()==1 and awards[0].winner==1 and awards[0].hold_ticks==60
	checks["other_never_leaves_its_side_and_really_moves"]=_body(OTHER).global_position.z<7 and absf(_body(OTHER).global_position.x-start_left.global_position.x)<0.002 and _body(OTHER).is_on_floor()
	metrics["absence_ticks"]=prior_absent_count
	metrics["native_awards"]=awards.size()
	checks["original_g08_terminal_releases_both_actors"]=session.end_round("G50 diagnostic completed")==OK and retired==[TARGET,OTHER] and bodies.is_empty() and bridge.snapshot().actor_count==0 and scoring_owner.frame_snapshot().teams.is_empty()
	var ok:=not checks.values().has(false)
	print("G50_RESPAWN "+JSON.stringify({"status":"PASS" if ok else "FAIL","arm":mode,"checks":checks,"metrics":metrics,
		"other_trace":other_trace,"paused_target_frames":authority_frames,"awards":awards,"engine":Engine.get_version_info()["string"]}))
	set_physics_process(false)
	get_tree().quit(0 if ok else 1)

func _xyz(point:Vector3)->Array:
	return [point.x,point.y,point.z]

func _abort(reason:String)->void:
	failed=true
	push_error(reason)
	get_tree().quit(2)

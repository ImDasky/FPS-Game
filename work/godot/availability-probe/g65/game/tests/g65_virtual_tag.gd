extends "res://tests/g64_live_availability.gd"
## Symbolic virtual-tag fixture only. An authority test clock injects an abstract
## game event; there are no weapons, aim queries, projectiles, hit paths or damage.
const TAG_FORMAT:=1
const TAG_FENCES:=[1,29,30,100,101,116]

var committed_tag:Dictionary={}
var team_tags:Array[int]=[0,0]
var tag_fence_reports:Dictionary={}
var tag_fence_echoes:Dictionary={}
var tag_view_tick:=0
var tag_view_event:Dictionary={}
var tag_view_tally:Array=[0,0]
var tag_label:Label
var tag_events_count:=0

func _physics_process(delta:float)->void:
	if _role=="authority" and _tick in TAG_FENCES and tag_fence_echoes.get(_tick,[]).size()!=2:
		return
	super._physics_process(delta)

## Internal test event only. Clients cannot call or provide this event.
## Results retain a round/event/life identity outside the objective tally.
func _apply_owned_tag(event:Dictionary)->String:
	if _role!="authority" or not multiplayer.is_server() or not is_multiplayer_authority() or not Engine.is_in_physics_frame():
		return "not_authority_tick"
	if _phase!="ACTIVE" or event.get("round_id")!=_round_id:
		return "stale_round"
	if not committed_tag.is_empty() and event.get("serial")==committed_tag.serial:
		return "duplicate_event"
	var source_id:int=event.get("source_peer",0)
	var target_id:int=event.get("target_peer",0)
	if source_id!=other_seat or target_id!=chosen_target or not _bodies.has(source_id) or not _bodies.has(target_id):
		return "wrong_participants"
	if not _motion._epochs.has(source_id) or not _motion._epochs.has(target_id):
		return "participant_unavailable"
	if event.get("source_epoch")!=_motion._epochs[source_id] or event.get("target_epoch")!=_motion._epochs[target_id]:
		return "stale_actor_epoch"
	# The fixture exercises one legitimate tag, not a general combat system.
	if not committed_tag.is_empty() or event.get("serial")!=1:
		return "unassigned_fixture_event"
	if not super._authority_pause():
		return "unavailable_transition_failed"
	committed_tag=event.duplicate(true)
	committed_tag["tick"]=_tick
	committed_tag["source_team"]=2
	committed_tag["target_team"]=1
	tag_events_count+=1
	team_tags[1]+=1
	_tag_trace("committed",{"tag":committed_tag.duplicate(true),"tags":team_tags.duplicate(),"objective_unchanged":true})
	return "committed"

func _authority_pause()->bool:
	var attempted:Dictionary={"round_id":_round_id,"serial":1,"source_peer":other_seat,
		"target_peer":chosen_target,"source_epoch":other_epoch,"target_epoch":prior_epoch}
	var stale:=attempted.duplicate(true);stale.round_id=_round_id-1
	var negative:=_apply_owned_tag(stale)
	if negative!="stale_round" or team_tags!=[0,0] or absent:
		_fail("old round virtual tag changed live state");return false
	_tag_trace("old_round_ignored",{"reason":negative,"tags":team_tags.duplicate()})
	if _apply_owned_tag(attempted)!="committed":return false
	var repeat:=_apply_owned_tag(attempted)
	if repeat!="duplicate_event" or team_tags!=[0,1] or tag_events_count!=1 or not absent:
		_fail("duplicate virtual tag changed availability or tally");return false
	_tag_trace("duplicate_ignored",{"reason":repeat,"tags":team_tags.duplicate(),"target_absent":absent})
	return true

func _authority_return()->bool:
	if not super._authority_return():return false
	var old_life:Dictionary=committed_tag.duplicate(true)
	old_life.serial=2 # Fresh envelope, deliberately retired target life.
	var verdict:=_apply_owned_tag(old_life)
	if verdict!="stale_actor_epoch" or absent or tag_events_count!=1 or team_tags!=[0,1]:
		_fail("old-life event tag changed the restored actor or tally");return false
	_tag_trace("old_life_ignored_after_return",{"reason":verdict,"old_epoch":old_life.target_epoch,
		"current_epoch":returned_fresh_epoch,"tags":team_tags.duplicate(),"target_absent":absent})
	return true

func _publish_availability(score:Dictionary)->void:
	super._publish_availability(score)
	if _stopping:return
	var report:Dictionary={"schema":TAG_FORMAT,"round_id":_round_id,"tick":_tick,
		"event":committed_tag.duplicate(true),"tags":team_tags.duplicate()}
	if _tick in TAG_FENCES:
		tag_fence_reports[_tick]=report.duplicate(true)
		tag_fence_echoes[_tick]=[]
		_tag_trace("score_fence_sent",{"body":report})
	for peer_id in _bodies:
		if rpc_id(peer_id,&"_receive_virtual_tag",report)!=OK:
			_fail("could not send detached virtual tag score")

@rpc("authority","call_remote","reliable")
func _receive_virtual_tag(report:Dictionary)->void:
	if _role!="client" or multiplayer.get_remote_sender_id()!=1 or not is_instance_valid(view):
		return
	if report.get("schema")!=TAG_FORMAT or report.get("round_id")!=_round_id or report.get("tick")!=last_applied_view_tick or report.tick!=tag_view_tick+1:
		_fail("virtual tag score was not paired to current availability");return
	var seat_frame:Dictionary=view.state_snapshot()
	var event:Dictionary=report.event
	var points:Array=report.tags
	if seat_frame.score.winner!=0 or seat_frame.score.score_team1!=0 or seat_frame.score.score_team2!=0:
		_fail("detached tag score changed the real objective result");return
	if event.is_empty():
		if not tag_view_event.is_empty() or points!=[0,0]:
			_fail("missing virtual event changed the tally");return
	elif tag_view_event.is_empty():
		var target:Dictionary=seat_frame.seats.get(chosen_target,{})
		var source:Dictionary=seat_frame.seats.get(other_seat,{})
		if report.tick!=PAUSE_AT or event.tick!=report.tick or event.serial!=1 or event.round_id!=_round_id or event.source_peer!=other_seat or event.target_peer!=chosen_target or event.source_team!=source.team or event.target_team!=target.team or source.kind=="unavailable" or target.kind!="unavailable" or source.epoch!=event.source_epoch or target.epoch!=event.target_epoch or points!=[0,1]:
			_fail("virtual-tag tally did not correspond to this authority availability event");return
		tag_view_event=event.duplicate(true)
	elif event!=tag_view_event or points!=tag_view_tally:
		_fail("a retained game event was counted again");return
	tag_view_tally=points.duplicate()
	tag_view_tick=report.tick
	if not is_instance_valid(tag_label):
		tag_label=Label.new();tag_label.name="FixtureVirtualTagScore";view.add_child(tag_label)
	tag_label.text="Tags %d : %d"%[points[0],points[1]]
	if report.tick in TAG_FENCES:
		var me:=multiplayer.get_unique_id()
		var own:Dictionary=view.native_view(me)
		var target_view:Dictionary=view.native_view(chosen_target)
		var echo:Dictionary={"packet":report.duplicate(true),"team":own.team,"tag_label":tag_label.text,"label_visible":tag_label.is_visible_in_tree(),
			"target_visible":target_view.visible,"target_pose":target_view.pose,"target_epoch":seat_frame.seats[chosen_target].epoch,
			"objective_score":[seat_frame.score.score_team1,seat_frame.score.score_team2]}
		var record:=echo.duplicate(true)
		if record.target_pose!=null:record.target_pose=_xyz(record.target_pose)
		_tag_trace("native_tag_view",{"id":me,"seen":record})
		if rpc_id(1,&"_receive_virtual_tag_echo",echo)!=OK:
			_fail("could not send virtual-tag view receipt")

@rpc("any_peer","call_remote","reliable")
func _receive_virtual_tag_echo(echo:Dictionary)->void:
	if _role!="authority":return
	var id:=multiplayer.get_remote_sender_id()
	var index:int=echo.get("packet",{}).get("tick",0)
	if not _bodies.has(id) or not multiplayer.get_peers().has(id) or not tag_fence_reports.has(index) or tag_fence_echoes[index].has(id):
		_fail("unexpected virtual tag receipt");return
	var score:Dictionary=tag_fence_reports[index]
	var target_state:Dictionary={}
	for row:Dictionary in reports[index].seats:
		if row.peer_id==chosen_target:target_state=row
	var team:=1 if id==chosen_target else 2
	if target_state.is_empty() or echo.packet!=score or echo.team!=team or not echo.label_visible or echo.tag_label!="Tags %d : %d"%[score.tags[0],score.tags[1]] or echo.target_visible!=(target_state.kind!="unavailable") or echo.target_pose!=target_state.pose or echo.target_epoch!=target_state.epoch or echo.objective_score!=[0,0]:
		_fail("native virtual-tag score/availability view disagreed");return
	tag_fence_echoes[index].append(id)
	_tag_trace("score_echo_matched",{"tick":index,"id":id,"count":tag_fence_echoes[index].size(),"tags":score.tags})

func _tag_trace(event:String,details:Dictionary)->void:
	var row:=details.duplicate(true)
	row["event"]=event;row["role"]=_role
	if not row.has("tick"):row["tick"]=_tick
	print("G65 "+JSON.stringify(row))

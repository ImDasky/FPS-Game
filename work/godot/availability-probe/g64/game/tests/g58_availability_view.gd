extends Node3D
## Detached v1 availability projection. The caller provides trusted authority
## data; this is not a network receiver or a new owner of rounds or scoring.
signal score_projected(frame: Dictionary)
const SCHEMA := 1
const MARKER_TOLERANCE_M := 0.002
const AVATAR := preload("res://interactive/relay_remote_avatar.gd")
const KINDS := ["present","unavailable","returned"]

var _round := 0
var _revision := 0
var _next_tick := 0
var _local_id := 0
var _accepted: Dictionary = {}
var _seats_numerical: Array = []
var _state: Dictionary = {}
var _anchors: Dictionary = {}
var _presentations: Dictionary = {}
var _label: Label
var _camera: Camera3D

## Provide the actual frozen G41 roster, before opening this view. Each id,
## team and authored spawn remains immutable for the life of this projection.
func bind(round_id: int, revision: int, first_tick: int, local_id: int, rows: Array) -> bool:
	if _round != 0 or round_id <= 0 or revision <= 0 or first_tick <= 0 or rows.size() != 2 or not is_inside_tree():
		return false
	var accepted: Dictionary = {}
	var teams: Array[int] = []
	for row: Dictionary in rows:
		if typeof(row.get("peer_id")) != TYPE_INT or typeof(row.get("team")) != TYPE_INT or typeof(row.get("spawn")) != TYPE_TRANSFORM3D:
			return false
		var id: int = row.peer_id
		var team: int = row.team
		if id <= 1 or accepted.has(id) or not team in [1,2] or teams.has(team) or not row.spawn.is_finite():
			return false
		teams.append(team)
		accepted[id] = {"team":team,"spawn":row.spawn.origin}
	if not accepted.has(local_id):
		return false
	_accepted=accepted
	_seats_numerical=accepted.keys()
	_seats_numerical.sort()
	_round=round_id;_revision=revision;_next_tick=first_tick;_local_id=local_id
	for id:int in _seats_numerical:
		var anchor:=Node3D.new();anchor.name="PeerView_%d"%id
		add_child(anchor)
		_anchors[id]=anchor
		var view:=AVATAR.new();view.name="DiagnosticAvatar"
		anchor.add_child(view)
		view.build(1 if _accepted[id].team==1 else 0)
		view.hide()
		_presentations[id]=view
	_camera=Camera3D.new()
	(_anchors[_local_id] as Node3D).add_child(_camera)
	_camera.position=Vector3(0,1.55,0)
	_camera.clear_current(false)
	_label=Label.new()
	add_child(_label)
	return true


func apply_frame(packet: Dictionary) -> String:
	if _round<=0:return "unbound"
	if typeof(packet.get("schema"))!=TYPE_INT or packet.schema!=SCHEMA:return "unsupported_schema"
	if typeof(packet.get("round_id"))!=TYPE_INT or typeof(packet.get("roster_revision"))!=TYPE_INT or packet.round_id!=_round or packet.roster_revision!=_revision:return "wrong_round_or_roster"
	if typeof(packet.get("tick"))!=TYPE_INT or packet.tick!=_next_tick:return "unexpected_tick"
	var rows:Variant=packet.get("seats")
	if not rows is Array or rows.size()!=_accepted.size():return "incomplete_roster"

	# Do not mutate actors, camera, or score before validating every row.
	var active_capacity:=[0,0]
	var checked:Dictionary={}
	for row in rows:
		if not row is Dictionary or typeof(row.get("peer_id"))!=TYPE_INT:return "bad_seat"
		var id:int=row.peer_id
		if not _accepted.has(id) or checked.has(id) or typeof(row.get("team"))!=TYPE_INT or row.team!=_accepted[id].team:return "wrong_seat_or_team"
		if typeof(row.get("epoch"))!=TYPE_INT or row.epoch<1 or typeof(row.get("return_tick"))!=TYPE_INT:return "bad_actor_epoch"
		if not row.has("pose") or not row.get("kind") in KINDS:return "bad_availability"
		var state:String=row.kind
		var prior:Dictionary=_state.get("seats",{}).get(id,{})
		if not prior.is_empty() and row.epoch<prior.epoch:return "stale_epoch"

		if state=="unavailable":
			# An unavailable seat has an explicit retained epoch and *no*
			# transform. The due tick is retained until a valid return.
			if row.pose!=null:return "absent_pose"
			if row.return_tick<=packet.tick or prior.is_empty() or row.epoch!=prior.epoch:return "bad_absence"
			if prior.kind=="unavailable" and row.return_tick!=prior.return_tick:return "return_tick_changed"
		else:
			if not row.pose is Vector3 or not row.pose.is_finite() or row.return_tick!=0:return "bad_present_pose"
			if state=="returned":
				if prior.is_empty() or prior.kind!="unavailable":return "unexpected_return"
				if row.epoch<=prior.epoch:return "stale_epoch"
				if packet.tick!=prior.return_tick:return "return_not_due"
				if row.pose.distance_to(_accepted[id].spawn)>MARKER_TOLERANCE_M:return "wrong_return_marker"
			elif prior.is_empty():
				if row.pose.distance_to(_accepted[id].spawn)>MARKER_TOLERANCE_M:return "wrong_initial_marker"
			elif prior.kind=="unavailable":
				return "stale_epoch" if row.epoch<=prior.epoch else "explicit_return_required"
			elif row.epoch!=prior.epoch:
				return "unexpected_epoch"
			active_capacity[_accepted[id].team-1]+=1
		checked[id]=row.duplicate(true)

	var score:Variant=packet.get("score")
	var bad_score:=_score_error(score,packet.tick,active_capacity)
	if not bad_score.is_empty():return bad_score
	_state={"tick":packet.tick,"round_id":_round,"roster_revision":_revision,"seats":checked,"score":score.duplicate(true)}
	_next_tick+=1
	for id:int in _seats_numerical:
		var on:bool=checked[id].kind!="unavailable"
		if on:
			(_anchors[id] as Node3D).global_position=checked[id].pose
		(_presentations[id] as Node3D).visible=on
	if checked[_local_id].kind=="unavailable":
		_camera.clear_current(false)
	else:
		_camera.make_current()
	_label.text="Team %d  |  Score %d : %d  |  %s"%[_accepted[_local_id].team,score.score_team1,score.score_team2,score.objective_phase]
	score_projected.emit(score.duplicate(true))
	return "applied"


func _score_error(score: Variant, tick: int, present: Array) -> String:
	if not score is Dictionary or score.get("round_id")!=_round or score.get("server_tick")!=tick or score.get("session_phase")!="active":
		return "score_route_changed"
	var declared:Array[Dictionary]=[]
	for id:int in _seats_numerical:
		declared.append({"peer_id":id,"team":_accepted[id].team})
	if score.get("teams")!=declared:return "score_teams_changed"
	for field:String in ["winner","holding_team","team1_present","team2_present","hold_ticks","score_team1","score_team2"]:
		if typeof(score.get(field))!=TYPE_INT or score[field]<0:return "bad_score"
	var counts:=[score.team1_present,score.team2_present]
	if counts[0]>present[0] or counts[1]>present[1]:return "unavailable_occupancy"
	if score.winner>2 or score.holding_team>2 or score.score_team1!=int(score.winner==1) or score.score_team2!=int(score.winner==2):
		return "bad_score"
	if score.holding_team>0 and counts[score.holding_team-1]==0:return "unavailable_occupancy"
	var phase:Variant=score.get("objective_phase")
	if phase not in ["neutral","holding","contested","captured"] or ((phase=="captured")!=(score.winner!=0)):
		return "bad_score"
	# Validate route consistency, but do not compute or award a score in the view.
	var exclusive:=1 if counts[0]>0 and counts[1]==0 else (2 if counts[1]>0 and counts[0]==0 else 0)
	if phase=="neutral" and (counts[0]!=0 or counts[1]!=0 or score.holding_team!=0 or score.hold_ticks!=0):return "bad_score_occupancy"
	if phase=="contested" and (counts[0]==0 or counts[1]==0):return "bad_score_occupancy"
	if phase in ["holding","captured"] and (exclusive==0 or score.holding_team!=exclusive or score.hold_ticks==0):return "bad_score_occupancy"
	if phase=="captured" and score.winner!=exclusive:return "bad_score_occupancy"
	return ""


func state_snapshot() -> Dictionary:
	return _state.duplicate(true)


func native_view(peer_id: int) -> Dictionary:
	if not _anchors.has(peer_id):return {}
	var actor:Variant=_state.get("seats",{}).get(peer_id)
	var visible_now:=(_presentations[peer_id] as Node3D).is_visible_in_tree()
	return {"anchor_id":_anchors[peer_id].get_instance_id(),"visible":visible_now,
		"team":_accepted[peer_id].team,"pose":null if not visible_now or actor==null else (_anchors[peer_id] as Node3D).global_position,
		"style":_presentations[peer_id].style,"local_camera_current":_camera.is_current(),
		"hud_text":_label.text,"viewport_id":get_viewport().get_instance_id()}

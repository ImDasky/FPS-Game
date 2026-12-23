extends "res://tests/g65_virtual_tag.gd"
## Source-only native Label proof. Existing objective and tag labels remain
## owned by their existing views, not by this new countdown overlay.
const HUD := preload("res://tests/g69_respawn_hud.gd")
const TICK_HZ := 60
const HUD_FENCES := [1,29,30,40,41,100,101,102,116]

var hud_overlay:CanvasLayer
var final_hud_echoes:Dictionary={}
var saved_absent_projection:Dictionary={}
var saved_absent_clock:Dictionary={}
var samples:int=0
var observed_visible_ticks:int=0
var controls:Array[Dictionary]=[]

func _ready()->void:
	super._ready()
	if not _stopping and Engine.physics_ticks_per_second!=TICK_HZ:
		_fail("clock contract needs the pinned 60 Hz logical authority")

func _on_session_frame(data:Dictionary)->void:
	super._on_session_frame(data)
	if _role=="client" and data.phase=="ACTIVE" and is_instance_valid(view) and hud_overlay==null:
		hud_overlay=HUD.new()
		view.add_child(hud_overlay)
		if not hud_overlay.bind(multiplayer.get_unique_id(),_cached_team,_round_id,TICK_HZ):
			_fail("HUD could not bind the accepted team's local view")

func _physics_process(delta:float)->void:
	if _role=="authority" and _tick in HUD_FENCES and final_hud_echoes.get(_tick,[]).size()!=2:
		return
	super._physics_process(delta)

func _publish_availability(score:Dictionary)->void:
	super._publish_availability(score)
	if _stopping:return
	var clock:Dictionary={"version":1,"round_id":_round_id,"tick":_tick,"tick_hz":Engine.physics_ticks_per_second}
	if _tick in HUD_FENCES:final_hud_echoes[_tick]=[]
	for peer_id in _bodies:
		if rpc_id(peer_id,&"_receive_hud_clock",clock)!=OK:
			_fail("authority fixture clock could not be sent");return

@rpc("authority","call_remote","reliable")
func _receive_hud_clock(clock:Dictionary)->void:
	if _role!="client" or multiplayer.get_remote_sender_id()!=1 or not is_instance_valid(hud_overlay) or not is_instance_valid(view):
		return
	var current:Dictionary=view.state_snapshot()
	var me:=multiplayer.get_unique_id()
	if current.tick!=last_applied_view_tick or current.tick!=tag_view_tick or current.tick!=clock.tick:
		_fail("normal availability, tag, objective and timer are not on the same logical tick");return

	# Local rejected-message controls. These are not network traffic and
	# must never change the widget before the legitimate current projection.
	if me==chosen_target:
		match clock.tick:
			50:
				var stale:=clock.duplicate(true);stale.tick=clock.tick-1
				_reject_timer("stale_clock",stale,current,"stale_or_gap_clock")
			51:
				var elapsed:=current.duplicate(true);elapsed.seats[me].return_tick=clock.tick-1
				_reject_timer("elapsed_clock_cannot_render_negative",clock,elapsed,"elapsed_or_invalid_return_tick")
			52:
				var wrong_team:=current.duplicate(true);wrong_team.seats[me].team=2
				_reject_timer("wrong_team_cannot_replace_label",clock,wrong_team,"team_mismatch")
			100:
				saved_absent_projection=current.duplicate(true)
				saved_absent_clock=clock.duplicate(true)
			102:
				_reject_timer("retired_absence_cannot_revive_timer",saved_absent_clock,saved_absent_projection,"stale_or_gap_clock")
				var reissued:=saved_absent_projection.duplicate(true);reissued.tick=clock.tick
				_reject_timer("retimestamped_old_expiry_cannot_revive_timer",clock,reissued,"elapsed_or_invalid_return_tick")
	if _stopping:return

	if hud_overlay.apply_timing(clock,current)!="applied":
		_fail("valid native HUD projection did not apply");return
	samples+=1
	var overlay:Dictionary=hud_overlay.snapshot()
	var local:Dictionary=view.native_view(me)
	var cam:Camera3D=view.get_viewport().get_camera_3d()
	var expected_remaining:=RETURN_AT-int(clock.tick) if me==chosen_target and clock.tick>=PAUSE_AT and clock.tick<RETURN_AT else 0
	if overlay.team!=_cached_team or overlay.label_visible!=(expected_remaining>0) or overlay.ticks_remaining!=expected_remaining or (_cached_team==2 and (overlay.label!="" or not local.local_camera_current)):
		_fail("wrong team, stale timer or unrelated player's owned camera");return
	if overlay.label_visible:observed_visible_ticks+=1

	if clock.tick in HUD_FENCES:
		var sample:Dictionary={"clock":clock,"overlay":overlay,"owner":me,"camera_current":local.local_camera_current,
			"camera_id":cam.get_instance_id() if is_instance_valid(cam) else 0,
			"normal_hud":local.hud_text,"normal_label_id":view._label.get_instance_id(),
			"tag_label":tag_label.text,"tag_label_id":tag_label.get_instance_id(),
			"rendered_fixture_phase":current.seats[me].kind,"objective_score":[current.score.score_team1,current.score.score_team2],
			"samples":samples,"visible_ticks":observed_visible_ticks}
		_hud_trace("native_hud_readback",sample)
		if rpc_id(1,&"_receive_hud_echo",sample)!=OK:
			_fail("correct native HUD echo could not be sent")

func _reject_timer(name:String,clock:Dictionary,current:Dictionary,expected:String)->void:
	var before:Dictionary=hud_overlay.snapshot()
	var actual:String=hud_overlay.apply_timing(clock,current)
	var after:Dictionary=hud_overlay.snapshot()
	if actual!=expected or before!=after:
		_fail("rejected timer mutated the native HUD");return
	controls.append({"test":name,"result":actual,"unchanged":true})
	_hud_trace("negative_local_timer",{"test":name,"result":actual,"unchanged":true,"previous":before})

@rpc("any_peer","call_remote","reliable")
func _receive_hud_echo(answer:Dictionary)->void:
	if _role!="authority":return
	var id:=multiplayer.get_remote_sender_id()
	var clock:Dictionary=answer.get("clock",{})
	var index:int=clock.get("tick",0)
	if not _bodies.has(id) or not multiplayer.get_peers().has(id) or not final_hud_echoes.has(index) or final_hud_echoes[index].has(id):
		_fail("unexpected native HUD echo");return
	var team:=1 if id==chosen_target else 2
	var active:=id!=chosen_target or index<PAUSE_AT or index>=RETURN_AT
	var remaining:=0 if active else RETURN_AT-index
	var seconds:=0 if active else ceili(float(remaining)/TICK_HZ)
	var label:="" if active else "Team %d · Respawn in %ds"%[team,seconds]
	var wanted_tag:="Tags 0 : 0" if index<PAUSE_AT else "Tags 0 : 1"
	var overlay:Dictionary=answer.get("overlay",{})
	if answer.owner!=id or clock.version!=1 or clock.round_id!=_round_id or clock.tick_hz!=TICK_HZ or overlay.logical_tick!=index or overlay.team!=team or overlay.label!=label or overlay.label_visible==active or overlay.seconds!=seconds or overlay.ticks_remaining!=remaining or answer.camera_current!=active or answer.samples!=index or answer.objective_score!=[0,0] or answer.tag_label!=wanted_tag or not String(answer.normal_hud).begins_with("Team %d  |  Score 0 : 0"%team):
		_fail("native label reply differed from this authority clock and own team");return
	final_hud_echoes[index].append(id)
	_hud_trace("authority_hud_echo",{"id":id,"native_tick":index,"echo_count":final_hud_echoes[index].size()})

func _hud_trace(kind:String,fields:Dictionary)->void:
	var line:=fields.duplicate(true)
	line["event"]=kind;line["role"]=_role
	print("G69 "+JSON.stringify(line))

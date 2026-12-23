extends CanvasLayer
## Detached owner-only overlay. It reads the accepted G58 projection and an
## explicit server clock; it cannot change availability, camera, or either score.
const CLOCK_SCHEMA := 1
var _label:Label
var _me:=0
var _team:=0
var _round:=0
var _rate:=0
var _last_tick:=0
var _state:Dictionary={}

func bind(local_id:int, team:int, round_id:int, authority_tick_hz:int)->bool:
	if _me!=0 or local_id<=1 or team not in [1,2] or round_id<1 or authority_tick_hz<1 or authority_tick_hz>240:
		return false
	_me=local_id;_team=team;_round=round_id;_rate=authority_tick_hz
	layer=4
	_label=Label.new()
	_label.name="RespawnCountdown"
	_label.position=Vector2(24,104)
	_label.add_theme_font_size_override("font_size",26)
	_label.add_theme_color_override("font_color",Color("#f5e5c9"))
	_label.add_theme_color_override("font_shadow_color",Color("#141b1e"))
	_label.add_theme_constant_override("shadow_offset_x",1)
	_label.add_theme_constant_override("shadow_offset_y",2)
	_label.hide()
	add_child(_label)
	return true

func apply_timing(clock:Dictionary, projection:Dictionary)->String:
	if _me==0:return "unbound"
	if typeof(clock.get("version"))!=TYPE_INT or clock.version!=CLOCK_SCHEMA or clock.get("round_id")!=_round or clock.get("tick_hz")!=_rate:return "wrong_clock"
	if typeof(clock.get("tick"))!=TYPE_INT or clock.tick!=_last_tick+1:return "stale_or_gap_clock"
	if projection.get("round_id")!=_round or projection.get("tick")!=clock.tick:return "scoreboard_projection_mismatch"
	var seat:Dictionary=projection.get("seats",{}).get(_me,{})
	if seat.get("team")!=_team:return "team_mismatch"
	var phase:String=seat.get("kind","")
	var remaining:=0
	var seconds:=0
	var line:=""
	if phase=="unavailable":
		if typeof(seat.get("return_tick"))!=TYPE_INT or seat.return_tick<=clock.tick or not seat.has("pose") or seat.pose!=null:
			return "elapsed_or_invalid_return_tick"
		remaining=int(seat.return_tick)-int(clock.tick)
		seconds=ceili(float(remaining)/float(_rate))
		line="Team %d · Respawn in %ds"%[_team,seconds]
	elif phase not in ["present","returned"] or seat.get("return_tick",0)!=0:
		return "invalid_actor_state"
	_last_tick=clock.tick
	_label.text=line
	_label.visible=phase=="unavailable"
	_state={"logical_tick":_last_tick,"team":_team,"mode":"unavailable" if phase=="unavailable" else "active",
		"ticks_remaining":remaining,"seconds":seconds}
	return "applied"

func snapshot()->Dictionary:
	var answer:=_state.duplicate(true)
	answer["label"]=_label.text
	answer["label_visible"]=_label.is_visible_in_tree()
	answer["label_id"]=_label.get_instance_id()
	return answer

extends Node
## Loaded only in a private disposable verification override, never shipping input.
var _host: Node
var _last := 0
var _pending: Dictionary = {}
var _across_round: Dictionary = {}
var _prior_result: Dictionary = {}
var _tested_delayed_input := false
var _command_path := OS.get_environment("RELAY_QA_COMMAND")

func _process(_delta:float) -> void:
	if _command_path.is_empty():return
	if _host==null:
		_host=get_tree().current_scene
		if _host==null:return
		_host.checkpoint_seen_before_receipt.connect(_before_checkpoint_receipt)
		_host.objective_seen_before_receipt.connect(_before_objective_receipt)
	if not FileAccess.file_exists(_command_path):return
	var data:Variant=JSON.parse_string(FileAccess.get_file_as_string(_command_path))
	if not data is Dictionary or int(data.get("seq",0))<=_last:return
	_last=int(data.seq)
	for action:Dictionary in data.get("actions",[]):
		if action.get("type")=="quit":
			_log("quit",{})
			get_tree().quit(0)
			return
		if action.get("type")=="key":
			var code:=OS.find_keycode_from_string(str(action.key))
			var e:=InputEventKey.new();e.physical_keycode=code;e.keycode=code;e.pressed=bool(action.down)
			if action.down and action.get("save_old",false):
				# Capture the genuine held forward intent in its current epoch, then let the real native event travel normally.
				_pending=_host._motion.capture_local_intent(Vector2(0,1))
				_log("hold_one_sample",{"epoch":_pending.get("epoch",0),"round":_host._round_id})
				if _host._round_id==1:
					_across_round=_host._motion.capture_local_intent(Vector2(0,1))
			Input.parse_input_event(e)
		elif action.get("type")=="deliver_later":
			if _host._round_id==2 and not _across_round.is_empty() and _host._phase=="ACTIVE":
				var result:int=_host._motion.send_captured_intent(_across_round)
				_log("round1_intent_delivered_in_round2",{"epoch":_across_round.epoch,"status":result})
				_tested_delayed_input=result==OK
				_across_round.clear()
		elif action.get("type")=="mouse":
			var e:=InputEventMouseMotion.new()
			e.relative=Vector2(float(action.x),float(action.y));e.screen_relative=e.relative
			Input.parse_input_event(e)
		elif action.get("type")=="click":
			var e:=InputEventMouseButton.new();e.button_index=MOUSE_BUTTON_LEFT;e.pressed=true
			Input.parse_input_event(e)
		elif action.get("type")=="aim_other":
			var view:Node3D=_host._view
			var camera:Camera3D=view.camera
			var remote:Node3D=_host._replicas[_host._other_id]
			var dir:=remote.global_position+Vector3.UP*1.1-camera.global_position
			var yaw:=atan2(-dir.x,-dir.z)
			var pitch:=atan2(dir.y,Vector2(dir.x,dir.z).length())
			var event:=InputEventMouseMotion.new()
			event.relative=Vector2(-wrapf(yaw-view.global_rotation.y,-PI,PI)/.0022,-(pitch-camera.rotation.x)/.0022)
			event.screen_relative=event.relative
			Input.parse_input_event(event)
		elif action.get("type")=="look_forward":
			var view:Node3D=_host._view
			var event:=InputEventMouseMotion.new()
			event.relative=Vector2(view.rotation.y/.0022,view.camera.rotation.x/.0022)
			event.screen_relative=event.relative
			Input.parse_input_event(event)
		Input.flush_buffered_events()
	_log("native_actions",{"actions":data.get("actions",[]),"seq":_last})

func _before_checkpoint_receipt(report:Dictionary) -> void:
	if _pending.is_empty():return
	var status:int=_host._motion.send_captured_intent(_pending)
	_log("old_intent_released",{"old":_pending.get("epoch",0),"new":report.local_epoch,"status":status,"round":report.round_id})
	_pending.clear()

func _before_objective_receipt(frame:Dictionary) -> void:
	if frame.round_id==1:
		_prior_result=frame.duplicate(true)
	elif frame.round_id==2 and _tested_delayed_input and not _prior_result.is_empty():
		# Resend one ordinary, correctly formed old result before the real round 2 ACK.
		var status:=_host.rpc_id(1,&"_confirm_result",_prior_result)
		_log("round1_result_delivered_in_round2",{"old_round":_prior_result.round_id,"current_round":frame.round_id,"status":status})

func _log(event:String,fields:Dictionary) -> void:
	var copy:=fields.duplicate(true);copy["event"]=event
	print("G25QA "+JSON.stringify(copy))

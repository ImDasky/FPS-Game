extends Node
## QA-only native state observation; no gameplay call, RPC, input or writes.
var _last_poll := -500
var _identity := ""

func _process(_delta: float) -> void:
	var now := Time.get_ticks_msec()
	if now-_last_poll<200:return
	var game := get_tree().current_scene
	if game==null:return
	var label := game.find_child("RelayStatus",true,false) as Label
	if label==null:return
	_last_poll=now
	print("G34HUD "+JSON.stringify({"time_msec":now,"main":game.scene_file_path,"round_id":game.get("_round_id"),
		"session_phase":game.get("_phase"),"label":label.text,"visible_in_tree":label.is_visible_in_tree(),
		"connected_peer_ids":Array(multiplayer.get_peers())}))

extends Node
## Test-only autoload on a disposable project copy. Observes the actual G07 main scene.
## Synthetic physical-code W/S; never sets player position/velocity or calls movement routines.
var tags: Array[String] = []
var details: Dictionary = {}
var outfile := ""
const W := KEY_W
const S := KEY_S

func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--qa-output="): outfile=arg.substr(12)
	run.call_deferred()

func record(key:String,ok:bool,data:Variant) -> void:
	if not ok: tags.append(key)
	details[key]={"pass":ok,"actual":data}

func key(code:int,down:bool) -> void:
	var e:=InputEventKey.new()
	e.physical_keycode=code; e.keycode=code; e.pressed=down; e.echo=false
	Input.parse_input_event(e)
	Input.flush_buffered_events()

func ticks(n:int)->void:
	for j in range(n): await get_tree().physics_frame

func drive(p:CharacterBody3D,screen:Node3D,code:int,from_z:float,to_z:float,mark_z:Array[float])->Dictionary:
	var sig:="relay_move_forward" if code==W else "relay_move_back"
	var direction:=signf(to_z-from_z)
	var passes:Array[int]=[]
	var executed:=0
	var on_floor:=0
	var drift:=0.
	var did_contact:=false
	var startz:=p.position.z
	var reached:=false
	var action_seen:=false
	key(code,true)
	for t in range(310):
		await get_tree().physics_frame
		executed=t+1
		if Input.is_action_pressed(sig):action_seen=true
		if p.is_on_floor():on_floor+=1
		drift=maxf(drift,absf(p.global_position.x))
		for j in range(p.get_slide_collision_count()):
			var c=p.get_slide_collision(j).get_collider()
			if c==screen or (c and screen.is_ancestor_of(c)):did_contact=true
		if passes.size()<mark_z.size() and direction*(p.position.z-mark_z[passes.size()])>=-.001:
			passes.append(executed)
		if direction*(p.position.z-to_z)>=-.001:
			reached=true; break
	var released_at:=p.position.z
	key(code,false)
	await ticks(14)
	var stopped_at:=p.position.z
	await ticks(12)
	return {"observed_action":action_seen,"ticks_to_goal_or_timeout":executed,"reached":reached,"grounded_ticks":on_floor,"direction":direction,
		"start_z":startz,"released_z":released_at,"stopped_z":stopped_at,"max_x_drift_m":drift,"checkpoints_ticks":passes,
		"touched_screen":did_contact,"stationary_after_braking":absf(stopped_at-p.position.z)<.001 and absf(p.velocity.z)<.001,
		"action_released":not Input.is_action_pressed(sig)}

func end_test() -> void:
	var out={"schema":"relay-g15-assembled-room-input-v1","engine":Engine.get_version_info()["string"],"physics_hz":Engine.physics_ticks_per_second,
		"checks":details,"failed":tags,"result":"PASS" if tags.size()==0 else "FAIL",
		"input_scope":"Native Godot input parse queue with synthetic physical-keycode W/S on headless driver. Not OS input, human interaction, actual keyboard/controller, display or netcode."}
	if not outfile.is_absolute_path() or FileAccess.file_exists(outfile):
		push_error("Use fresh --qa-output=/absolute/report"); get_tree().quit(4); return
	var f=FileAccess.open(outfile,FileAccess.WRITE)
	if not f: push_error("Cannot write QA output"); get_tree().quit(4);return
	f.store_line(JSON.stringify(out,"\t",true));f.close()
	print("G15_NATIVE ",out.result," ",tags)
	get_tree().quit(0 if tags.is_empty() else 2)

func run()->void:
	await ticks(12)
	var game=get_tree().current_scene
	record("actual_configured_main",game and game.scene_file_path=="res://pilot/relay_pilot.tscn",str(game.scene_file_path) if game else "missing")
	if not game: end_test();return
	var p=game.get_node_or_null("RelayPlayer") as CharacterBody3D
	var stage=game.get_node_or_null("RelaySlice") as Node3D
	record("live_player_physics_enabled",p and p.is_physics_processing() and p.local_input_enabled,true if p and p.is_physics_processing() else false)
	if not p or not stage: end_test(); return
	var markers=stage.get_node_or_null("Markers")
	var screen=stage.get_node_or_null("LowScreen") as Node3D
	var src=markers.get_node_or_null("StartCenter") as Marker3D
	var dst=markers.get_node_or_null("EndCenter") as Marker3D
	var cam=get_viewport().get_camera_3d() as Camera3D
	record("actual_player_camera",cam and p.is_ancestor_of(cam) and absf(cam.global_position.y-p.global_position.y-1.55)<.001,str(cam.get_path()) if cam else "missing")
	record("root_started_at_center",p.global_position.distance_to(src.global_position)<.01 and p.is_on_floor(),str(p.global_position))
	record("route_and_witness",absf(src.position.z-9)<.001 and absf(dst.position.z+3.1)<.001 and absf(screen.position.z-4.31)<.005,
		{"from_z":src.position.z,"screen_z":screen.position.z,"facade_world_z":0,"to_z":dst.position.z})
	var fw=await drive(p,screen,W,src.global_position.z,dst.global_position.z,[screen.position.z,0.0,dst.global_position.z])
	record("W_through_three_checkpoints",fw.observed_action and fw.reached and fw.checkpoints_ticks.size()==3 and fw.max_x_drift_m<.025 and not fw.touched_screen and fw.grounded_ticks==fw.ticks_to_goal_or_timeout,fw)
	record("W_release_brakes",fw.stationary_after_braking and fw.action_released,fw.stopped_z)
	# Only run reverse leg if actual forward travel occurred; never teleport to fake it.
	if fw.reached:
		var bw=await drive(p,screen,S,dst.global_position.z,src.global_position.z,[0.0,screen.position.z,src.global_position.z])
		record("S_back_through_three_checkpoints",bw.observed_action and bw.reached and bw.checkpoints_ticks.size()==3 and bw.max_x_drift_m<.025 and not bw.touched_screen and bw.grounded_ticks==bw.ticks_to_goal_or_timeout,bw)
		record("S_release_brakes",bw.stationary_after_braking and bw.action_released,bw.stopped_z)
	end_test()

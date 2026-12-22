extends SceneTree
## Independent Relay review harness. In-memory fixture controls only, never edits the level.
## Call with: godot --headless --fixed-fps 60 --path PROJECT --script res://qa/relay_slice_probe.gd -- --out=/absolute/new/report.json
const ROUTE_START := 9.0
const ROUTE_END := -3.1
const FX_H := 1.70
const FX_BOTTOM := 0.035
const TICK := 1.0/60.0
var results: Dictionary = {}
var failures: Array[String] = []
var out_path := ""
var stage: Node3D
var screen: Node3D
var player_asset: PackedScene

func _initialize() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="): out_path = arg.substr(6)
	call_deferred("run")

func check(label: String, ok: bool, detail: Variant = null) -> void:
	results[label] = {"pass":ok, "observed":detail}
	if not ok: failures.append(label)

func finish() -> void:
	var report := {"schema":"relay-g06-independent-godot-v1","runner":Engine.get_version_info()["string"],
	"physics_ticks_per_second":Engine.physics_ticks_per_second,
	"result":"PASS" if failures.is_empty() else "FAIL", "failed_checks":failures,"checks":results,
	"scope":"Headless collision/CharacterBody review of a derived local scene. Not a playtest, production scale, human navigation sign-off, performance or multiplayer evidence."}
	var serial := JSON.stringify(report, "\t", true)
	if out_path.is_absolute_path() and not FileAccess.file_exists(out_path):
		var f := FileAccess.open(out_path, FileAccess.WRITE)
		if f: f.store_line(serial); f.close()
		else: push_error("Cannot write QA report"); quit(4); return
	else: push_error("Pass a fresh --out=/absolute/path/file.json"); quit(4); return
	print("G06_REPLAY ", report.result, " checks=",results.size()," failures=",failures)
	quit(0 if failures.is_empty() else 2)

func v3(v:Vector3) -> Array:
	return [v.x,v.y,v.z]

func sync_physics() -> void:
	for _i in range(3): await physics_frame

func ray(from:Vector3,to:Vector3) -> Dictionary:
	var q:=PhysicsRayQueryParameters3D.create(from,to)
	q.hit_from_inside=true
	var hit:=stage.get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty(): return {"hit":false}
	var node = hit.collider
	return {"hit":true, "path":str(stage.get_path_to(node)), "x":hit.position.x, "y":hit.position.y, "z":hit.position.z,
			"on_screen":screen.is_ancestor_of(node) or screen==node}

func capsule_sample(x:float,r:float,reverse:bool=false) -> Dictionary:
	var shape:=CapsuleShape3D.new()
	shape.radius=r; shape.height=FX_H
	var z0:float=ROUTE_END if reverse else ROUTE_START
	var z1:float=ROUTE_START if reverse else ROUTE_END
	var q:=PhysicsShapeQueryParameters3D.new()
	q.shape=shape; q.margin=0; q.transform=Transform3D(Basis(),Vector3(x,FX_H/2+FX_BOTTOM,z0))
	var space:=stage.get_world_3d().direct_space_state
	var start_overlap:=space.intersect_shape(q,3).size()
	q.motion=Vector3(0,0,z1-z0)
	var cast:=space.cast_motion(q)
	if cast.size()!=2: return {"valid":false,"blocked":false}
	return {"valid":start_overlap==0,"start_overlaps":start_overlap, "radius":r, "x":x,
		"reverse":reverse, "safe_fraction":cast[0],"unsafe_fraction":cast[1], "blocked":cast[0]<0.999}
		
func walk(x:float,reverse:bool=false,steps:int=480) -> Dictionary:
	var z0:float=ROUTE_END if reverse else ROUTE_START
	var z1:float=ROUTE_START if reverse else ROUTE_END
	var p = player_asset.instantiate()
	p.set("local_input_enabled",false)
	stage.add_child(p)
	p.set_physics_process(false)
	p.position=Vector3(x,0.02,z0)
	p.rotation=Vector3.ZERO
	await sync_physics()
	var dropped:=false
	var x_drift:=0.
	var min_y:=999.
	var max_y:=-999.
	var touched_screen:=false
	var last_ground:=false
	var moving_ground_ticks:=0
	var ticks:=0
	var reached:=false
	var motion_axis:=Vector2(0,-1 if reverse else 1)
	for i in range(steps):
		await physics_frame
		p.step_motion(TICK,motion_axis)
		var pos:Vector3=p.global_position
		ticks=i+1
		last_ground=p.is_on_floor()
		min_y=minf(min_y,pos.y); max_y=maxf(max_y,pos.y)
		if last_ground: moving_ground_ticks+=1
		x_drift=maxf(x_drift,absf(pos.x-x))
		for j in range(p.get_slide_collision_count()):
			var hit = p.get_slide_collision(j).get_collider()
			if hit!=null and (screen==hit or screen.is_ancestor_of(hit)): touched_screen=true
		if pos.y < -.5: dropped=true; break
		if (reverse and pos.z>=z1-0.03) or (not reverse and pos.z<=z1+0.03):
			reached=true; break
	var final:Vector3=p.global_position
	p.free()
	await sync_physics()
	return {"start_x":x,"reverse":reverse,"ticks":ticks,"reached":reached,"dropped":dropped,"grounded_ticks":moving_ground_ticks,
	"last_ground":last_ground,"max_x_drift_m":x_drift,"minimum_feet_y_m":min_y,"maximum_feet_y_m":max_y,"touched_screen":touched_screen,"end_m":v3(final)}

func run() -> void:
	if out_path.is_empty(): finish(); return
	Engine.physics_ticks_per_second=60
	var stage_asset=load("res://scenes/relay_slice.tscn")
	player_asset=load("res://player/relay_player.tscn")
	check("resources_load",stage_asset is PackedScene and player_asset is PackedScene)
	if not results.resources_load["pass"]: finish(); return
	stage=stage_asset.instantiate()
	root.add_child(stage)
	await sync_physics()
	screen=stage.get_node_or_null("LowScreen")
	check("screen_present",is_instance_valid(screen))
	if not screen: finish(); return
	var ends={"StartLeft":Vector3(-.6,0,ROUTE_START),"StartRight":Vector3(.6,0,ROUTE_START),
			  "EndLeft":Vector3(-.6,0,ROUTE_END),"EndRight":Vector3(.6,0,ROUTE_END)}
	for id in ends:
		var m=stage.get_node_or_null("Markers/"+id)
		check("marker_"+id,m is Node3D and m.global_position.distance_to(ends[id])<.001,
			v3(m.global_position) if m is Node3D else "missing")
	var probe_player=player_asset.instantiate()
	check("player_contract",probe_player is CharacterBody3D and probe_player.has_method("step_motion"))
	probe_player.free()
	if not results.player_contract["pass"]: finish(); return
	for r in [.18,.30]:
		for left_right in [-.6,0.,.6]:
			for reverse in [false,true]:
				var hit:=capsule_sample(left_right,r,reverse)
				var expected:bool=r>.2 and left_right>.5
				var key:="sweep_x%.2f_r%.2f_%s" % [left_right,r,"reverse" if reverse else "forward"]
				check(key,hit.valid and hit.blocked==expected,hit)
	var right_ray:=ray(Vector3(.6,.885,ROUTE_START),Vector3(.6,.885,ROUTE_END))
	check("stock_thin_ray_clear",not right_ray.hit,right_ray)
	var witness:=ray(Vector3(.60,.330,4.452),Vector3(1.2,.330,4.452))
	check("stock_outer_witness",witness.hit and witness.on_screen and absf(witness.x-.793)<.004,witness)
	for stripe in [-.6,0.0]:
		for rev in [false,true]:
			var good:=await walk(stripe,rev)
			check("walk_stock_x%.1f_%s" % [stripe,"reverse" if rev else "forward"],
				good.reached and not good.dropped and good.last_ground and good.max_x_drift_m<.025 and not good.touched_screen,good)
	var wide:=await walk(.6,false)
	check("walk_contact_outer_not_clear",wide.touched_screen and (not wide.reached or wide.max_x_drift_m>.025) and not wide.dropped,wide)
	# Planted blocker: the unchanged stock body is moved in memory only.
	var stock_pos:=screen.position
	screen.position.x=0.0
	await sync_physics()
	var planted:=capsule_sample(0,.30)
	var planted_ray:=ray(Vector3(0,.33,ROUTE_START),Vector3(0,.33,ROUTE_END))
	var planted_walk:=await walk(0,false,270)
	check("planted_center_blocker",planted.valid and planted.blocked and planted_ray.hit and planted_ray.on_screen and
		planted_walk.touched_screen and (not planted_walk.reached or planted_walk.max_x_drift_m>.025),
		{"ray":planted_ray,"sweep":planted,"walk":planted_walk})
	screen.position=stock_pos
	await sync_physics()
	# Remove actual support in memory and restore it, to check grounded-motion assertions detect a broken level.
	var support:=ray(Vector3(0,1.4,ROUTE_START),Vector3(0,-1,ROUTE_START))
	check("stock_floor_hit_before_control",support.hit and absf(support.y)<.05,support)
	if support.hit:
		var ground_obj=stage.get_node(NodePath(support.path))
		var before_mask:int=ground_obj.collision_layer
		ground_obj.collision_layer=0
		await sync_physics()
		var no_floor:=await walk(0,false,120)
		check("planted_missing_floor",no_floor.dropped and not no_floor.reached,no_floor)
		ground_obj.collision_layer=before_mask
		await sync_physics()
		var restored:=await walk(0,false)
		check("final_restored_walk",restored.reached and restored.last_ground and not restored.dropped and restored.max_x_drift_m<.025,restored)
	stage.free()
	finish()

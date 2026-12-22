extends Node
## PLANTED diagnostic only. Insert one inert collision box into the disposable authority
## world. Does not own sessions, accept input, send any RPC, manipulate bodies or score.
var _block: StaticBody3D
var _first_hit := 0
var _contacts := 0
var _ids: Dictionary = {}
var _latest_feet := Vector3.ZERO
var _logged_at := 0

func _ready() -> void:
	var role := OS.get_environment("G22_ROLE")
	if role != "authority":
		set_physics_process(false)
		return
	get_tree().node_added.connect(_node_added)
	_stage.call_deferred()

func _node_added(n: Node) -> void:
	if not (n is CharacterBody3D and n.name.begins_with("Peer_")):
		return
	var id := int(str(n.name).trim_prefix("Peer_"))
	_ids[id] = n
	n.tree_exiting.connect(func(): _ids.erase(id), CONNECT_ONE_SHOT)

func _emit(kind: String, fields: Dictionary) -> void:
	var row := fields.duplicate()
	row["event"] = kind
	print("G22BLOCK " + JSON.stringify(row))

func _stage() -> void:
	if get_tree().current_scene == null:
		await get_tree().process_frame
	_stage_box()

func _stage_box() -> void:
	var world := get_tree().current_scene
	if world == null or world.scene_file_path != "res://receiving/relay_game.tscn":
		push_error("G22 planted control requires exact default scene")
		get_tree().quit(5)
		return
	_block=StaticBody3D.new()
	_block.name="QABlockedRouteOnly"
	_block.position=Vector3(0,1.4,1.3)
	_block.collision_layer=1
	_block.collision_mask=0
	var volume := BoxShape3D.new()
	volume.size=Vector3(2.2,2.8,.2)
	var shape:=CollisionShape3D.new()
	shape.shape=volume
	_block.add_child(shape)
	world.add_child(_block)
	_emit("mounted",{"scene":world.scene_file_path,"location":[0,1.4,1.3],"box":[2.2,2.8,.2],"layer":1})

func _physics_process(_dt: float) -> void:
	if not is_instance_valid(_block):return
	for id in _ids:
		var p: CharacterBody3D = _ids[id]
		var sample := false
		for i in p.get_slide_collision_count():
			if p.get_slide_collision(i).get_collider() == _block: sample=true
		if not sample:continue
		_contacts+=1
		_latest_feet=p.global_position
		if _first_hit==0:_first_hit=Engine.get_physics_frames()
		if _contacts==1 or _contacts-_logged_at>=30:
			_logged_at=_contacts
			_emit("contact",{"id":id,"count":_contacts,"first_frame":_first_hit,"frame":Engine.get_physics_frames(),
				"feet":[_latest_feet.x,_latest_feet.y,_latest_feet.z],"grounded":p.is_on_floor()})

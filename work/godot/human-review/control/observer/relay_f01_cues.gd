extends Node
## Private F01 supervisor overlay. Never load in the default project.
## The only writes are visibility of the four existing goal-corner visuals
## and one known neutral HUD line. No networking, geometry or scene swaps.
const MAIN := "res://receiving/relay_game.tscn"
const DIRECTED := "Reach the marked zone beyond the doors."
const GENERIC := "Find and hold the objective."
const GOAL := NodePath("RelaySlice/Markers/EndCenter")

var _flag_path := OS.get_environment("RELAY_F01_CUE_FLAG")
var _corners: Array[MeshInstance3D] = []
var _initial_visible: Array[bool] = []
var _goal: Marker3D
var _hud: Label
var _last_logged := ""
var _switch := 0


func _ready() -> void:
	# The file is under the supervisor's private output directory. No public
	# or keyboard controls; receiver authority never gets this variable.
	set_process(not _flag_path.is_empty() and OS.get_cmdline_user_args().has("--role=client"))
	process_priority = -20


func _process(_delta: float) -> void:
	var scene := get_tree().current_scene
	if scene == null:
		return
	if scene.scene_file_path != MAIN:
		_fault("This overlay is for the exact receiving main only.")
		return
	if _goal == null:
		if not _bind_display(scene):
			_fault("Pinned receiving cues do not match; no writes applied.")
			return
	var hidden := FileAccess.file_exists(_flag_path)
	var mode := "concealed" if hidden else "guided"
	var camera := get_viewport().get_camera_3d()
	var frame: Variant = scene.get("_goal_frame")
	var neutral: bool = frame is Dictionary and frame.get("session_phase") == "active" and frame.get("objective_phase") == "neutral"
	var guided_line := _hud.text.contains(DIRECTED)
	var hidden_line := _hud.text.contains(GENERIC)
	if not neutral or camera == null or camera.name != "FirstPersonCamera" or not camera.is_current():
		_set_corner_mask(hidden)
		return
	if not guided_line and not hidden_line:
		# The state may have moved ahead of HUD assignment in the first frame.
		return
	var refreshing := mode != _last_logged or guided_line == hidden
	if not refreshing:
		return
	var before := _witness(scene, camera, frame)
	var hud_before := _hud.text
	var visible_before := _visibility()
	_set_corner_mask(hidden)
	if hidden and guided_line:
		_hud.text = _hud.text.replace(DIRECTED, GENERIC)
	elif not hidden and hidden_line:
		_hud.text = _hud.text.replace(GENERIC, DIRECTED)
	var after := _witness(scene, camera, scene.get("_goal_frame"))
	if before != after:
		_fault("The world, active camera or authoritative frame changed during a cue toggle.")
		return
	_last_logged = mode
	_switch += 1
	print("G31_CUES " + JSON.stringify({"event": "spot", "mode": mode, "sequence": _switch,
		"main": MAIN, "before": before, "after": after, "cue_ids": _cue_ids(),
		"visibility_before": visible_before, "visibility_after": _visibility(),
		"hud_before": hud_before, "hud_after": _hud.text}, "", true, true))


func _bind_display(scene: Node) -> bool:
	var marker := scene.get_node_or_null(GOAL) as Marker3D
	if marker == null or not marker.global_position.is_equal_approx(Vector3(0, 0, -3.1)):
		return false
	var prospective: Array[MeshInstance3D] = []
	var known := [Vector3(-.65, .012, -.55), Vector3(-.65, .012, .55),
		Vector3(.65, .012, -.55), Vector3(.65, .012, .55)]
	var covered: Array[int] = []
	for child: Node in marker.get_children():
		var cue := child as MeshInstance3D
		if cue == null or not cue.mesh is BoxMesh or not cue.visible or cue.get_child_count() != 0:
			return false
		if not (cue.mesh as BoxMesh).size.is_equal_approx(Vector3(.14, .009, .14)):
			return false
		var matched := -1
		for i in range(known.size()):
			if cue.position.is_equal_approx(known[i]):
				matched = i
				break
		if matched == -1 or covered.has(matched):
			return false
		covered.append(matched)
		prospective.append(cue)
	if prospective.size() != 4:
		return false
	var labels: Array[Label] = []
	for layer: Node in scene.get_children():
		if layer is CanvasLayer:
			var label := layer.get_node_or_null("RelayStatus") as Label
			if label != null:
				labels.append(label)
	if labels.size() != 1:
		return false
	_goal = marker
	_hud = labels[0]
	_corners = prospective
	for item: MeshInstance3D in _corners:
		_initial_visible.append(item.visible)
	return true


func _set_corner_mask(hidden: bool) -> void:
	for i in range(_corners.size()):
		var show := not hidden and _initial_visible[i]
		if _corners[i].visible != show:
			_corners[i].visible = show


func _visibility() -> Array[bool]:
	var states: Array[bool] = []
	for cue in _corners:
		states.append(cue.visible)
	return states


func _cue_ids() -> Array[int]:
	var ids: Array[int] = []
	for cue in _corners:
		ids.append(cue.get_instance_id())
	return ids


func _witness(scene: Node, camera: Camera3D, objective_frame: Dictionary) -> Dictionary:
	var shell := scene.get_node("RelaySlice")
	var collisions: Array = []
	for node: Node in shell.find_children("*", "CollisionShape3D", true, false):
		var collider := node as CollisionShape3D
		var body := collider.get_parent() as CollisionObject3D
		var extents: Variant = (collider.shape as BoxShape3D).size if collider.shape is BoxShape3D else null
		collisions.append([str(shell.get_path_to(collider)), str(collider.global_transform),
			collider.disabled, collider.shape.get_class(), str(extents), body.collision_layer, body.collision_mask])
	var meshes: Array = []
	for node: Node in shell.find_children("*", "MeshInstance3D", true, false):
		var visual := node as MeshInstance3D
		meshes.append([str(shell.get_path_to(visual)), str(visual.global_transform),
			str(visual.mesh.get_aabb()), "cue" if _corners.has(visual) else str(visual.visible)])
	return {"goal_id": _goal.get_instance_id(), "goal_transform": str(_goal.global_transform),
		"collision_sha256": JSON.stringify(collisions).sha256_text(), "collision_count": collisions.size(),
		"geometry_sha256_except_cue_visibility": JSON.stringify(meshes).sha256_text(), "mesh_count": meshes.size(),
		"camera_id": camera.get_instance_id(), "camera_path": str(camera.get_path()),
		"camera_transform": str(camera.global_transform), "camera_fov": camera.fov,
		"camera_projection": camera.projection, "objective_frame": objective_frame.duplicate(true)}


func _fault(reason: String) -> void:
	set_process(false)
	print("G31_CUES " + JSON.stringify({"event": "fault", "reason": reason}))
	get_tree().quit(7)

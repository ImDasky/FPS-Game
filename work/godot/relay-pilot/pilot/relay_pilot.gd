extends Node3D
## Pilot harness, not a complete match or accepted gate.
@onready var player := $RelayPlayer as CharacterBody3D

func _ready() -> void:
	var entry := get_node_or_null("RelaySlice/Markers/StartCenter") as Marker3D
	if entry == null:
		push_error("Relay pilot scene must provide Markers/StartCenter")
		get_tree().quit(2)
		return
	player.global_transform = entry.global_transform
	if "--pilot-smoke" in OS.get_cmdline_user_args():
		_run_smoke.call_deferred()

func _run_smoke() -> void:
	for i in range(45):
		await get_tree().physics_frame
	var camera := get_viewport().get_camera_3d()
	var grounded := player.is_on_floor()
	var valid_view := is_instance_valid(camera) and player.is_ancestor_of(camera)
	print("RELAY_PILOT_SMOKE " + JSON.stringify({"grounded": grounded, "valid_view": valid_view, "position": str(player.global_position)}))
	get_tree().quit(0 if grounded and valid_view else 3)

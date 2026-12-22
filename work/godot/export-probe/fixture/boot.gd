extends Node

const CALIBRATION := preload("res://calibration.svg")

func _ready() -> void:
	var payload := FileAccess.get_file_as_string("res://probe_payload.txt").strip_edges()
	if payload != "fps-godot-export-probe-v1" or CALIBRATION.get_size() != Vector2(8, 4):
		push_error("G11 exported dependencies did not round-trip")
		get_tree().quit(1)
		return
	print("G11_BOOT=", JSON.stringify({
		"payload": payload,
		"texture_px": [CALIBRATION.get_width(), CALIBRATION.get_height()],
		"version": Engine.get_version_info().string,
		"commit": Engine.get_version_info().hash,
		"editor": OS.has_feature("editor"),
		"template": OS.has_feature("template"),
		"debug": OS.has_feature("debug"),
		"release": OS.has_feature("release")
	}))
	get_tree().quit(0)

extends Node3D
## Separate operator-opened review scene. The stock default still points to stock_preview.tscn.
const Architecture := preload("res://visual/optional_architecture.gd")
const NestedWindow := preload("res://visual/optional_nested_window.gd")
var active_swap: NestedWindow.Swap

func _ready() -> void:
	if Architecture.install($RelaySlice) == null:
		push_error("Review requires the unmodified G14 visual architecture.")
		return
	active_swap = NestedWindow.install($RelaySlice)
	if active_swap == null:
		push_error("G84 window review found no exact receiving batch; retained stock.")

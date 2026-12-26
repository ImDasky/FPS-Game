@tool
extends Node3D
# Detached exhibit only. No player input, animation, powered mechanism or gameplay.
func _ready() -> void:
 var pivot=get_node_or_null("OpenBay/DoorHingePivot") as Node3D
 if pivot:pivot.rotation.y=deg_to_rad(-72.)

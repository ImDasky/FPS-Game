extends Node3D
@export var confirm_surface_wet:bool=true
func _ready()->void:
 var effect:=get_node("Neris") as Node3D
 effect.set_wet_pair(get_node("OriginalCast/CastAppearanceMarker").global_position,get_node("WetReceiver").global_position,Vector3.UP,confirm_surface_wet)
 if not confirm_surface_wet:get_node("WetReceiver/ActualTopOfWater").visible=false

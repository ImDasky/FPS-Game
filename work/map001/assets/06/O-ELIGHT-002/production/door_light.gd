extends Node3D
const TARGET_LOCAL=Vector3(-.62,-2.37,.90)
func _ready():aim_default()
func aim_default():$Lamp.look_at(to_global(TARGET_LOCAL),Vector3.UP)
func toggle_owned(owned:bool,on:bool)->bool:
 if not owned:return false
 $Lamp.visible=on;return true

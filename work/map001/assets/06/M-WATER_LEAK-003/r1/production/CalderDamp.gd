@tool
extends Node3D
## Fictional detached damp discoloration only. Does not alter actual donor or gameplay/physics.
@export var effect_enabled:bool=false:
	set(v):
		effect_enabled=v
		if is_node_ready():_sync()
@export_range(0.,1.,.01) var strength:float=.65:
	set(v):
		strength=clampf(v,0.,1.)
		if is_node_ready():_sync()
@export var fade_distances_m:Vector2=Vector2(10,24):
	set(v):
		var a=clampf(v.x,1,50)
		fade_distances_m=Vector2(a,clampf(v.y,a+1,60))
		if is_node_ready():_sync()
var _mats:Array[ShaderMaterial]=[]
func _ready():
	for mesh in [$WallSkin,$PavingSkin]:
		var m=mesh.material_override.duplicate() as ShaderMaterial
		mesh.material_override=m
		_mats.append(m)
	_sync()
func _sync():
	if _mats.size()!=2:return
	for i in range(2):
		var node=get_child(i) as MeshInstance3D
		node.visible=effect_enabled and strength>0.0
		node.visibility_range_end=fade_distances_m.y+1.0
		_mats[i].set_shader_parameter("strength",strength)
		_mats[i].set_shader_parameter("fade_m",fade_distances_m)

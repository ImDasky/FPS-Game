@tool
extends Node3D
## Geometry exists on the native child MeshInstance3Ds even before the scene enters a tree.
@export_range(0.,3.,.01) var level=.8:
 set(v):
  level=clampf(v,0.,3.)
  if is_inside_tree():set_level_now()
func _ready():set_level_now()
func set_level_now():
 var n=get_node_or_null("OpalBackprint") as MeshInstance3D
 if n and n.material_override is ShaderMaterial:n.material_override.set_shader_parameter("illumination",level)

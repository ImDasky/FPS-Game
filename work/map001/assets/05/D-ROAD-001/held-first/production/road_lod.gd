extends Node3D
const ROAD=preload("res://MAT_URB_Asphalt033.tres")
func meshes(n:Node)->Array[MeshInstance3D]:
 var found:Array[MeshInstance3D]=[]
 if n is MeshInstance3D: found.append(n)
 for c in n.get_children(): found.append_array(meshes(c))
 return found
func _ready():
 var shared_bounds=AABB(Vector3(0,-.003,-4),Vector3(8,.005,4))
 for m in meshes($Near):
  m.material_override=ROAD
  m.custom_aabb=shared_bounds
  m.visibility_range_end=20.0
 for m in meshes($Far):
  m.material_override=ROAD
  m.custom_aabb=shared_bounds
  m.visibility_range_begin=20.0

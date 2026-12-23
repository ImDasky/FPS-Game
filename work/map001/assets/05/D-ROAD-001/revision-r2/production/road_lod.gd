extends Node3D
const ROAD=preload("res://MAT_URB_Asphalt033.tres")
const DETAIL=preload("res://MAT_URB_AsphaltDetail.tres")
func meshes(n:Node)->Array[MeshInstance3D]:
 var found:Array[MeshInstance3D]=[]
 if n is MeshInstance3D: found.append(n)
 for c in n.get_children():found.append_array(meshes(c))
 return found
func _ready():
 var shared_bounds=AABB(Vector3(0,-.0035,-4),Vector3(8,.005,4))
 for m in meshes($Near):
  m.set_surface_override_material(0,ROAD)
  m.set_surface_override_material(1,DETAIL)
  m.custom_aabb=shared_bounds
  m.visibility_range_end=20.0
 for m in meshes($Far):
  m.set_surface_override_material(0,ROAD)
  m.custom_aabb=shared_bounds
  m.visibility_range_begin=20.0

extends Node3D
const BASE=preload("res://MAT_URB_Sidewalk_ConcreteShared.tres")
const JOINT=preload("res://MAT_URB_Sidewalk_Joint.tres")
func meshes(n:Node)->Array[MeshInstance3D]:
 var found:Array[MeshInstance3D]=[]
 if n is MeshInstance3D:found.append(n)
 for c in n.get_children():found.append_array(meshes(c))
 return found
func _ready():
 var bounds=AABB(Vector3(.2,-.030001,-4),Vector3(1.800001,.131,4))
 for m in meshes($Near):
  m.set_surface_override_material(0,BASE)
  m.set_surface_override_material(1,JOINT)
  m.custom_aabb=bounds
  m.visibility_range_end=20.0
 for m in meshes($Far):
  m.set_surface_override_material(0,BASE)
  m.set_surface_override_material(1,JOINT)
  m.custom_aabb=bounds
  m.visibility_range_begin=20.0

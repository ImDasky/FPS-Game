extends Node3D
func meshes(n:Node)->Array[MeshInstance3D]:
 var r:Array[MeshInstance3D]=[]
 if n is MeshInstance3D:r.append(n)
 for c in n.get_children():r.append_array(meshes(c))
 return r
func _ready():
 var common=AABB(Vector3(-.54,0,-.36),Vector3(1.08,.745,.72))
 for m in meshes($Near):
  m.custom_aabb=common;m.visibility_range_end=8.0
 for m in meshes($Far):
  m.custom_aabb=common;m.visibility_range_begin=8.0

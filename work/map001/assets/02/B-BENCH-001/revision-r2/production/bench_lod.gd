extends Node3D
func meshes(n:Node)->Array[MeshInstance3D]:
 var a:Array[MeshInstance3D]=[]
 if n is MeshInstance3D:a.append(n)
 for c in n.get_children():a.append_array(meshes(c))
 return a
func _ready():
 var common=AABB(Vector3(-.88,0,-.311),Vector3(1.76,.82745,.646))
 for m in meshes($Near):m.custom_aabb=common;m.visibility_range_end=10.
 for m in meshes($Far):m.custom_aabb=common;m.visibility_range_begin=10.

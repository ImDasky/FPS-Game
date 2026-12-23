extends Node3D
const MAT=preload("res://MAT_URB_GrateHost.tres")
func meshes(n:Node)->Array[MeshInstance3D]:
 var out:Array[MeshInstance3D]=[]
 if n is MeshInstance3D:out.append(n)
 for c in n.get_children():out.append_array(meshes(c))
 return out
func _ready():
 for m in meshes($Host):m.set_surface_override_material(0,MAT)

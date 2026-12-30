extends Node3D
const CONCRETE=preload("res://brackendale/Brackendale_Concrete_Local.tres")
func _ready()->void:
 for t in ["Near","Far"]:
  for m:MeshInstance3D in get_node(t).find_children("*","MeshInstance3D",true,false):
   m.set_surface_override_material(0,CONCRETE)
   m.visibility_range_begin=15. if t=="Far" else 0.
   m.visibility_range_end=15. if t=="Near" else 0.
   m.custom_aabb=AABB(Vector3(-.175,-.0001,-1.0001),Vector3(.350,.448,1.0002))
   m.gi_mode=GeometryInstance3D.GI_MODE_STATIC

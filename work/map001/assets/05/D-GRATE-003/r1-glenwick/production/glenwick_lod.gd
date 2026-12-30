extends Node3D
const CAST=preload("res://MAT_URB_Sidewalk_ConcreteShared.tres")
const JOINT=preload("res://MAT_URB_Sidewalk_Joint.tres")
const ZINC=preload("res://MAT_URB_Zinc_Weathered_001.tres")
func _ready()->void:
 var real_bounds=AABB(Vector3(.1999,-.0301,-4.0001),Vector3(1.8002,.1313,4.0002))
 for tier in ["Near","Far"]:
  for m:MeshInstance3D in get_node(tier).find_children("*","MeshInstance3D",true,false):
   var n=String(m.name)
   m.set_surface_override_material(0,ZINC if n.begins_with("GrilleZinc") else (JOINT if n.begins_with("ReceiverWalkJoint") else CAST))
   m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
   m.custom_aabb=real_bounds
   m.visibility_range_begin=20. if tier=="Far"else 0.
   m.visibility_range_end=20. if tier=="Near"else 0.

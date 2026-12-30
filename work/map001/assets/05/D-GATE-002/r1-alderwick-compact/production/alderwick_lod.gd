extends Node3D
const STONESEAT=preload("res://alderwick/finish/MAT_Alderwick_StoneSeat.tres")
const FRAMEMETAL=preload("res://alderwick/finish/MAT_Alderwick_FrameMetal.tres")
const CIVICORNAMENT=preload("res://alderwick/finish/MAT_Alderwick_CivicOrnament.tres")

func _ready()->void:
 for t in ["Near","Far"]:
  for m:MeshInstance3D in get_node(t).find_children("*","MeshInstance3D",true,false):
   var n=String(m.name)
   m.set_surface_override_material(0,STONESEAT if n.begins_with("StoneSeat") else (FRAMEMETAL if n.begins_with("FrameMetal") else CIVICORNAMENT))
   m.visibility_range_begin=18. if t=="Far" else 0.
   m.visibility_range_end=18. if t=="Near" else 0.
   m.custom_aabb=AABB(Vector3(-0.80,0,-0.13),Vector3(1.60,2.74,0.26))
   m.gi_mode=GeometryInstance3D.GI_MODE_STATIC

extends Node3D
const ORIGINAL_MORTAR=preload("res://MAT_URB_Curb_Joint.tres")
func _ready()->void:
 for m:MeshInstance3D in find_children("*","MeshInstance3D",true,false):
  m.set_surface_override_material(0,ORIGINAL_MORTAR)
  m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
  # 84 small triangles total, one shared instance for both R1 tiers; no extra collision, because R1 actual curb already has the precise continuous physical collision profile.

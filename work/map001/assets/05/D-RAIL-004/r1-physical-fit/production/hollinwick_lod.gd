extends Node3D
const TUBE=preload("res://MAT_URB_Zinc_Weathered_001.tres")
const CAST=preload("res://hollinwick/materials/HollinwickCastFittingZinc.tres")
const HARD=preload("res://hollinwick/materials/HollinwickHardwareZinc.tres")
func _ready()->void:
 var near_mesh={}
 for tier in ["Near","Far"]:
  for m:MeshInstance3D in get_node(tier).find_children("*","MeshInstance3D",true,false):
   var n=String(m.name);var role="CastFittingZinc" if n.begins_with("CastFittingZinc")else("HardwareZinc"if n.begins_with("HardwareZinc")else"TubeZinc")
   for i in m.mesh.get_surface_count():m.set_surface_override_material(i,TUBE if role=="TubeZinc"else(CAST if role=="CastFittingZinc"else HARD))
   m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
   if tier=="Near":
    near_mesh[role]=m;m.visibility_range_end=16.0
   else:
    m.visibility_range_begin=16.0
    if near_mesh.has(role):
     var a:MeshInstance3D=near_mesh[role];var bb=a.mesh.get_aabb().merge(m.mesh.get_aabb());a.custom_aabb=bb;m.custom_aabb=bb

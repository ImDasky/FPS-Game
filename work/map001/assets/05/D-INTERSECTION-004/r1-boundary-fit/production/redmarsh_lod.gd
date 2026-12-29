extends Node3D
const ROAD=preload("res://MAT_URB_Asphalt033.tres")
const CURB=preload("res://MAT_URB_Curb_Limestone.tres")
const WALK=preload("res://MAT_URB_Sidewalk_ConcreteShared.tres")
const CJ=preload("res://MAT_URB_Curb_Joint.tres")
const WJ=preload("res://MAT_URB_Sidewalk_Joint.tres")
func _ready()->void:
 var near_mesh={}
 for tier in ["Near","Far"]:
  for m:MeshInstance3D in get_node(tier).find_children("*","MeshInstance3D",true,false):
   var n=String(m.name)
   if n.contains("Asphalt"):m.set_surface_override_material(0,ROAD)
   elif n.contains("Curb"):
    m.set_surface_override_material(0,CURB);m.set_surface_override_material(1,CJ)
   elif n.contains("Walk"):
    m.set_surface_override_material(0,WALK);m.set_surface_override_material(1,WJ)
   m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
   if tier=="Near":
    near_mesh[n]=m;m.visibility_range_end=22.0
   else:
    m.visibility_range_begin=22.0
    if near_mesh.has(n):
     var o:MeshInstance3D=near_mesh[n];var g=o.mesh.get_aabb().merge(m.mesh.get_aabb());m.custom_aabb=g;o.custom_aabb=g

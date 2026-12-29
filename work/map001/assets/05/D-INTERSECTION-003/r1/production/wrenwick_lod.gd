extends Node3D
const ASPHALT=preload("res://wrenwick/MAT_URB_WrenwickRegisteredAsphalt.tres")
const STONE=preload("res://MAT_URB_Curb_Limestone.tres")
const CAST=preload("res://MAT_URB_Sidewalk_ConcreteShared.tres")
const CJ=preload("res://MAT_URB_Curb_Joint.tres")
const SJ=preload("res://MAT_URB_Sidewalk_Joint.tres")
func _ready()->void:
 var near_meshes={}
 for tier in ["Near","Far"]:
  for m:MeshInstance3D in get_node(tier).find_children("*","MeshInstance3D",true,false):
   var name_txt=String(m.name)
   if name_txt.contains("Asphalt"):m.set_surface_override_material(0,ASPHALT)
   elif name_txt.contains("Curb"):
    m.set_surface_override_material(0,STONE);m.set_surface_override_material(1,CJ)
   elif name_txt.contains("Walk"):
    m.set_surface_override_material(0,CAST);m.set_surface_override_material(1,SJ)
   m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
   if tier=="Near":near_meshes[name_txt]=m;m.visibility_range_end=22.
   else:
    m.visibility_range_begin=22.
    if near_meshes.has(name_txt):
     var n:MeshInstance3D=near_meshes[name_txt]
     var common=n.mesh.get_aabb().merge(m.mesh.get_aabb());n.custom_aabb=common;m.custom_aabb=common

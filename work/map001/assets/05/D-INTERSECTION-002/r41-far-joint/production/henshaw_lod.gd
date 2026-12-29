extends Node3D
const ROAD=preload("res://henshaw/MAT_URB_HenshawRegisteredAsphalt.tres")
const STONE=preload("res://MAT_URB_Curb_Limestone.tres")
const DECK=preload("res://MAT_URB_Sidewalk_ConcreteShared.tres")
const CJ=preload("res://MAT_URB_Curb_Joint.tres")
const TACTILE=preload("res://henshaw/MAT_URB_HenshawTactileConcrete.tres")
const SJ=preload("res://MAT_URB_Sidewalk_Joint.tres")
func _ready()->void:
 for tier in ["Near","Far"]:
  var group:Node3D=get_node("SourceGeometry/"+tier)
  for mi:MeshInstance3D in group.find_children("*","MeshInstance3D",true,false):
   var n=String(mi.name)
   if n.begins_with("LevelCrossing") or n=="Crossing" or mi.mesh.resource_name.begins_with("LevelCrossing"):mi.set_surface_override_material(0,ROAD)
   elif n.begins_with("HewnCurb"):
    mi.set_surface_override_material(0,STONE);mi.set_surface_override_material(1,CJ)
   elif n.begins_with("CastLanding"):
    mi.set_surface_override_material(0,DECK);mi.set_surface_override_material(1,SJ)
   elif n.begins_with("TactilePad"):mi.set_surface_override_material(0,TACTILE)
   mi.gi_mode=GeometryInstance3D.GI_MODE_STATIC
   # Same whole 16×16m authored AABB on each: all four corners switch with the central road.
   if n.begins_with("TactilePad"):
    mi.custom_aabb=mi.mesh.get_aabb()
    if tier=="Near":mi.visibility_range_end=12.
    else:mi.visibility_range_begin=12.
   else:
    mi.custom_aabb=AABB(Vector3(-8,-.25,-8),Vector3(16,.40,16))
    if tier=="Near":mi.visibility_range_end=24.
    else:mi.visibility_range_begin=24.

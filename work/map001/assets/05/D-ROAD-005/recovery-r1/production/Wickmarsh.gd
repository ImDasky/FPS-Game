@tool
extends Node3D
## Original authored meshes, not untextured boxes. Common bounds synchronize LOD for the original roadway, four castings and the recessed joint bed. No change to controller, routing or networking.
const MATS={
 "Asphalt": preload("res://MAT_URB_Asphalt033.tres"),
 "AsphaltDetail": preload("res://MAT_URB_AsphaltDetail.tres"),
 "CastFace": preload("res://wickmarsh/MAT_URB_WickmarshCastFace.tres"),
 "DarkBed": preload("res://wickmarsh/MAT_URB_WickmarshDarkBed.tres")}
func _ready()->void:
 for tier in ["Near","Far"]:
  var sub=get_node(tier);var parts=sub.find_children("*","MeshInstance3D",true,false)
  if sub is MeshInstance3D:parts.push_front(sub)
  for m:MeshInstance3D in parts:
   m.custom_aabb=AABB(Vector3(0,-.06,-4),Vector3(8,.065,4));m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
   m.visibility_range_end=20.0 if tier=="Near" else 0.0;m.visibility_range_begin=20.0 if tier=="Far" else 0.0
   for n in range(m.mesh.get_surface_count()):
    var key=m.mesh.surface_get_material(n).resource_name
    if not MATS.has(key):push_error("Unknown Wickmarsh registered material "+key);continue
    m.set_surface_override_material(n,MATS[key])

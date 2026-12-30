extends Node3D
const DECORATIVECURVE=preload("res://hawthornfold/finish/MAT_Hawthornfold_DecorativeCurve.tres")
const FORMEDJOINTANDENDEDGES=preload("res://hawthornfold/finish/MAT_Hawthornfold_FormedJointAndEndEdges.tres")
const MOUNTINGCLIPANDPADS=preload("res://hawthornfold/finish/MAT_Hawthornfold_MountingClipAndPads.tres")
func _ready()->void:
 for t in ["Near","Far"]:
  for m:MeshInstance3D in get_node(t).find_children("*","MeshInstance3D",true,false):
   var n=String(m.name)
   m.set_surface_override_material(0, DECORATIVECURVE if n.begins_with("DecorativeCurve") else (FORMEDJOINTANDENDEDGES if n.begins_with("FormedJointAndEndEdges") else MOUNTINGCLIPANDPADS))
   m.visibility_range_begin=12. if t=="Far" else 0.
   m.visibility_range_end=12. if t=="Near" else 0.
   m.custom_aabb=AABB(Vector3(-.70,-.07,0),Vector3(1.18,.36,.13))
   m.gi_mode=GeometryInstance3D.GI_MODE_STATIC

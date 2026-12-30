extends "res://hawthornfold/hawthornfold_lod.gd"
const R2_DECORATIVECURVE=preload("res://hawthornfold_r2/finish/MAT_Hawthornfold_R2_DecorativeCurve.tres")
const R2_FORMEDJOINTANDENDEDGES=preload("res://hawthornfold_r2/finish/MAT_Hawthornfold_R2_FormedJointAndEndEdges.tres")
const R2_MOUNTINGCLIPANDPADS=preload("res://hawthornfold_r2/finish/MAT_Hawthornfold_R2_MountingClipAndPads.tres")

func _ready()->void:
 super._ready()
 for t in ["Near","Far"]:
  for m:MeshInstance3D in get_node(t).find_children("*","MeshInstance3D",true,false):
   var n=String(m.name)
   m.set_surface_override_material(0,R2_DECORATIVECURVE if n.begins_with("DecorativeCurve") else(R2_FORMEDJOINTANDENDEDGES if n.begins_with("FormedJointAndEndEdges") else R2_MOUNTINGCLIPANDPADS))

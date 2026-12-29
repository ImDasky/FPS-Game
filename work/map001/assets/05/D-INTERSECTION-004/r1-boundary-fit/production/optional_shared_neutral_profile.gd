extends Node3D
@export var apply_shared_neutral_profile:bool=true
const PROFILE={
 "res://MAT_URB_Curb_Limestone.tres": preload("res://shared_briarmere_r21/BriarmereR2_Limestone.tres"),
 "res://MAT_URB_Sidewalk_ConcreteShared.tres": preload("res://shared_briarmere_r21/BriarmereR2_CastSlab.tres"),
 "res://MAT_URB_Curb_Joint.tres": preload("res://shared_briarmere_r21/BriarmereR2_CurbJoint.tres"),
 "res://MAT_URB_Sidewalk_Joint.tres": preload("res://shared_briarmere_r21/BriarmereR2_WalkJoint.tres"),
}
func _ready()->void:
 if not apply_shared_neutral_profile:return
 for root_node in [$Junction,$EntryNeighbor,$ExitNeighbor,$ObliqueNeighbor]:
  for m:MeshInstance3D in root_node.find_children("*","MeshInstance3D",true,false):
   for j in range(m.mesh.get_surface_count()):
    var old=m.get_surface_override_material(j)
    if old and PROFILE.has(old.resource_path):m.set_surface_override_material(j,PROFILE[old.resource_path])

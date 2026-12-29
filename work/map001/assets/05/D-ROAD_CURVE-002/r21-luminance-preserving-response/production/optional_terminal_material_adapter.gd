extends Node3D
@export var apply_matching_terminal_materials:bool=true
const VARIANTS={
 "res://MAT_URB_Curb_Limestone.tres": preload("res://briarmere/materials/BriarmereR2_Limestone.tres"),
 "res://MAT_URB_Sidewalk_ConcreteShared.tres": preload("res://briarmere/materials/BriarmereR2_CastSlab.tres"),
 "res://MAT_URB_Curb_Joint.tres": preload("res://briarmere/materials/BriarmereR2_CurbJoint.tres"),
 "res://MAT_URB_Sidewalk_Joint.tres": preload("res://briarmere/materials/BriarmereR2_WalkJoint.tres"),
}
func _ready()->void:
 if not apply_matching_terminal_materials:return
 for receiver in [$EntryNeighbor,$ExitNeighbor]:
  for m:MeshInstance3D in receiver.find_children("*","MeshInstance3D",true,false):
   for i in range(m.mesh.get_surface_count()):
    var original=m.get_surface_override_material(i)
    if original and VARIANTS.has(original.resource_path):
     m.set_surface_override_material(i,VARIANTS[original.resource_path])

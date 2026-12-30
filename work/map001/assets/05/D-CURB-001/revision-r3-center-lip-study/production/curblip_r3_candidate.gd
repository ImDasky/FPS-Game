@tool
extends "res://curb_lod.gd"
## Visual-only targeted original internal mortar candidate. Original physics shape, node transforms, outer joins and all source material references retained.
const CORRECTED=[preload("res://curb-lip-r3/D-CURB-001-R3Candidate-Near.glb"),preload("res://curb-lip-r3/D-CURB-001-R3Candidate-Far.glb")]
func _ready()->void:
 for i in range(2):
  var tier=["Near","Far"][i]
  var existing=meshes(get_node(tier))
  var packed:Node3D=CORRECTED[i].instantiate()
  var actual=meshes(packed)
  if existing.size()!=1 or actual.size()!=1:
   push_error("Wrong original curb visual or exact corrected source")
   packed.free()
   return
  existing[0].mesh=actual[0].mesh
  packed.free()
 super._ready()

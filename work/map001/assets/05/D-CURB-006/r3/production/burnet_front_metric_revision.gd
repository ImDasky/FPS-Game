@tool
extends "../../r1/production/burnet_repaired_granite.gd"
## The original R1 collision, fitted repair, materials, joint and LOD thresholds remain the authority.
const FRONT_MESHES := [preload("OldWorkedGranite-Near.obj"), preload("OldWorkedGranite-Far.obj")]
func _ready() -> void:
    super._ready()
    ($Near/OriginalGranite as MeshInstance3D).mesh = FRONT_MESHES[0]
    ($Far/OriginalGranite as MeshInstance3D).mesh = FRONT_MESHES[1]

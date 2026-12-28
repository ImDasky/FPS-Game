@tool
extends "../../r3/production/burnet_front_metric_revision.gd"
## Only the actual shallow mortar returns are new. No new collision or duplicate stone/material.
@export var include_recessed_returns := true
const POINTING_MESHES := [preload("PointedRepairReturns-Near.obj"), preload("PointedRepairReturns-Far.obj")]
func _ready()->void:
    super._ready()
    if include_recessed_returns:
        for i in 2:
            setpart(get_node("Near" if i==0 else "Far"),"RecessedMortarReturns",POINTING_MESHES[i],MORTAR,i)

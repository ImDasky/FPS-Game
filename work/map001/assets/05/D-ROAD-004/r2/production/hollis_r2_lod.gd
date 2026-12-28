@tool
extends Node3D
const ROAD = preload("res://MAT_URB_Asphalt033.tres")
const DETAIL = preload("res://MAT_URB_AsphaltDetail.tres")
const TREAD = preload("res://hollis/HollisTread.tres")
const BED = preload("res://hollis/RepairAggregate.tres")
const RECEIVER = preload("res://map001_merrow/MAT_URB_Merrow_SharedIron.tres")
func mesh_nodes(node:Node)->Array[MeshInstance3D]:
    var out:Array[MeshInstance3D]=[]
    if node is MeshInstance3D: out.append(node as MeshInstance3D)
    for c in node.get_children():out.append_array(mesh_nodes(c))
    return out
func _ready()->void:
    # Shared center across all submeshes and LODs. Use the known whole module, rather than each small receiver's own centre.
    var bounds = AABB(Vector3(0,-.04,-4),Vector3(8,.055,4))
    for tier in ["Near","Far"]:
        for m in mesh_nodes(get_node(tier)):
            var k=String(m.name)
            var surface = ROAD if k=="ExistingRoad" else DETAIL if k=="ExistingAsphaltMicrodetail" else BED if k=="RepairBed" else TREAD if k.ends_with("Tread") else RECEIVER
            m.set_surface_override_material(0,surface)
            m.custom_aabb = bounds
            if tier=="Near":m.visibility_range_end=20.
            else:m.visibility_range_begin=20.

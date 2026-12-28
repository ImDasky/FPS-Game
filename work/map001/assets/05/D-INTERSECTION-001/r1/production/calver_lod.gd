@tool
extends Node3D
const ROAD=preload("res://MAT_URB_Asphalt033.tres")
const STONE=preload("res://MAT_URB_Curb_Limestone.tres")
const KERF=preload("res://MAT_URB_Curb_Joint.tres")
const WALK=preload("res://MAT_URB_Sidewalk_ConcreteShared.tres")
const JOINT=preload("res://MAT_URB_Sidewalk_Joint.tres")
func mesh_nodes(o:Node)->Array[MeshInstance3D]:
    var rr:Array[MeshInstance3D]=[]
    if o is MeshInstance3D:rr.append(o as MeshInstance3D)
    for c in o.get_children():rr.append_array(mesh_nodes(c))
    return rr
func _ready()->void:
    var lookup={}
    for t in ["Near","Far"]:
        for m in mesh_nodes(get_node(t)):
            var k=String(m.name)
            m.set_surface_override_material(0,ROAD if k=="Carriageway" else STONE if k.ends_with("CurbBody") else KERF if k.ends_with("CurbJoint") else WALK if k.ends_with("WalkBody") else JOINT)
            if t=="Near":m.visibility_range_end=20.
            else:m.visibility_range_begin=20.
            if not lookup.has(k):lookup[k]=[]
            lookup[k].append(m)
    for k in lookup:
        var pair=lookup[k]
        if pair.size()!=2:push_error("Unpaired Calver role "+k);continue
        var b:AABB=pair[0].mesh.get_aabb().merge(pair[1].mesh.get_aabb())
        pair[0].custom_aabb=b;pair[1].custom_aabb=b

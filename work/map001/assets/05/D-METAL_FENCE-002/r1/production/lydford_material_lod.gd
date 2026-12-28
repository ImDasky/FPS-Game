@tool
extends Node3D
@export var terminal_only:=false
const POWDER=preload("res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres")
const ZINC=preload("res://MAT_URB_Zinc_Weathered_001.tres")
func descendants(root_node:Node)->Array[MeshInstance3D]:
    var arr:Array[MeshInstance3D]=[]
    for c in root_node.get_children():
        if c is MeshInstance3D:arr.append(c)
        arr.append_array(descendants(c))
    return arr
func _ready()->void:
    var pairs={}
    for i in 2:
        var layer=$Near if i==0 else $Far
        var span=layer.find_child("Span",true,false)
        if span==null:push_error("D-METAL_FENCE-002 missing original span");return
        if terminal_only:
            if Engine.is_editor_hint():span.visible=false
            else:
                span.get_parent().remove_child(span);span.free()
        for m in descendants(layer):
            if m.mesh.get_surface_count()!=1:push_error("D-METAL_FENCE-002 unexpected source surface");return
            var native_mat=m.mesh.surface_get_material(0)
            if not native_mat or not native_mat.resource_name in ["Powder","Zinc"]:push_error("Lydford source material not recognized");return
            m.material_override=ZINC if native_mat.resource_name=="Zinc" else POWDER
            if i==0:m.visibility_range_begin=0;m.visibility_range_end=12.
            else:m.visibility_range_begin=12.;m.visibility_range_end=110.
            # Zero interval overlap: both tiers test the identical merged bounds in their shared local basis.
            m.visibility_range_begin_margin=0.;m.visibility_range_end_margin=0.
            var k=String(m.name)
            if not pairs.has(k):pairs[k]=[]
            pairs[k].append(m)
    for k in pairs:
        var p=pairs[k]
        if p.size()!=2:push_error("Unpaired Lydford LOD "+k);return
        var box:AABB=p[0].mesh.get_aabb().merge(p[1].mesh.get_aabb())
        p[0].custom_aabb=box;p[1].custom_aabb=box

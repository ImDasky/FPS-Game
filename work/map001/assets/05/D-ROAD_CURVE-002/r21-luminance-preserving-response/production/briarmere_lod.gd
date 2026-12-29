extends Node3D
const PROVIDED = {
    "Asphalt": preload("res://MAT_URB_Asphalt033.tres"),
    "AsphaltDetail": preload("res://MAT_URB_AsphaltDetail.tres"),
    "Limestone": preload("res://briarmere/materials/BriarmereR2_Limestone.tres"),
    "CurbJoint": preload("res://briarmere/materials/BriarmereR2_CurbJoint.tres"),
    "CastSlab": preload("res://briarmere/materials/BriarmereR2_CastSlab.tres"),
    "WalkJoint": preload("res://briarmere/materials/BriarmereR2_WalkJoint.tres"),
}
func meshes(node: Node) -> Array[MeshInstance3D]:
    var result:Array[MeshInstance3D]=[]
    for child in node.get_children():
        if child is MeshInstance3D:result.append(child)
        result.append_array(meshes(child))
    return result
func _ready() -> void:
    var by_role={}
    for layer in [$Near,$Far]:
        for m in meshes(layer):
            var key=String(m.name)
            if not by_role.has(key):by_role[key]=[]
            by_role[key].append(m)
            for i in m.mesh.get_surface_count():
                var stock=m.mesh.surface_get_material(i)
                if stock==null or not PROVIDED.has(stock.resource_name):push_error("Missing Briarmere source material role: "+key);continue
                m.set_surface_override_material(i,PROVIDED[stock.resource_name])
            if layer==$Near:m.visibility_range_end=20.
            else:m.visibility_range_begin=20.
    for key in by_role:
        var items=by_role[key]
        if items.size()==2:
            var bounds:AABB=items[0].mesh.get_aabb().merge(items[1].mesh.get_aabb())
            items[0].custom_aabb=bounds;items[1].custom_aabb=bounds

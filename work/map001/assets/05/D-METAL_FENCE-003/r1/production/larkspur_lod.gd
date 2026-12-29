extends Node3D
const COAT=preload("res://larkspur/materials/LarkspurRailEnamel.tres")
const WELD=preload("res://larkspur/materials/LarkspurWeldEnamel.tres")
const ZINC=preload("res://larkspur/materials/LarkspurExposedZinc.tres")
func _ready()->void:
 var near_mesh={}
 for tier in ["Near","Far"]:
  for mesh:MeshInstance3D in get_node(tier).find_children("*","MeshInstance3D",true,false):
   var text=String(mesh.name)
   var role="WeldEnamel" if text.begins_with("WeldEnamel") else ("ZincHardware" if text.begins_with("ZincHardware") else "RailEnamel")
   for i in mesh.mesh.get_surface_count():
    mesh.set_surface_override_material(i,COAT if role=="RailEnamel" else(WELD if role=="WeldEnamel"else ZINC))
   mesh.gi_mode=GeometryInstance3D.GI_MODE_STATIC
   if tier=="Near":near_mesh[role]=mesh;mesh.visibility_range_end=14.
   else:
    mesh.visibility_range_begin=14.
    if near_mesh.has(role):
     var m:MeshInstance3D=near_mesh[role];var bounds=m.mesh.get_aabb().merge(mesh.mesh.get_aabb());m.custom_aabb=bounds;mesh.custom_aabb=bounds

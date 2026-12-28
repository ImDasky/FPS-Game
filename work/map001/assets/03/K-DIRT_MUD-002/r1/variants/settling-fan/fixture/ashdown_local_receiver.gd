extends Node
## Explicit per-instance visual adapter for one verified Map001 D-SIDEWALK-005 local instance.
## It never writes a donor resource/scene to disk, modifies physics, or silently overlays original and alternate opaque soil. Reversible.
var _host:Node3D
var _old:Dictionary={}
var _insert:Node3D
var _memo:Dictionary={}
func take_visible_faces(donor:ArrayMesh)->ArrayMesh:
 var n=donor.get_instance_id()
 if _memo.has(n):return _memo[n]
 if donor.get_surface_count()!=4 or donor.get_blend_shape_count()!=0:return null
 # Native ArrayMesh duplication retains the original encoded vertex/normal/UV/tangent streams.
 # Calling surface_get_arrays()+add_surface_from_arrays() would re-quantize two streams per surface.
 for i in 3:
  if donor.surface_get_primitive_type(i)!=Mesh.PRIMITIVE_TRIANGLES:return null
 var safe:ArrayMesh=donor.duplicate(false) as ArrayMesh
 if not safe or safe==donor or safe.get_surface_count()!=4:return null
 safe.surface_remove(3)
 safe.resource_name="Ashdown visual receiver (exact original three structural surfaces)"
 _memo[n]=safe;return safe
func bind(target:Node3D,fill:PackedScene)->Error:
 if is_instance_valid(_host):return ERR_ALREADY_IN_USE
 if not is_instance_valid(target)or not fill:return ERR_INVALID_PARAMETER
 if not target.is_inside_tree()or not target.has_node("Near")or not target.has_node("Far")or not target.has_node("ActualGround/SoilAndStoneNotSolidLid"):return ERR_UNCONFIGURED
 var script:Script=target.get_script();if not script or script.resource_path.get_file()!="urban_planting_bay.gd":return ERR_INVALID_DATA
 var originals:Dictionary={};var newly:Dictionary={}
 for t in ["Near","Far"]:
  var node:MeshInstance3D=target.get_node(t);var a:ArrayMesh=node.mesh
  if not a or a.get_surface_count()!=4 or a.surface_get_material(3)!=target.get("soil_material"):return ERR_INVALID_DATA
  var c=take_visible_faces(a);if not c:return ERR_INVALID_DATA
  originals[t]=a;newly[t]=c
 var item=fill.instantiate()
 if not item is Node3D or item.get_meta("asset_id","")!="K-DIRT_MUD-002" or not item.find_children("*","CollisionObject3D").is_empty():item.free();return ERR_INVALID_DATA
 _old=originals;_host=target;_insert=item;_insert.name="AshdownOptionalSurface";_insert.position=Vector3(.425,0,-.515)
 for t in ["Near","Far"]:_host.get_node(t).mesh=newly[t]
 _host.add_child(_insert);return OK
func unbind()->Error:
 if not is_instance_valid(_host):return ERR_UNCONFIGURED
 for t in ["Near","Far"]:_host.get_node(t).mesh=_old[t]
 if is_instance_valid(_insert):_host.remove_child(_insert);_insert.free()
 _host=null;_insert=null;_old.clear();_memo.clear();return OK
func _exit_tree()->void:
 if is_instance_valid(_host) and _host.is_inside_tree(): unbind()

extends SceneTree
func _initialize():call_deferred("go")
func go():
 var a=load("res://assets/map001/architecture/A-WALL-012/Westbrook/PF_URB_WestbrookVentilatedServiceFacade_012.tscn").instantiate()
 var b=load("res://assets/map001/architecture/A-WALL-012/Westbrook/OptionalPowder/PF_URB_WestbrookOptionalPowderFacade_012.tscn").instantiate()
 var bad=[];var roles={};var unchanged=0;var changed=[];var equal_buffers=0
 for m in a.get_node("Visual").get_children():
  var n=b.get_node("Visual/"+str(m.name));var ca=(m.mesh==n.mesh and m.transform==n.transform and m.visibility_range_begin==n.visibility_range_begin and m.visibility_range_end==n.visibility_range_end)
  if not ca:bad.append(str(m.name)+" source mesh or transform/LOD")
  var ar=m.mesh.surface_get_arrays(0);var br=n.mesh.surface_get_arrays(0)
  for i in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TANGENT,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_INDEX]:
   if ar[i]==br[i]:equal_buffers+=1
   else:bad.append(str(m.name)+" array "+str(i))
  if m.material_override==n.material_override:unchanged+=1
  else:changed.append(str(m.name))
  roles[m.name]={"same_resource_geometry_transform_lod":ca,"triangles":ar[Mesh.ARRAY_INDEX].size()/3,"original_material":m.material_override.resource_path,"new_material":n.material_override.resource_path}
 var ca=a.get_node("ClosedPlayerEnvelope/ClosedWall");var cb=b.get_node("ClosedPlayerEnvelope/ClosedWall");var c_same=(ca.shape==cb.shape and ca.shape.size==Vector3(4,3,.25) and ca.transform==cb.transform)
 if not c_same:bad.append("closed original collider")
 if changed!=["CassetteNear","CassetteFar"] or unchanged!=11 or equal_buffers!=65:bad.append("scoped material assignments")
 a.free();b.free();var data={"unchanged_mesh_roles":13,"exact_native_array_comparisons":equal_buffers,"unchanged_original_materials":unchanged,"changed_cassette_only":changed,"original_closed_collider_same_shape_resource_and_transform":c_same,"roles":roles,"failures":bad};var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(data,"  ")+"\n");f.close();print("WESTBROOK_SCOPE ",equal_buffers," arrays; changed ",changed," original collider ",c_same," failures ",bad);quit(0 if bad.is_empty() else 2)

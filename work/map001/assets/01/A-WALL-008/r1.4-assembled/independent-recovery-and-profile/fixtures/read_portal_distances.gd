extends SceneTree
## Reads both actual native tiers for measured at-distance geometry comparison. No GPU, simulated screenshots or fabricated draw calls.
func _initialize():read_faces.call_deferred()
func read_faces():
 var out=OS.get_cmdline_user_args()[0];DirAccess.make_dir_recursive_absolute(out)
 var asset=load("res://assets/map001/architecture/A-WALL-008/PF_URB_WicklowRecessedApartmentEntry_008.tscn").instantiate();root.add_child(asset);await process_frame
 var rows=[]
 for lod in ["Near","Far"]:
  for n in asset.get_node(lod).get_children()+[asset.get_node("WicklowThreshold/"+lod)]:
   var p=n.mesh.get_faces();assert(not p.is_empty());var w=PackedVector3Array()
   for v in p:w.append(n.global_transform*v)
   var name="Threshold" if n.name==lod else str(n.name);var file=lod+"-"+name+".f32";var f=FileAccess.open(out+"/"+file,FileAccess.WRITE);f.store_buffer(w.to_byte_array());f.close()
   rows.append({"tier":lod,"role":name,"native_triangles":p.size()/3,"file":file,"authored_begin_m":n.visibility_range_begin,"authored_end_m":n.visibility_range_end,"world_bounds":str(n.global_transform*n.mesh.get_aabb())})
 var f=FileAccess.open(out+"/LOD-native-index.json",FileAccess.WRITE);f.store_string(JSON.stringify(rows,"  ")+"\n");f.close();print("WICKLOW actual native tier roles: ",rows.size());quit()

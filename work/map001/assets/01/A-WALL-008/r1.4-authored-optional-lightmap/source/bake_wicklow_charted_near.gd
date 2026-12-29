extends SceneTree
## Build the optional two corrected near resources without ever modifying primary source positions,
## UV0, normals, tangents, index sequence, shadow geometry, existing branches or game integration.
const prefix="res://assets/map001/architecture/A-WALL-008/"
func _initialize():call_deferred("run")
func abort(msg:String):printerr(msg);quit(9)
func run():
 var args=OS.get_cmdline_user_args();var plans=args[0];var dest=prefix+"WicklowOptionalLightmaps/"
 DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dest))
 var records={}
 for role in ["RakedHeadstoneCourse","SegmentedStoneDoorReveals"]:
  var m=load(prefix+"SM_URB_Wicklow"+role+"_008.obj") as ArrayMesh;var a=m.surface_get_arrays(0);var g=FileAccess.open(plans+"/"+role+".uv2plan",FileAccess.READ);var n=g.get_32();var ni=g.get_32();var w=g.get_32();var h=g.get_32()
  var map=g.get_buffer(4*n).to_int32_array();var secondary=g.get_buffer(8*n).to_vector2_array();var ix=g.get_buffer(4*ni).to_int32_array();assert(g.get_position()==g.get_length());g.close()
  var nv=a[Mesh.ARRAY_VERTEX] as PackedVector3Array;var original_ids=a[Mesh.ARRAY_INDEX] as PackedInt32Array
  if nv.size()!=n or ix!=original_ids:abort("Exact underlying placement/primary order is not retained: "+role);return
  for i in n:
   if map[i]!=i:abort("Physical vertex identity changed: "+role);return
  var append=a.duplicate();append[Mesh.ARRAY_TEX_UV2]=secondary;var provisional=ArrayMesh.new();provisional.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,append)
  var packed=provisional.get("_surfaces");var old=m.get("_surfaces")
  if packed.size()!=1 or old.size()!=1 or (int(old[0].format)^int(packed[0].format))!=(1<<Mesh.ARRAY_TEX_UV2):abort("Unexpected Godot vertex format without known verified mapping");return
  if packed[0].vertex_data.size()!=old[0].vertex_data.size() or packed[0].index_data!=old[0].index_data:abort("Unknown original packed vertex layout");return
  packed[0].vertex_data=old[0].vertex_data;packed[0].name="Wicklow original "+role+" | exact mapped manufactured chart"
  var result=ArrayMesh.new();result.set("_surfaces",packed);result.resource_name="Wicklow "+role+" | original signed data + UV2";result.lightmap_size_hint=Vector2i(w,h)
  if m.shadow_mesh:
   var sm=ArrayMesh.new();sm.set("_surfaces",m.shadow_mesh.get("_surfaces"));result.shadow_mesh=sm
  var out=dest+"SM_URB_Wicklow"+role+"Charted_008.res";var ec=ResourceSaver.save(result,out,ResourceSaver.FLAG_COMPRESS)
  if ec!=OK:abort("Could not save "+out);return
  var cold=ResourceLoader.load(out,"ArrayMesh",ResourceLoader.CACHE_MODE_IGNORE) as ArrayMesh;var b=cold.surface_get_arrays(0);var primary={}
  for table in [[Mesh.ARRAY_VERTEX,"position"],[Mesh.ARRAY_NORMAL,"normal"],[Mesh.ARRAY_TANGENT,"tangent"],[Mesh.ARRAY_TEX_UV,"uv0"],[Mesh.ARRAY_INDEX,"ordered_indices"]]:
   primary[table[1]]=a[table[0]].to_byte_array()==b[table[0]].to_byte_array()
  for k in primary:if not primary[k]:abort("Changed original "+role+" "+k);return
  if b[Mesh.ARRAY_TEX_UV2].to_byte_array()!=secondary.to_byte_array():abort("Lost authored secondary chart");return
  var shadow_equal=m.shadow_mesh!=null and cold.shadow_mesh!=null
  if shadow_equal:
   var from=m.shadow_mesh.surface_get_arrays(0);var into=cold.shadow_mesh.surface_get_arrays(0);shadow_equal=from[Mesh.ARRAY_VERTEX].to_byte_array()==into[Mesh.ARRAY_VERTEX].to_byte_array() and from[Mesh.ARRAY_INDEX].to_byte_array()==into[Mesh.ARRAY_INDEX].to_byte_array()
  if not shadow_equal:abort("Renderer shadow geometry not preserved: "+role);return
  # Capture reread arrays, not source UV2 plans, for independent pairwise chart clipping.
  var f=FileAccess.open(args[1]+"/"+role+".uv2",FileAccess.WRITE);f.store_buffer(b[Mesh.ARRAY_TEX_UV2].to_byte_array());f.close()
  f=FileAccess.open(args[1]+"/"+role+".ids",FileAccess.WRITE);f.store_buffer(b[Mesh.ARRAY_INDEX].to_byte_array());f.close()
  records[role]={"original_triangles":int(ni/3),"original_vertices":n,"primary_attribute_bytes_identical":primary,"shader_shadow_position_and_index_bytes_identical":shadow_equal,"UV2_saved_vs_author_identical":true,"hint":[w,h],"packed_file_bytes":FileAccess.get_file_as_bytes(out).size(),"uri":out};print("WICKLOW true baked role ",records[role])
 var f=FileAccess.open(args[1]+"/two-authored-reopen.json",FileAccess.WRITE);f.store_string(JSON.stringify(records,"  ")+"\n");f.close();quit()

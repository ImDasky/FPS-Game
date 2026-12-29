extends SceneTree
## Isolated and non-destructive: source-scene ArrayMeshes are never modified. A stock Godot lightmap-
## unwrap in a copy is only useful if it preserves the true source triangles and primary shading data.
func _initialize():call_deferred("go")
func make_dir(v):DirAccess.make_dir_recursive_absolute(v)
func export_native_shape(m:ArrayMesh,p:String):
 var a=m.surface_get_arrays(0);var w=a[Mesh.ARRAY_VERTEX] as PackedVector3Array;var normals=a[Mesh.ARRAY_NORMAL] as PackedVector3Array;var uv=a[Mesh.ARRAY_TEX_UV] as PackedVector2Array;var tang=a[Mesh.ARRAY_TANGENT] as PackedFloat32Array;var ii=a[Mesh.ARRAY_INDEX] as PackedInt32Array;var secondary:PackedVector2Array=a[Mesh.ARRAY_TEX_UV2] if a[Mesh.ARRAY_TEX_UV2]!=null else PackedVector2Array()
 var f=FileAccess.open(p,FileAccess.WRITE);f.store_32(w.size());f.store_32(ii.size());f.store_32(secondary.size());f.store_buffer(w.to_byte_array());f.store_buffer(normals.to_byte_array());f.store_buffer(uv.to_byte_array());f.store_buffer(tang.to_byte_array());f.store_buffer(ii.to_byte_array());if not secondary.is_empty():f.store_buffer(secondary.to_byte_array())
 f.close()
func go():
 var out=OS.get_cmdline_user_args()[0];make_dir(out);var asset=load("res://assets/map001/architecture/A-WALL-008/PF_URB_WicklowRecessedApartmentEntry_008.tscn").instantiate();root.add_child(asset);await process_frame
 var packet=[]
 # Ink is physical, not shader-generated: the housing, head, jamb, shell and threshold cover the
 # visible near structure. Deliberately exclude glass, hidden backs and project-wide bake settings.
 for part in ["SplayedOpeningShell","RakedHeadstoneCourse","SegmentedStoneDoorReveals","FixedPressedSides","Threshold"]:
  var n=asset.get_node("Near/"+part) if part!="Threshold" else asset.get_node("WicklowThreshold/Near");var sm=n.mesh as ArrayMesh;var ix=sm.surface_get_arrays(0)[Mesh.ARRAY_INDEX] as PackedInt32Array
  var shadow_before=sm.shadow_mesh;var cp=sm.duplicate(true) as ArrayMesh;cp.resource_local_to_scene=true;cp.resource_path="";export_native_shape(sm,out+"/"+part+".before")
  var t=Time.get_ticks_msec();var rc=cp.lightmap_unwrap(Transform3D.IDENTITY,0.04);var row={"role":part,"source_pts":sm.surface_get_array_len(0),"source_tris":ix.size()/3,"texel_size_m":.04,"elapsed_msec_on_this_cpu":Time.get_ticks_msec()-t,"return_code":rc,"source_shadow_present":shadow_before!=null}
  if rc==OK and cp.get_surface_count()==1:
   var b=cp.surface_get_arrays(0);var nidx=b[Mesh.ARRAY_INDEX] as PackedInt32Array;var uv2=b[Mesh.ARRAY_TEX_UV2] as PackedVector2Array;row["new_tris"]=nidx.size()/3;row["uv2_count"]=uv2.size();row["new_pts"]=cp.surface_get_array_len(0);row["size_hint"]=[cp.lightmap_size_hint.x,cp.lightmap_size_hint.y];export_native_shape(cp,out+"/"+part+".after")
  packet.append(row);print("WICKLOW_CHART ",row)
 var f=FileAccess.open(out+"/actual-godot-native-autoroute.json",FileAccess.WRITE);f.store_string(JSON.stringify(packet,"  ")+"\n");f.close();quit()

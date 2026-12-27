extends SceneTree
func _initialize():go.call_deferred()
func go():
 var P="res://assets/map001/architecture/A-FLOOR-001/";var rr={};var success=true
 for tier in ["Near","Far"]:
  var s=load(P+"SM_URB_RowanRegisteredFingers_"+tier+"_001.tres") as Mesh;var b=load("res://baked-proof/SM_URB_RowanBakedFingers_"+tier+"_001.res") as Mesh;var a=s.surface_get_arrays(0);var c=b.surface_get_arrays(0);var ta:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var tb:PackedFloat32Array=c[Mesh.ARRAY_TANGENT];var na:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var nb:PackedVector3Array=c[Mesh.ARRAY_NORMAL];var im=0;var ma=0.0;var mb=0.0
  for k in range(na.size()):
   var u=Vector3(ta[k*4],ta[k*4+1],ta[k*4+2]);var v=Vector3(tb[k*4],tb[k*4+1],tb[k*4+2]);ma=maxf(ma,rad_to_deg(na[k].angle_to(nb[k])));mb=maxf(mb,rad_to_deg(u.angle_to(v)));if ta[k*4+3]!=tb[k*4+3]:im+=1
  var pos=a[Mesh.ARRAY_VERTEX]==c[Mesh.ARRAY_VERTEX];var ids=a[Mesh.ARRAY_INDEX]==c[Mesh.ARRAY_INDEX];var u=a[Mesh.ARRAY_TEX_UV]==c[Mesh.ARRAY_TEX_UV];var lu=a[Mesh.ARRAY_TEX_UV2]==c[Mesh.ARRAY_TEX_UV2];var ok=pos and ids and u and lu and im==0 and ma<.01 and mb<.01;success=success and ok
  rr[tier]={"native_positions_equal":pos,"all_indices_winding_equal":ids,"every_primary_uv_equal":u,"every_secondary_uv_equal":lu,"compiled_mesh_max_normal_difference_deg":ma,"compiled_mesh_max_tangent_difference_deg":mb,"total_tangent_handedness_changes":im,"per_vertex_values_compared":na.size(),"engine_type_on_disk":b.get_class(),"pass":ok}
 var f=FileAccess.open(OS.get_environment("ROWAN_COMPARE"),FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"A-FLOOR-001 Rowan","engine":Engine.get_version_info().string,"source":"actual fresh Godot .tres source versus on-disk compressed standard native ArrayMesh. Not a GPU benchmark.","tiers":rr,"pass":success},"  ")+"\n");f.close();print("ROWAN source/baked basis ",success,rr);quit(0 if success else 4)

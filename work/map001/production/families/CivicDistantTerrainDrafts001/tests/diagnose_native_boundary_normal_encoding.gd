extends SceneTree
# Separate diagnostic. Original strict 1e-5 absolute-Up gate and failures remain unchanged.
func run()->void:
 var a=[];a.resize(Mesh.ARRAY_MAX)
 a[Mesh.ARRAY_VERTEX]=PackedVector3Array([Vector3(0,0,0),Vector3(1,0,0),Vector3(1,0,1)])
 a[Mesh.ARRAY_NORMAL]=PackedVector3Array([Vector3.UP,Vector3.UP,Vector3.UP])
 a[Mesh.ARRAY_TEX_UV]=PackedVector2Array([Vector2(0,0),Vector2(1,0),Vector2(1,1)])
 a[Mesh.ARRAY_TANGENT]=PackedFloat32Array([1,0,0,-1,1,0,0,-1,1,0,0,-1])
 a[Mesh.ARRAY_INDEX]=PackedInt32Array([0,1,2])
 var sentinel=ArrayMesh.new();sentinel.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
 var native=sentinel.surface_get_arrays(0)[Mesh.ARRAY_NORMAL][0]
 var max_abs=0.0;var max_diff=0.0;var edge_ct=0;var strict_fail=0;var mismatches=0
 var stocks=[]
 for name in ["LongshoreEscarpment","CressbrookSaddle"]:
  var p=load("res://civic-distant-terrain-drafts/PF_URB_"+name+".tscn").instantiate()
  root.add_child(p)
  for j in range(3):
   var tier=["Near","Far","Distant"][j]
   var n=[64,32,16][j]
   var vectors:PackedVector3Array=p.get_node(tier).mesh.surface_get_arrays(0)[Mesh.ARRAY_NORMAL]
   var first=vectors[0];var local_max=0.0;var local_ct=0;var local_fail=0
   for z in range(n+1):
    for x in range(n+1):
     if x!=0 and x!=n and z!=0 and z!=n:continue
     var v=vectors[z*(n+1)+x]
     var abs_error=v.distance_to(Vector3.UP)
     var diff=v.distance_to(native)
     edge_ct+=1;local_ct+=1
     strict_fail+=int(abs_error>=0.00001);local_fail+=int(abs_error>=0.00001)
     max_abs=maxf(max_abs,abs_error);max_diff=maxf(max_diff,diff);local_max=maxf(local_max,diff)
     mismatches+=int(v!=native)
   stocks.append({"scene":name,"tier":tier,"decoded_boundary_count":local_ct,"strict_absolute_up_fail_count":local_fail,"first_boundary_vector":[first.x,first.y,first.z],"max_diff_to_exact_authored_up_native_sentinel":local_max})
 var o={"scope":"Separate actual native normal encoding diagnostic only; original strict absolute Up criterion fails retained, no source or initial test edits. Actual native boundary source authored Up, independent ArrayMesh sentinel authored exact Up and same channel buffer encoding.","native_exact_up_input_primitive_decoded_vector":[native.x,native.y,native.z],"native_exact_up_input_primitive_decoded_error_to_math_up":native.distance_to(Vector3.UP),"actual_boundary_native_vectors_count":edge_ct,"original_strict_absolute_normal_failures_reproduced":strict_fail,"actual_native_boundary_max_math_up_error":max_abs,"actual_mismatch_count_vs_independently_encoded_exact_up":mismatches,"actual_boundary_max_difference_vs_exact_up_sentinel":max_diff,"actual_results":stocks,"original_geometry_and_absolute_gate_unchanged":true}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(o,"  "));f.close()
 print("ACTUAL_TERRAIN_NATIVE_NORMAL_ENCODING ",edge_ct," strict original fails ",strict_fail," sentinel mismatches ",mismatches," max diff ",max_diff)
 quit(int(mismatches!=0 or edge_ct!=896 or strict_fail!=896))
func _initialize()->void:call_deferred("run")

extends SceneTree
const BASE="res://assets/map001/architecture/A-WALL-005/"
func _initialize():go.call_deferred()
func go():
 var results={};var all_ok=true;var path=OS.get_environment("SABLE_NATIVE_TMP")
 for role in ["GlazedField","FormedListel"]:
  var original=load(BASE+"SM_URB_Sablewick"+role+"_005.obj").surface_get_arrays(0)
  var baked=load(BASE+"SM_URB_Sablewick"+role+"Charted_005.res").surface_get_arrays(0)
  var pi:PackedInt32Array=original[Mesh.ARRAY_INDEX];var qi:PackedInt32Array=baked[Mesh.ARRAY_INDEX]
  var pv:PackedVector3Array=original[Mesh.ARRAY_VERTEX];var qv:PackedVector3Array=baked[Mesh.ARRAY_VERTEX]
  var pn:PackedVector3Array=original[Mesh.ARRAY_NORMAL];var qn:PackedVector3Array=baked[Mesh.ARRAY_NORMAL]
  var pu:PackedVector2Array=original[Mesh.ARRAY_TEX_UV];var qu:PackedVector2Array=baked[Mesh.ARRAY_TEX_UV]
  var qt:PackedFloat32Array=baked[Mesh.ARRAY_TANGENT];var pt:PackedFloat32Array=original[Mesh.ARRAY_TANGENT]
  var dz=0.;var dn=0.;var du=0.;var dt=0.;var zeros=0
  for i in range(mini(pi.size(),qi.size())):
   var j=pi[i];var k=qi[i];dz=maxf(dz,pv[j].distance_to(qv[k]));dn=maxf(dn,pn[j].distance_to(qn[k]));du=maxf(du,pu[j].distance_to(qu[k]))
   for s in range(4):dt=maxf(dt,absf(pt[4*j+s]-qt[4*k+s]))
  var u2:PackedVector2Array=baked[Mesh.ARRAY_TEX_UV2]
  for i in range(0,qi.size(),3):
   if absf((u2[qi[i+1]]-u2[qi[i]]).cross(u2[qi[i+2]]-u2[qi[i]]))<1.e-14:zeros+=1
  var ff=FileAccess.open(path+"/"+role+".uv2",FileAccess.WRITE);ff.store_buffer(u2.to_byte_array());ff.close();ff=FileAccess.open(path+"/"+role+".ids",FileAccess.WRITE);ff.store_buffer(qi.to_byte_array());ff.close()
  var ok=pi.size()==qi.size() and dz==0 and dn<.000051 and du==0 and dt<.000051 and zeros==0
  all_ok=all_ok and ok;results[role]={"pass":ok,"all_native_corners_compared_in_identical_order":pi.size(),"maximum_position_delta_m":dz,"maximum_normal_delta":dn,"maximum_primary_uv_delta":du,"maximum_tangent_component_delta":dt,"baked_secondary_collapsed":zeros}
 var f=FileAccess.open(OS.get_environment("SABLE_PRIMARY"),FileAccess.WRITE);f.store_string(JSON.stringify(results,"  ")+"\n");f.close();print("SABLE reconstructed primary native geometry ",results);quit(0 if all_ok else 4)

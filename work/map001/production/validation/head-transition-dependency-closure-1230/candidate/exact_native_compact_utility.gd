extends Node
## Isolated non-live exact original native compaction utility; unchanged methods.
var exact_native_compaction_records:Dictionary={}
func _key_native(v:Vector3,n:Vector3,u:Vector2,t:PackedFloat32Array,i:int)->String:
 return PackedFloat32Array([v.x,v.y,v.z,n.x,n.y,n.z,u.x,u.y,t[i*4],t[i*4+1],t[i*4+2],t[i*4+3]]).to_byte_array().hex_encode()
func _raw_row(v:PackedByteArray,a:PackedByteArray,n:int,ps:int,ns:int,ats:int,i:int)->String:
 return v.slice(i*ps,(i+1)*ps).hex_encode()+v.slice(n*ps+i*ns,n*ps+(i+1)*ns).hex_encode()+a.slice(i*ats,(i+1)*ats).hex_encode()
func _exact_native_compact(mesh:ArrayMesh,label:String)->ArrayMesh:
 # Native 4.8 serializer byte-preserving compaction only. No decoded-array re-encode:
 # codec re-encoding was rejected in the retained prior experiment. Guard exact
 # native buffer layout and fail closed on other versions/format. Verify complete
 # expanded raw encoded and decoded position/normal/UV/tangent equivalence.
 var ver=Engine.get_version_info()
 if ver.major!=4 or ver.minor!=8 or mesh.get_surface_count()!=1:
  exact_native_compaction_records[label]={"accepted_exact_compaction":false,"reason":"version or surface layout not exactly tested"}
  return mesh
 var surfaces=mesh.get("_surfaces")
 var s:Dictionary=surfaces[0]
 var fmt=int(s.format);var count=int(s.vertex_count)
 var ps=RenderingServer.mesh_surface_get_format_vertex_stride(fmt,count);var ns=RenderingServer.mesh_surface_get_format_normal_tangent_stride(fmt,count);var ats=RenderingServer.mesh_surface_get_format_attribute_stride(fmt,count);var its=RenderingServer.mesh_surface_get_format_index_stride(fmt,count)
 var oldv:PackedByteArray=s.vertex_data;var olda:PackedByteArray=s.attribute_data;var oldi:PackedByteArray=s.index_data
 if ps!=12 or ns!=8 or ats!=8 or its!=2 or RenderingServer.mesh_surface_get_format_skin_stride(fmt,count)!=0 or oldv.size()!=count*(ps+ns) or olda.size()!=count*ats or oldi.size()!=int(s.index_count)*2:
  exact_native_compaction_records[label]={"accepted_exact_compaction":false,"reason":"unexpected actual serialized native raw buffer layout"}
  return mesh
 if RenderingServer.mesh_surface_get_format_offset(fmt,count,Mesh.ARRAY_VERTEX)!=0 or RenderingServer.mesh_surface_get_format_offset(fmt,count,Mesh.ARRAY_NORMAL)!=count*ps or RenderingServer.mesh_surface_get_format_offset(fmt,count,Mesh.ARRAY_TANGENT)!=count*ps+4 or RenderingServer.mesh_surface_get_format_offset(fmt,count,Mesh.ARRAY_TEX_UV)!=0:
  exact_native_compaction_records[label]={"accepted_exact_compaction":false,"reason":"unexpected actual native row offsets"}
  return mesh
 var lookup={};var remap=PackedInt32Array();var pv=PackedByteArray();var nt=PackedByteArray();var at=PackedByteArray()
 for i in range(count):
  var key=_raw_row(oldv,olda,count,ps,ns,ats,i)
  if not lookup.has(key):
   lookup[key]=lookup.size()
   pv.append_array(oldv.slice(i*ps,(i+1)*ps))
   nt.append_array(oldv.slice(count*ps+i*ns,count*ps+(i+1)*ns))
   at.append_array(olda.slice(i*ats,(i+1)*ats))
  remap.append(int(lookup[key]))
 var new_count=lookup.size();var didx=PackedByteArray();didx.resize(oldi.size())
 for k in range(int(s.index_count)):didx.encode_u16(k*2,remap[oldi.decode_u16(k*2)])
 if RenderingServer.mesh_surface_get_format_index_stride(fmt,new_count)!=its:
  exact_native_compaction_records[label]={"accepted_exact_compaction":false,"reason":"native index stride would change"}
  return mesh
 pv.append_array(nt)
 var out=s.duplicate(true);out.vertex_count=new_count;out.vertex_data=pv;out.attribute_data=at;out.index_data=didx
 var candidate=ArrayMesh.new();candidate.set("_surfaces",[out])
 if candidate.get_surface_count()!=1 or candidate.surface_get_format(0)!=fmt:
  exact_native_compaction_records[label]={"accepted_exact_compaction":false,"reason":"native serialized surface format did not reconstruct identically"}
  return mesh
 var cs=candidate.get("_surfaces")[0]
 var byte_row_mismatch=0
 for k in range(int(s.index_count)):
  if _raw_row(oldv,olda,count,ps,ns,ats,oldi.decode_u16(k*2))!=_raw_row(cs.vertex_data,cs.attribute_data,new_count,ps,ns,ats,cs.index_data.decode_u16(k*2)):byte_row_mismatch+=1
 var a=mesh.surface_get_arrays(0);var b=candidate.surface_get_arrays(0)
 var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var u:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var t:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 var vv:PackedVector3Array=b[Mesh.ARRAY_VERTEX];var vn:PackedVector3Array=b[Mesh.ARRAY_NORMAL];var vu:PackedVector2Array=b[Mesh.ARRAY_TEX_UV];var vt:PackedFloat32Array=b[Mesh.ARRAY_TANGENT];var vi:PackedInt32Array=b[Mesh.ARRAY_INDEX]
 var mismatch=0;var position_mismatch=0;var normal_max=0.0;var uv_max=0.0;var tangent_max=0.0
 for k in range(idx.size()):
  var x=idx[k];var y=vi[k]
  if v[x]!=vv[y]:position_mismatch+=1
  normal_max=maxf(normal_max,n[x].distance_to(vn[y]));uv_max=maxf(uv_max,u[x].distance_to(vu[y]))
  for j in range(4):tangent_max=maxf(tangent_max,absf(t[x*4+j]-vt[y*4+j]))
  if _key_native(v[x],n[x],u[x],t,x)!=_key_native(vv[y],vn[y],vu[y],vt,y):mismatch+=1
 var old_bytes=v.size()*48+idx.size()*4;var new_bytes=vv.size()*48+vi.size()*4
 var raw_old=oldv.size()+olda.size()+oldi.size();var raw_new=cs.vertex_data.size()+cs.attribute_data.size()+cs.index_data.size()
 var ok=byte_row_mismatch==0 and mismatch==0 and position_mismatch==0 and vi.size()==idx.size() and cs.vertex_data==pv and cs.attribute_data==at and cs.index_data==didx and new_bytes<old_bytes and raw_new<raw_old
 exact_native_compaction_records[label]={"prior_vertices":v.size(),"candidate_vertices":vv.size(),"prior_indexed_native_bytes":old_bytes,"candidate_indexed_native_bytes":new_bytes,"prior_actual_encoded_buffer_bytes":raw_old,"candidate_actual_encoded_buffer_bytes":raw_new,"actual_expanded_encoded_corner_row_mismatches":byte_row_mismatch,"all_expanded_attribute_corners":idx.size(),"actual_expanded_attribute_row_mismatches":mismatch,"actual_position_mismatches":position_mismatch,"max_normal_delta":normal_max,"max_uv_delta":uv_max,"max_tangent_delta":tangent_max,"accepted_exact_compaction":ok,"raw_serializer_version_guard":"Godot4.8 exact native surface serializer with verified position12 normal/tangent8 UV0 attr8 and index2 byte strides; future unsupported format retains original"}
 return candidate if ok else mesh

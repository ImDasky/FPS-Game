extends SceneTree
func key(v:Vector3,n:Vector3,uv:Vector2,t:PackedFloat32Array,i:int)->String:
 return PackedFloat32Array([v.x,v.y,v.z,n.x,n.y,n.z,uv.x,uv.y,t[i*4],t[i*4+1],t[i*4+2],t[i*4+3]]).to_byte_array().hex_encode()
func run()->void:
 var rows=[]
 for name in ["WillowbankSplayedGardenWing","FarnleyDoubleArchScreen"]:
  var p=load("res://civic-ornamental-gate-drafts/PF_URB_"+name+".tscn").instantiate();root.add_child(p)
  for tier in ["Near","Far"]:
   var a=p.get_node(tier).mesh.surface_get_arrays(0)
   var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var t:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var i:PackedInt32Array=a[Mesh.ARRAY_INDEX]
   var keys={}
   for j in range(v.size()):keys[key(v[j],n[j],uv[j],t,j)]=1
   rows.append({"name":name,"tier":tier,"actual_old_indexed_vertices":v.size(),"exact_decoded_semantic_unique_attribute_rows":keys.size(),"actual_indices":i.size(),"predicted_exact_decoded_semantic_dedup_raw_buffer_bytes":keys.size()*48+i.size()*4,"old_raw_indexed_buffer_bytes":v.size()*48+i.size()*4,"same_expanded_source_bytes":i.size()*48})
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(rows,"  "));f.close()
 print(rows)
 quit()
func _initialize()->void:call_deferred("run")

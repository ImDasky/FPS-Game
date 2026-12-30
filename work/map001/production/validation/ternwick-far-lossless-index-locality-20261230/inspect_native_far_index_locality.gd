extends SceneTree
# Exact imported source data inspection. No GPU draw, frame-time or optics.
func _initialize(): call_deferred("run")
func lru_miss(ix:PackedInt32Array,k:int)->int:
 var l:Array[int]=[]
 var miss:=0
 for x in ix:
  var i=l.find(x)
  if i<0: miss+=1
  else: l.remove_at(i)
  l.append(x)
  if l.size()>k:l.pop_front()
 return miss
func v_sig(pos:Vector3,n:Vector3,u:Vector2,t:PackedFloat32Array,i:int)->String:
 return PackedFloat32Array([pos.x,pos.y,pos.z,n.x,n.y,n.z,u.x,u.y,t[4*i],t[4*i+1],t[4*i+2],t[4*i+3]]).to_byte_array().hex_encode()
func orient(a:String,b:String,c:String)->String:
 var q:Array[String]=[a+b+c,b+c+a,c+a+b]
 q.sort()
 return q[0]
func run():
 var loc=OS.get_environment("TERNWICK_PATH")
 var scene=load(loc+"/F-FABRIC_SCRAP-004.tscn").instantiate()
 root.add_child(scene)
 var node=scene.get_node("Far") as MeshInstance3D
 var mesh=node.mesh as ArrayMesh
 var a=mesh.surface_get_arrays(0)
 var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
 var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
 var u:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
 var t:PackedFloat32Array=a[Mesh.ARRAY_TANGENT]
 var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 var attr:Array[String]=[]
 for i in v.size():attr.append(v_sig(v[i],n[i],u[i],t,i))
 var tris:Array[String]=[]
 for i in range(0,ix.size(),3):
  tris.append(orient(attr[ix[i]],attr[ix[i+1]],attr[ix[i+2]]))
 tris.sort()
 var av=attr.duplicate()
 av.sort()
 var lod_fields=[]
 for pr in mesh.get_property_list():
  if String(pr.name).begins_with("surface") or String(pr.name).contains("lod") or String(pr.name).contains("shadow"):
   lod_fields.append(String(pr.name))
 var data={}
 # Godot uses resource property surfaces/0 for serialized surface data; inspect shape and original automatically generated LOD/shadow resource.
 for prop in lod_fields:
  if prop.begins_with("surfaces/"):
   var s=mesh.get(prop)
   if s is Dictionary:
    var kk=s.keys()
    data[prop]={"keys":kk}
    for k in kk:
     var x=s[k]
     if String(k).contains("lod") or String(k).contains("shadow"):
      data[prop][String(k)]=str(x).sha256_text()
 var lod_api=mesh.has_method("surface_get_lods")
 var lod_data={}
 if lod_api:
  var ld=mesh.call("surface_get_lods",0)
  for k in ld:
   var p=ld[k]
   lod_data[str(k)]={"count":p.size(),"raw_index_sha256":p.to_byte_array().hex_encode().sha256_text()}
 var serialized_lods=[]
 var serialized=mesh.get("_surfaces")
 if serialized is Array and serialized.size()==1 and serialized[0] is Dictionary:
  var sl=serialized[0].get("lods",[])
  for k in range(0,sl.size(),2):
   var ib:PackedByteArray=sl[k+1]
   var w=2 if v.size()<65536 else 4
   var vals:PackedInt32Array=[]
   for q in range(0,ib.size(),w):vals.append(ib.decode_u16(q) if w==2 else ib.decode_u32(q))
   var lt:Array[String]=[]
   for q in range(0,vals.size(),3):
    lt.append(orient(attr[vals[q]],attr[vals[q+1]],attr[vals[q+2]]))
   lt.sort()
   serialized_lods.append({"distance":sl[k],"triangles":vals.size()/3,"oriented_attributed_triangle_multiset_sha256":"".join(lt).sha256_text()})
 var shadow=mesh.shadow_mesh
 var shadow_info={}
 if shadow!=null:
  var ar=shadow.surface_get_arrays(0)
  var sv:PackedVector3Array=ar[Mesh.ARRAY_VERTEX]
  var si:PackedInt32Array=ar[Mesh.ARRAY_INDEX]
  var sh:Array[String]=[]
  for i in range(0,si.size(),3):
   var sa=PackedVector3Array([sv[si[i]]]).to_byte_array().hex_encode()
   var sb=PackedVector3Array([sv[si[i+1]]]).to_byte_array().hex_encode()
   var sc=PackedVector3Array([sv[si[i+2]]]).to_byte_array().hex_encode()
   sh.append(orient(sa,sb,sc))
  sh.sort()
  shadow_info={"triangles":si.size()/3,"exact_oriented_geometric_triangle_multiset_sha256":"".join(sh).sha256_text()}
 var report={"scope":"Actual native imported Far mesh index trace and exact attributed oriented triangle multiset; LRU data model only, no GPU or frame time.","engine":Engine.get_version_info().string,"actual_vertices":v.size(),"actual_triangles":ix.size()/3,"actual_index_trace_sha256":ix.to_byte_array().hex_encode().sha256_text(),"oriented_attributed_triangles_exact_sha256":"".join(tris).sha256_text(),"vertex_attribute_multiset_exact_sha256":"".join(av).sha256_text(),"actual_lru_misses":{"16":lru_miss(ix,16),"24":lru_miss(ix,24),"32":lru_miss(ix,32)},"actual_aabb":str(mesh.get_aabb()),"actual_lod_visibility":[node.visibility_range_begin,node.visibility_range_end],"actual_surface_count":mesh.get_surface_count(),"actual_surface_format":mesh.surface_get_format(0),"actual_material_resource":node.material_override.resource_path,"internal_surface_properties":data,"native_surface_lod_method_available":lod_api,"internal_lod_source_index_info":lod_data,"actual_serialized_imported_internal_lod_geometry":serialized_lods,"shadow_info":shadow_info}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
 f.store_string(JSON.stringify(report,"  ")+"\n")
 f.close()
 quit()

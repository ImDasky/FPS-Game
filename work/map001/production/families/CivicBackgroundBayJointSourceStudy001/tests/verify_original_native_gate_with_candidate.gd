extends SceneTree
const HOST="res://civic-distant-building-drafts/"
const IDS=["J-DISTANT_BUILDING-002","J-DISTANT_BUILDING-003"]
const NAMES=["WeldmereGabledTerrace","CairnwickSawtoothHall"]
const MATS={"Stone":"res://MAT_URB_Stone_Plinth_001.tres","Cast":"res://MAT_URB_Concrete_Cast_001.tres","Zinc":"res://MAT_URB_Zinc_Weathered_001.tres","Plaster":"res://MAT_URB_Plaster_Painted_001.tres"}
var scene:Node3D
var passes=0
var fails:Array=[]
func ck(ok:bool,l:String)->void:
 if ok:passes+=1
 else:fails.append(l)
func pt(v:Vector3)->String:return "%d,%d,%d"%[roundi(v.x*100000.0),roundi(v.y*100000.0),roundi(v.z*100000.0)]
func edge(a:Vector3,b:Vector3)->String:
 var x=pt(a);var y=pt(b)
 return x+"|"+y if x<y else y+"|"+x
func sha(b:PackedByteArray)->String:
 var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b);return h.finish().hex_encode()
func hits(v:PackedVector3Array,p:Vector2,axis:int)->Array[float]:
 var out:Array[float]=[];var i=1 if axis==0 else 0;var j=1 if axis==2 else 2
 for k in range(0,v.size(),3):
  var a=Vector2(v[k][i],v[k][j]);var b=Vector2(v[k+1][i],v[k+1][j]);var c=Vector2(v[k+2][i],v[k+2][j]);var det=(b-a).cross(c-a)
  if absf(det)<1e-12:continue
  var s=(p-a).cross(c-a)/det;var t=(b-a).cross(p-a)/det
  if s>=-0.00001 and t>=-0.00001 and s+t<=1.00001:out.append(v[k][axis]+s*(v[k+1][axis]-v[k][axis])+t*(v[k+2][axis]-v[k][axis]))
 return out
func audit(p:Node3D,tier:String,id:String)->Dictionary:
 var combined=PackedVector3Array();var total_tri=0;var total_v=0;var bytes=0;var count_parts=0;var role_reports={};var first=true;var bounds=AABB()
 for m:MeshInstance3D in p.get_node(tier).get_children():
  var role=str(m.name);var d=m.mesh.surface_get_arrays(0)
  var v:PackedVector3Array=d[Mesh.ARRAY_VERTEX];var norm:PackedVector3Array=d[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=d[Mesh.ARRAY_TEX_UV];var tan:PackedFloat32Array=d[Mesh.ARRAY_TANGENT];var idx:PackedInt32Array=d[Mesh.ARRAY_INDEX]
  var mat=m.mesh.surface_get_material(0)
  ck(mat.resource_path==MATS[role] and mat.albedo_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null and mat.ao_texture!=null,id+tier+" actual exact native architectural PBR role "+role)
  if role=="Zinc":ck(mat.metallic_texture!=null and mat.metallic>0.8,id+tier+" actual native original authored metal")
  ck(v.size()==norm.size() and uv.size()==v.size() and tan.size()==v.size()*4 and idx.size()>v.size(),id+tier+" actual indexed UV0 normals tangible reduction")
  ck(m.visibility_range_begin==(45.0 if tier=="Near" else 110.0) and m.visibility_range_end==(110.0 if tier=="Near" else 450.0),id+tier+" native distant-only actual ranges")
  var rec=p.actual_records[tier].roles[role];var ct=0;var minvol=INF
  for r in rec:
   var start=int(r.first_triangle)*3;var stop=start+int(r.triangles)*3;var edges={};var valid=true;var vol=0.0
   for k in range(start,stop,3):
    var ai=idx[k];var bi=idx[k+1];var ci=idx[k+2];var aa=v[ai];var bb=v[bi];var cc=v[ci]
    var face=(bb-aa).cross(cc-aa)
    valid=valid and face.length_squared()>1e-18 and -face.normalized().dot(norm[ai])>0.999
    vol-=aa.dot(bb.cross(cc))/6.0
    for e in [edge(aa,bb),edge(bb,cc),edge(cc,aa)]:edges[e]=int(edges.get(e,0))+1
    for j in [ai,bi,ci]:
     valid=valid and v[j].is_finite() and norm[j].is_finite() and uv[j].is_finite()
     for t in range(4):valid=valid and is_finite(tan[j*4+t])
   ck(valid and edges.values().all(func(c):return c==2),id+tier+" actual native indexed closed component "+r.part)
   ck(vol>0.000001,id+tier+" actual oriented closed physical volume "+r.part)
   minvol=minf(minvol,vol);ct+=int(r.triangles)
  ck(ct*3==idx.size() and ct==int(p.actual_records[tier].triangle_counts[role]),id+tier+" complete actual indexed native source triangles")
  for j in idx:combined.append(v[j])
  var data_bytes=v.size()*48+idx.size()*4
  ck(data_bytes<idx.size()*48,id+tier+" actual native indexed lower decoded source buffer bytes")
  role_reports[role]={"actual_unique_native_vertices":v.size(),"actual_triangles":ct,"actual_physical_closed_components":rec.size(),"actual_raw_native_vertex_sha256":sha(v.to_byte_array()),"actual_raw_native_index_sha256":sha(idx.to_byte_array()),"actual_raw_native_normal_sha256":sha(norm.to_byte_array()),"actual_raw_native_uv0_sha256":sha(uv.to_byte_array()),"actual_smallest_closed_positive_volume":minvol,"actual_raw_buffer_bytes":data_bytes}
  bytes+=data_bytes;total_tri+=ct;total_v+=v.size();count_parts+=rec.size()
  if first:bounds=m.mesh.get_aabb();first=false
  else:bounds=bounds.merge(m.mesh.get_aabb())
 var physical={};var min_recess=INF
 for side in range(4):
  var turn=-PI*0.5*side;var rotated=PackedVector3Array()
  for x in combined:rotated.append(x.rotated(Vector3.UP,turn))
  var rows=[1.9333,4.84,7.7467] if id==IDS[0] else [2.15,5.10]
  var center=-1.0 if id==IDS[0] else (-2.0 if side%2==0 else 0.0)
  for y in rows:
   var inset=hits(rotated,Vector2(center+(0.16 if id==IDS[0] else 0.5),y),2)
   var facade=hits(rotated,Vector2(center+(0.75 if id==IDS[0] else 1.7),y),2)
   var dep=facade.max()-inset.max() if not facade.is_empty() and not inset.is_empty() else -INF
   ck(dep>0.23,id+tier+" actual modeled deep bay recessed backing all 4 nonplayable exterior faces")
   min_recess=minf(min_recess,dep)
 physical["actual_min_window_or_blind_bay_recess_m"]=min_recess
 if id==IDS[0]:
  var center=hits(combined,Vector2(0,0),1);var eave=hits(combined,Vector2(0,3.9),1)
  var rise=center.max()-eave.max() if not center.is_empty() and not eave.is_empty() else -INF
  ck(rise>2.05,id+tier+" actual physical residential gable ridge versus eave")
  var dormer=hits(combined,Vector2(3.1,2.20),1);var baseline=hits(combined,Vector2(0,2.20),1)
  var rise_d=dormer.max()-baseline.max() if not dormer.is_empty() and not baseline.is_empty() else -INF
  ck(rise_d>1.0,id+tier+" actual dormer visibly projects from physical roof source")
  physical["actual_gable_ridge_to_eave_m"]=rise;physical["actual_physical_dormer_above_adjacent_roof_m"]=rise_d
  ck(bounds.end.y>12.90 and bounds.end.x-bounds.position.x>12.5,id+tier+" actual broad gabled residential silhouette")
 else:
  var width=12.36/3.0;var rises=[]
  for i in range(3):
   var a=-6.18+width*i
   var crest=hits(combined,Vector2(0,a+width*.77),1)
   var valley=hits(combined,Vector2(0,a+width*.08),1)
   var rise=crest.max()-valley.max() if not crest.is_empty() and not valley.is_empty() else -INF
   ck(rise>1.65,id+tier+" actual physical asymmetric sawtooth ridge "+str(i))
   rises.append(rise)
  physical["actual_three_sawtooth_ridge_rises_m"]=rises
  ck(bounds.end.y>=8.72 and bounds.end.x-bounds.position.x>=16.49,id+tier+" actual low broad industrial silhouette")
 ck(absf(bounds.position.y)<0.00001,id+tier+" actual metric ground base")
 return {"actual_native_triangles":total_tri,"actual_unique_native_vertices":total_v,"actual_closed_modeled_components":count_parts,"actual_indexed_decoded_buffer_bytes":bytes,"equivalent_deindexed_source_bytes":total_tri*3*48,"actual_native_bounds":[[bounds.position.x,bounds.position.y,bounds.position.z],[bounds.end.x,bounds.end.y,bounds.end.z]],"actual_PBR_role_meshes":role_reports,"physical_shape_metrics":physical}
func run()->void:
 scene=Node3D.new();root.add_child(scene)
 var stock=load("res://D-SIDEWALK-001.tscn").instantiate();scene.add_child(stock);stock.position=Vector3(-30,0,0)
 await physics_frame
 var scales=[]
 for tier in ["Near","Far"]:
  var lo=INF;var hi=-INF
  for m:MeshInstance3D in stock.get_node(tier).find_children("*","MeshInstance3D",true,false):
   for p in m.mesh.get_faces():var z=m.to_global(p).z;lo=minf(lo,z);hi=maxf(hi,z)
  ck(absf(hi-lo-4.0)<0.00001,"actual original native 4m source scale "+tier);scales.append(hi-lo)
 var rec=[]
 for i in range(2):
  var selected="res://civic-background-bay-joint-candidate/PF_URB_WeldmereJointProfileCandidate.tscn" if i==0 else HOST+"PF_URB_"+NAMES[i]+".tscn"
  var p=load(selected).instantiate();scene.add_child(p);p.position=Vector3(28*i,0,-36)
  await physics_frame
  ck(p.find_children("*","CollisionObject3D",true,false).is_empty() and p.find_children("*","Light3D",true,false).is_empty() and p.find_children("*","AudioStreamPlayer3D",true,false).is_empty(),IDS[i]+" actual nonplayable scene no functioning equipment or collider")
  var a=audit(p,"Near",IDS[i]);var b=audit(p,"Far",IDS[i])
  ck(a.actual_native_triangles>b.actual_native_triangles and a.actual_indexed_decoded_buffer_bytes>b.actual_indexed_decoded_buffer_bytes,IDS[i]+" actual measured lower farther LOD source density")
  ck(absf(a.actual_native_bounds[1][1]-b.actual_native_bounds[1][1])<0.05,IDS[i]+" actual native silhouette height continuity")
  rec.append({"asset_id":IDS[i],"tiers":{"Near":a,"Far":b}})
 var o={"engine":Engine.get_version_info().string,"actual_pass_count":passes,"failures":fails,"actual_original_native_scale_near_far_m":scales,"actual_native_drafts":rec,"scope":"Actual two original distant/non-playable indexed native scenery draft family; actual physical recesses, unique roofs, exact existing PBR and source scale, no live map, operational mechanisms or native GPU/performance/full art claim."}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(o,"  "));f.close()
 print("DISTANT_BUILDING_DRAFT_ACTUAL ",passes," failure count ",fails.size()," ",fails.slice(0,20))
 quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("run")

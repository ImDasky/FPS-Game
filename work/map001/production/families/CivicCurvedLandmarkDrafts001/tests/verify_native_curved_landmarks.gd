extends SceneTree
const HOST="res://civic-curved-landmark-drafts/"
const IDS=["J-SKYLINE_LANDMARK-003","J-SKYLINE_LANDMARK-004"]
const NAMES=["GreshamDomedRotunda","MerecrossVaultedHall"]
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
 var roofbody=PackedVector3Array();var ribbody=PackedVector3Array();var combined=PackedVector3Array();var total_tri=0;var total_v=0;var bytes=0;var count_parts=0;var role_reports={};var first=true;var bounds=AABB()
 for m:MeshInstance3D in p.get_node(tier).get_children():
  var role=str(m.name);var d=m.mesh.surface_get_arrays(0)
  var v:PackedVector3Array=d[Mesh.ARRAY_VERTEX];var norm:PackedVector3Array=d[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=d[Mesh.ARRAY_TEX_UV];var tan:PackedFloat32Array=d[Mesh.ARRAY_TANGENT];var idx:PackedInt32Array=d[Mesh.ARRAY_INDEX]
  var mat=m.mesh.surface_get_material(0)
  ck(mat.resource_path==MATS[role] and mat.albedo_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null and mat.ao_texture!=null,id+tier+" actual exact native architectural PBR role "+role)
  if role=="Zinc":ck(mat.metallic_texture!=null and mat.metallic>0.8,id+tier+" actual native original authored metal")
  ck(v.size()==norm.size() and uv.size()==v.size() and tan.size()==v.size()*4 and idx.size()>v.size(),id+tier+" actual indexed UV0 normals tangible reduction")
  ck(m.visibility_range_begin==(45.0 if tier=="Near" else 115.0) and m.visibility_range_end==(115.0 if tier=="Near" else 480.0),id+tier+" native distant-only actual ranges")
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
   if r.part=="Actual smoothly curved broad dome silhouette" or r.part=="Actual curved barrel-vaulted long market roof":
    for index in range(start,stop):roofbody.append(v[idx[index]])
   if r.part=="Actual raised radial dome rib" or r.part=="Actual raised physical transverse curved roof rib":
    for index in range(start,stop):ribbody.append(v[idx[index]])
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
 if id==IDS[0]:
  for side in range(12):
   var rotated=PackedVector3Array()
   for x in combined:rotated.append(x.rotated(Vector3.UP,-TAU*side/12.0))
   for y in [1.765,4.295]:
    var hole=hits(rotated,Vector2(.24,y),2)
    var face=hits(rotated,Vector2(.87,y),2)
    var depth=face.max()-hole.max() if not face.is_empty() and not hole.is_empty() else -INF
    ck(depth>.23,id+tier+" actual native deep radial drum bay")
    min_recess=minf(min_recess,depth)
  var high=hits(roofbody,Vector2(1.5,0),1);var eave=hits(roofbody,Vector2(4.35,0),1)
  var dome_rise=high.max()-eave.max() if not high.is_empty() and not eave.is_empty() else -INF
  ck(dome_rise>1.9,id+tier+" actual physical convex domed roof rise")
  physical["actual_dome_rise_m"]=dome_rise
  var data=[]
  for x in [1.5,3.0,4.0]:
   var base=hits(roofbody,Vector2(x,0),1);var rib=hits(ribbody,Vector2(x,0),1)
   var gap=rib.min()-base.max() if not base.is_empty() and not rib.is_empty() else INF
   var relief=rib.max()-base.max() if not base.is_empty() and not rib.is_empty() else -INF
   ck(gap<=.002 and gap>=-.08 and relief>.02,id+tier+" actual source radial rib seated into physical dome and raised relief")
   data.append({"radius_m":x,"physical_rib_lower_minus_roof_m":gap,"physical_rib_top_minus_roof_m":relief})
  physical["actual_dome_rib_seat_and_relief"]=data
  ck(bounds.end.y>10.75 and bounds.end.x-bounds.position.x>9.5,id+tier+" actual distinctive dome grand skyline silhouette")
 else:
  for side in range(4):
   var rotated=PackedVector3Array()
   for x in combined:rotated.append(x.rotated(Vector3.UP,-PI*.5*side))
   var center=0.0 if side%2==0 else -1.0
   var high_center=hits(rotated,Vector2(center,4.15),2)
   var high_edge=hits(rotated,Vector2(center+.52,4.15),2)
   var lower_edge=hits(rotated,Vector2(center+.52,3.78),2)
   var center_gap=high_edge.max()-high_center.max() if not high_edge.is_empty() and not high_center.is_empty() else -INF
   var lower_gap=high_edge.max()-lower_edge.max() if not high_edge.is_empty() and not lower_edge.is_empty() else -INF
   ck(center_gap>.23 and lower_gap>.23 and absf(high_center.max()-lower_edge.max())<.03,id+tier+" actual curved arch aperture source center/shoulder physical backing controls")
   min_recess=minf(min_recess,minf(center_gap,lower_gap))
  var crown=hits(roofbody,Vector2(0,0),1);var eave=hits(roofbody,Vector2(0,4.10),1);var mid=hits(roofbody,Vector2(0,2.5),1)
  var rise=crown.max()-eave.max() if not crown.is_empty() and not eave.is_empty() else -INF
  ck(rise>1.85 and not mid.is_empty() and crown.max()-mid.max()>.30 and mid.max()-eave.max()>.80,id+tier+" actual physical barrel curvature versus straight roof profile")
  physical["actual_vault_crown_to_eave_m"]=rise
  var data=[]
  for z in [-3.5,-2.5,0.0,2.5,3.5]:
   var base=hits(roofbody,Vector2(0,z),1);var rib=hits(ribbody,Vector2(0,z),1)
   var gap=rib.min()-base.max() if not base.is_empty() and not rib.is_empty() else INF
   var relief=rib.max()-base.max() if not base.is_empty() and not rib.is_empty() else -INF
   ck(gap<=.002 and gap>=-.08 and relief>.02,id+tier+" actual native barrel-rib seated into source curved roof and raised physical relief")
   data.append({"roof_z_m":z,"physical_rib_lower_minus_roof_m":gap,"physical_rib_top_minus_roof_m":relief})
  physical["actual_vault_rib_seat_and_relief"]=data
  ck(bounds.end.y>7.96 and bounds.end.x-bounds.position.x>14.50,id+tier+" actual elongated vaulted landmark native silhouette")
 physical["actual_min_wall_recess_m"]=min_recess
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
  var p=load(HOST+"PF_URB_"+NAMES[i]+".tscn").instantiate();scene.add_child(p);p.position=Vector3(28*i,0,-36)
  await physics_frame
  ck(p.find_children("*","CollisionObject3D",true,false).is_empty() and p.find_children("*","Light3D",true,false).is_empty() and p.find_children("*","AudioStreamPlayer3D",true,false).is_empty(),IDS[i]+" actual nonplayable scene no functioning equipment or collider")
  var a=audit(p,"Near",IDS[i]);var b=audit(p,"Far",IDS[i])
  ck(a.actual_native_triangles>b.actual_native_triangles and a.actual_indexed_decoded_buffer_bytes>b.actual_indexed_decoded_buffer_bytes,IDS[i]+" actual measured lower farther LOD source density")
  ck(absf(a.actual_native_bounds[1][1]-b.actual_native_bounds[1][1])<0.05,IDS[i]+" actual native silhouette height continuity")
  rec.append({"asset_id":IDS[i],"tiers":{"Near":a,"Far":b}})
 var o={"engine":Engine.get_version_info().string,"actual_pass_count":passes,"failures":fails,"actual_original_native_scale_near_far_m":scales,"actual_native_drafts":rec,"scope":"Actual distinct non-playable dome and vaulted hall draft native scenery. Actual closed indexed source geometry, real radial/arched depth, roof curvature and source rib contact/relief, verified original PBR and stock scale; no live map or operational structure, no GPU/performance/whole art claim."}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(o,"  "));f.close()
 print("CURVED_LANDMARK_DRAFT_ACTUAL ",passes," failure count ",fails.size()," ",fails.slice(0,20))
 quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("run")

extends SceneTree
const HOST="res://civic-connected-curved-backdrops/"
const IDS=["J-DISTANT_BUILDING-006","J-DISTANT_BUILDING-007"]
const NAMES=["ElmbridgeTwinGallery","CrescentrowSweepFront"]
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
  var o=p.actual_optimization[tier][role]
  if o.get("accepted_exact_compaction",false):
   ck(o.all_expanded_attribute_corners==idx.size() and o.actual_expanded_encoded_corner_row_mismatches==0 and o.actual_expanded_attribute_row_mismatches==0 and o.actual_position_mismatches==0,id+tier+" accepted exact all expanded raw and decoded attribute rows "+role)
   ck(o.max_normal_delta==0.0 and o.max_uv_delta==0.0 and o.max_tangent_delta==0.0 and o.candidate_actual_encoded_buffer_bytes<o.prior_actual_encoded_buffer_bytes and o.candidate_vertices==v.size(),id+tier+" actual exact reduced encoded buffers "+role)
  else:
   # Same source mesh is returned if no benefit or format/equality guard rejects; no optimization claim.
   ck(o.has("accepted_exact_compaction") and (o.has("reason") or o.get("prior_vertices",-1)==v.size()),id+tier+" actual fail-closed unchanged native source "+role)
  var surf=m.mesh.get("_surfaces")[0]
  var actual_encoded_bytes=surf.vertex_data.size()+surf.attribute_data.size()+surf.index_data.size()
  if o.get("accepted_exact_compaction",false):ck(actual_encoded_bytes==o.candidate_actual_encoded_buffer_bytes,id+tier+" scene mesh actual byte count "+role)
  var data_bytes=v.size()*48+idx.size()*4
  ck(data_bytes<idx.size()*48,id+tier+" actual native indexed lower decoded source buffer bytes")
  role_reports[role]={"actual_unique_native_vertices":v.size(),"actual_triangles":ct,"actual_physical_closed_components":rec.size(),"actual_raw_native_vertex_sha256":sha(v.to_byte_array()),"actual_raw_native_index_sha256":sha(idx.to_byte_array()),"actual_raw_native_normal_sha256":sha(norm.to_byte_array()),"actual_raw_native_uv0_sha256":sha(uv.to_byte_array()),"actual_smallest_closed_positive_volume":minvol,"actual_raw_buffer_bytes":data_bytes,"actual_serialized_native_buffer_bytes":actual_encoded_bytes,"exact_native_compaction":o}
  bytes+=data_bytes;total_tri+=ct;total_v+=v.size();count_parts+=rec.size()
  if first:bounds=m.mesh.get_aabb();first=false
  else:bounds=bounds.merge(m.mesh.get_aabb())
 var physical={};var min_recess=INF;var all_recess_samples={}
 for name in p.actual_records[tier].samples:
  var sample=p.actual_records[tier].samples[name]
  var turn=-float(sample.yaw);var rotated=PackedVector3Array()
  for x in combined:rotated.append(x.rotated(Vector3.UP,turn))
  var ins=hits(rotated,Vector2(sample.inside_x,sample.height),2)
  var outside=hits(rotated,Vector2(sample.outside_x,sample.height),2)
  # Independent local depth sample: limit to this actual facade edge, not far wall.
  var a=ins.filter(func(z):return absf(z-float(sample.front))<.55)
  var b=outside.filter(func(z):return absf(z-float(sample.front))<.55)
  var recess=b.max()-a.max() if not a.is_empty() and not b.is_empty() else -INF
  ck(recess>0.23,id+tier+" physical real inset across exact polygon face "+name)
  min_recess=minf(min_recess,recess);all_recess_samples[name]=recess
 physical["actual_min_window_or_blind_bay_recess_m"]=min_recess
 physical["actual_each_edge_row_native_ray_recess_m"]=all_recess_samples
 if id==IDS[0]:
  var neg=hits(combined,Vector2(0,2),2);var pos=hits(combined,Vector2(0,5.7),2)
  ck(neg.is_empty() and not pos.is_empty(),id+tier+" true geometric below-gallery open void and upper actual gallery body")
  var left=hits(combined,Vector2(-4.65,1.5),2);var right=hits(combined,Vector2(4.65,1.5),2)
  ck(not left.is_empty() and not right.is_empty(),id+tier+" actual separate physical lower wing positives")
  var gallery=hits(combined,Vector2(0,0),1);var outside=hits(combined,Vector2(0,2.0),1)
  ck(not gallery.is_empty() and gallery.min()>4.60 and gallery.max()>7.5 and outside.is_empty(),id+tier+" actual elevated gallery underside and roof body; beyond gallery remains physically empty")
  var ljoin=hits(combined,Vector2(-2.40,0),1);var rjoin=hits(combined,Vector2(2.40,0),1)
  var ls=ljoin.filter(func(y):return y>4.60 and y<5.05);var rs=rjoin.filter(func(y):return y>4.60 and y<5.05)
  ck(not ls.is_empty() and not rs.is_empty() and ljoin.max()>9.3 and rjoin.max()>9.3,id+tier+" actual physical seated high gallery ends overlap original fictional wing envelopes")
  physical={"actual_min_window_or_blind_bay_recess_m":min_recess,"actual_each_edge_row_native_ray_recess_m":all_recess_samples,"actual_open_lower_gap_hit_count":neg.size(),"actual_gallery_body_positive_hits":pos.size(),"actual_underside_m":gallery.min() if not gallery.is_empty() else -INF,"actual_gallery_roof_m":gallery.max() if not gallery.is_empty() else -INF,"actual_outside_gallery_gap_hit_count":outside.size(),"actual_l_r_gallery_end_lower_cap_hits":[ls.size(),rs.size()]}
  ck(bounds.end.y>10.1,id+tier+" true actual separate roof-top wing silhouettes")
 else:
  var neg=hits(combined,Vector2(0,4),1);var neg_outer=hits(combined,Vector2(7.6,7.5),1)
  ck(neg.is_empty() and neg_outer.is_empty(),id+tier+" actual central and outer negative rays of annular footprint")
  var roofs=[]
  for x in [-4.2,0.0,4.2]:
   var pnt=hits(combined,Vector2(x,7.0),1)
   ck(not pnt.is_empty() and pnt.max()>8.8,id+tier+" actual curved roof positive each sampled section")
   roofs.append(pnt.max() if not pnt.is_empty() else -INF)
  # Actual midpoint outward plinth silhouette exceeds both away-from-center sampled outward stations.
  var ctr=hits(combined,Vector2(0,.2),2);var l=hits(combined,Vector2(-5.6,.2),2);var r=hits(combined,Vector2(5.6,.2),2)
  var sag=ctr.max()-maxf(l.max(),r.max()) if not ctr.is_empty() and not l.is_empty() and not r.is_empty() else -INF
  ck(sag>1.7,id+tier+" real curved outward plinth silhouette sag, not box facade")
  physical={"actual_min_window_or_blind_bay_recess_m":min_recess,"actual_each_edge_row_native_ray_recess_m":all_recess_samples,"actual_curved_roof_heights_m":roofs,"actual_central_negative_hits":neg.size(),"actual_outer_negative_hits":neg_outer.size(),"actual_outward_curve_sag_m":sag}
  ck(bounds.end.y>=9.19,id+tier+" actual preserved swept roof silhouette height")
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
 var o={"engine":Engine.get_version_info().string,"actual_pass_count":passes,"failures":fails,"actual_original_native_scale_near_far_m":scales,"actual_native_drafts":rec,"scope":"Actual two original nonplayable connected/curved backdrop drafts; true elevated gallery void, eight-facet annular-sector sweep, physical recesses, distinct roof extents and exact source scale; guarded prior exact raw compaction per role, no live map, operational mechanisms or native GPU/performance/full art claim."}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(o,"  "));f.close()
 print("CONNECTED_CURVED_DRAFT_ACTUAL ",passes," failure count ",fails.size()," ",fails.slice(0,20))
 quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("run")

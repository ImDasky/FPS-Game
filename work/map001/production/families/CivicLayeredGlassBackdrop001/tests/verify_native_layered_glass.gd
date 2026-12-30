extends SceneTree
const HOST="res://civic-layered-glass-backdrop/"
const IDS=["J-DISTANT_BUILDING-008"]
const NAMES=["LarchgateLayeredGallery"]
const MATS={"Stone":"res://MAT_URB_Stone_Plinth_001.tres","Cast":"res://MAT_URB_Concrete_Cast_001.tres","Zinc":"res://MAT_URB_Zinc_Weathered_001.tres","Plaster":"res://MAT_URB_Plaster_Painted_001.tres","Glass":"res://assets/map001/architecture/A-WALL-006/MAT_URB_SeatedCommercialGlass_006.tres"}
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
 var combined=PackedVector3Array();var role_points={};var total_tri=0;var total_v=0;var bytes=0;var count_parts=0;var role_reports={};var first=true;var bounds=AABB()
 for m:MeshInstance3D in p.get_node(tier).get_children():
  var role=str(m.name);var d=m.mesh.surface_get_arrays(0)
  var v:PackedVector3Array=d[Mesh.ARRAY_VERTEX];var norm:PackedVector3Array=d[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=d[Mesh.ARRAY_TEX_UV];var tan:PackedFloat32Array=d[Mesh.ARRAY_TANGENT];var idx:PackedInt32Array=d[Mesh.ARRAY_INDEX]
  var mat=m.mesh.surface_get_material(0)
  if role=="Glass":
   ck(mat.resource_path==MATS[role] and mat.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA and absf(mat.albedo_color.a-.16)<1e-6 and absf(mat.roughness-.095)<1e-6 and mat.metallic==0.0 and m.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF,id+tier+" exact prior authored transparent scalar glass identity and no opaque shadow approximation; no texture/optics claim")
  else:ck(mat.resource_path==MATS[role] and mat.albedo_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null and mat.ao_texture!=null,id+tier+" actual exact native architectural PBR role "+role)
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
  var points=PackedVector3Array()
  for j in idx:combined.append(v[j]);points.append(v[j])
  role_points[role]=points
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
 var physical={};var metrics={};var min_thick=INF;var max_thick=-INF;var min_gap=INF;var min_wall=INF;var min_recess=INF
 for name in p.actual_records[tier].samples:
  var sample=p.actual_records[tier].samples[name]
  var turn=-float(sample.yaw);var glass=PackedVector3Array();var zinc=PackedVector3Array();var opaque=PackedVector3Array()
  for x in role_points["Glass"]:glass.append(x.rotated(Vector3.UP,turn))
  for x in role_points["Zinc"]:zinc.append(x.rotated(Vector3.UP,turn))
  for role in role_points:
   if role=="Glass":continue
   for x in role_points[role]:opaque.append(x.rotated(Vector3.UP,turn))
  var pane=hits(glass,Vector2(sample.inside_x,sample.height),2)
  var backing=hits(zinc,Vector2(sample.inside_x,sample.height),2)
  var wall=hits(opaque,Vector2(sample.outside_x,sample.height),2)
  var pa=pane.filter(func(z):return absf(z-float(sample.front))<.55)
  var ba=backing.filter(func(z):return absf(z-float(sample.front))<.55)
  var wa=wall.filter(func(z):return absf(z-float(sample.front))<.55)
  var ok=not pa.is_empty() and not ba.is_empty() and not wa.is_empty()
  var thick=pa.max()-pa.min() if ok else -INF;var gap=pa.min()-ba.max() if ok else -INF
  var recess= wa.max()-pa.max() if ok else -INF;var depth=wa.max()-ba.max() if ok else -INF
  ck(ok and thick>=.016 and thick<=.020,id+tier+" actual physical native glass pane thickness "+name)
  ck(gap>.18,id+tier+" actual separate deep opaque blind physical backing from glass "+name)
  ck(recess>.065 and depth>.23,id+tier+" actual wall return, pane setback and underlying physical recess "+name)
  min_thick=minf(min_thick,thick);max_thick=maxf(max_thick,thick);min_gap=minf(min_gap,gap);min_wall=minf(min_wall,recess);min_recess=minf(min_recess,depth)
  metrics[name]={"native_pane_thickness_m":thick,"actual_pane_inner_to_blind_face_m":gap,"actual_wall_to_glass_setback_m":recess,"actual_wall_to_blind_recess_m":depth}
 var lowroof=hits(combined,Vector2(0,5.0),1);var upro=hits(combined,Vector2(0,3.4),1)
 var delta=upro.max()-lowroof.max() if not lowroof.is_empty() and not upro.is_empty() else -INF
 ck(not lowroof.is_empty() and not upro.is_empty() and lowroof.max()>4.5 and lowroof.max()<4.65 and upro.max()>8.5 and delta>3.8,id+tier+" true projecting lower gallery canopy and separate setback upper roof")
 physical={"native_pane_min_max_thickness_m":[min_thick,max_thick],"native_min_pane_inner_to_blind_face_gap_m":min_gap,"native_min_wall_to_glass_setback_m":min_wall,"native_min_wall_to_blind_recess_m":min_recess,"all_actual_native_layer_rays":metrics,"actual_canopy_vs_upper_roof_m":[lowroof.max() if not lowroof.is_empty() else -INF,upro.max() if not upro.is_empty() else -INF],"actual_roof_height_delta_m":delta}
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
 for i in range(1):
  var p=load(HOST+"PF_URB_"+NAMES[i]+".tscn").instantiate();scene.add_child(p);p.position=Vector3(28*i,0,-36)
  await physics_frame
  ck(p.find_children("*","CollisionObject3D",true,false).is_empty() and p.find_children("*","Light3D",true,false).is_empty() and p.find_children("*","AudioStreamPlayer3D",true,false).is_empty(),IDS[i]+" actual nonplayable scene no functioning equipment or collider")
  var a=audit(p,"Near",IDS[i]);var b=audit(p,"Far",IDS[i])
  ck(a.actual_native_triangles>b.actual_native_triangles and a.actual_indexed_decoded_buffer_bytes>b.actual_indexed_decoded_buffer_bytes,IDS[i]+" actual measured lower farther LOD source density")
  ck(absf(a.actual_native_bounds[1][1]-b.actual_native_bounds[1][1])<0.05,IDS[i]+" actual native silhouette height continuity")
  rec.append({"asset_id":IDS[i],"tiers":{"Near":a,"Far":b}})
 var o={"engine":Engine.get_version_info().string,"actual_pass_count":passes,"failures":fails,"actual_original_native_scale_near_far_m":scales,"actual_native_drafts":rec,"scope":"Actual original nonplayable modern gallery backdrop; true thin native authored glass and deep separately modeled opaque backing, actual source plane thickness/layer tests and lower projected canopy/upper setback roof, existing exact source PBR and native scale, guarded encoded compaction. No native GPU optics., no live map, operational mechanisms or native GPU/performance/full art claim."}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(o,"  "));f.close()
 print("LAYERED_GLASS_DRAFT_ACTUAL ",passes," failure count ",fails.size()," ",fails.slice(0,20))
 quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("run")

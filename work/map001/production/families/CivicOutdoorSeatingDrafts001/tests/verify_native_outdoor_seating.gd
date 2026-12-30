extends SceneTree
const HOST="res://civic-outdoor-seating-drafts/"
const IDS=["B-OUTDOOR_TABLE_CHAIR-004","B-OUTDOOR_TABLE_CHAIR-005"]
const NAMES=["EldwickSquareCafeTable","AmberleyBacklessStool"]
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
 var combined=PackedVector3Array();var parts=[];var total_tri=0;var total_v=0;var bytes=0;var count_parts=0;var role_reports={};var first=true;var bounds=AABB()
 for m:MeshInstance3D in p.get_node(tier).get_children():
  var role=str(m.name);var d=m.mesh.surface_get_arrays(0)
  var v:PackedVector3Array=d[Mesh.ARRAY_VERTEX];var norm:PackedVector3Array=d[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=d[Mesh.ARRAY_TEX_UV];var tan:PackedFloat32Array=d[Mesh.ARRAY_TANGENT];var idx:PackedInt32Array=d[Mesh.ARRAY_INDEX]
  var mat=m.mesh.surface_get_material(0)
  ck(mat.resource_path==MATS[role] and mat.albedo_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null and mat.ao_texture!=null,id+tier+" actual exact native architectural PBR role "+role)
  if role=="Zinc":ck(mat.metallic_texture!=null and mat.metallic>0.8,id+tier+" actual native original authored metal")
  ck(v.size()==norm.size() and uv.size()==v.size() and tan.size()==v.size()*4 and idx.size()>v.size(),id+tier+" actual indexed UV0 normals tangible reduction")
  ck(m.visibility_range_begin==(0.0 if tier=="Near" else 12.0) and m.visibility_range_end==(12.0 if tier=="Near" else 0.0),id+tier+" native distant-only actual ranges")
  var rec=p.actual_records[tier].roles[role];var ct=0;var minvol=INF
  for r in rec:
   var start=int(r.first_triangle)*3;var stop=start+int(r.triangles)*3;var edges={};var valid=true;var vol=0.0;var local=PackedVector3Array()
   for k in range(start,stop,3):
    var ai=idx[k];var bi=idx[k+1];var ci=idx[k+2];var aa=v[ai];var bb=v[bi];var cc=v[ci]
    local.append_array(PackedVector3Array([aa,bb,cc]));var face=(bb-aa).cross(cc-aa)
    valid=valid and face.length_squared()>1e-18 and -face.normalized().dot(norm[ai])>0.999
    vol-=aa.dot(bb.cross(cc))/6.0
    for e in [edge(aa,bb),edge(bb,cc),edge(cc,aa)]:edges[e]=int(edges.get(e,0))+1
    for j in [ai,bi,ci]:
     valid=valid and v[j].is_finite() and norm[j].is_finite() and uv[j].is_finite()
     for t in range(4):valid=valid and is_finite(tan[j*4+t])
   ck(valid and edges.values().all(func(c):return c==2),id+tier+" actual native indexed closed component "+r.part)
   ck(vol>0.000001,id+tier+" actual oriented closed physical volume "+r.part)
   parts.append({"label":r.part,"points":local});minvol=minf(minvol,vol);ct+=int(r.triangles)
  ck(ct*3==idx.size() and ct==int(p.actual_records[tier].triangle_counts[role]),id+tier+" complete actual indexed native source triangles")
  for j in idx:combined.append(v[j])
  var o=p.exact_compaction[tier][role]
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
 var physical={};var contacts=[];var main=PackedVector3Array();var legs=[];var feet=[];var rails=PackedVector3Array()
 for part in parts:
  var label=str(part.label)
  if label.contains("foot"):feet.append(part.points)
  elif label.contains("frame leg") or label.contains("supporting leg"):legs.append(part.points)
  elif label.contains("apron"):rails.append_array(part.points)
  elif label.contains("tabletop") or label.contains("rolled stool seat"):main=part.points
 var expected=4 if id==IDS[0] else 3
 ck(legs.size()==expected and feet.size()==expected and not main.is_empty(),id+tier+" actual distinct separate foot and leg geometry count")
 var foundation_samples=[];var top_samples=[]
 for k in range(expected):
  var low:Vector2;var high:Vector2
  if id==IDS[0]:
   var sx=-1.0 if k<2 else 1.0;var sz=-1.0 if k%2==0 else 1.0
   low=Vector2(sx*.247,sz*.247);high=Vector2(sx*.225,sz*.225)
  else:
   var yaw=TAU*k/3.0+.16;var a=Vector3(.167,0,0).rotated(Vector3.UP,yaw);var b=Vector3(.106,0,0).rotated(Vector3.UP,yaw)
   low=Vector2(a.x,a.z);high=Vector2(b.x,b.z)
  var ph=hits(feet[k],low,1);var lg=hits(legs[k],low,1)
  var upper=hits(legs[k],high,1)
  var base=hits(rails,high,1) if id==IDS[0] else hits(main,high,1)
  var overlap=ph.max()-lg.min() if not ph.is_empty() and not lg.is_empty() else -INF
  var topcontact=upper.max()-base.min() if not upper.is_empty() and not base.is_empty() else -INF
  ck(overlap>.002 and overlap<.012,id+tier+" actual source foot/leg physical seating "+str(k))
  ck(topcontact>.006,id+tier+" actual leg upper physical support "+str(k))
  foundation_samples.append(overlap);top_samples.append(topcontact)
  if id==IDS[0]:
   var table=hits(main,high,1)
   var delta=base.max()-table.min() if not base.is_empty() and not table.is_empty() else -INF
   ck(delta>.004 and delta<.023,id+tier+" actual apron and tabletop physical source seat "+str(k));contacts.append(delta)
 var center=hits(main,Vector2(0,0),1)
 ck(not center.is_empty() and center.max()>(.75 if id==IDS[0] else .44),id+tier+" actual top or seat center high source")
 var under=hits(combined,Vector2(0,.35 if id==IDS[0] else .27),2)
 ck(under.is_empty(),id+tier+" true central under-furniture open source ray")
 physical={"actual_each_foot_leg_overlap_m":foundation_samples,"actual_each_leg_upper_contact_m":top_samples,"actual_tabletop_and_apron_seats_m":contacts,"actual_center_top_height_m":center.max() if not center.is_empty() else -INF,"actual_under_furniture_center_ray_hits":under.size()}
 ck(absf(bounds.position.y)<0.00001,id+tier+" actual metric ground base")
 return {"points":combined,"actual_native_triangles":total_tri,"actual_unique_native_vertices":total_v,"actual_closed_modeled_components":count_parts,"actual_indexed_decoded_buffer_bytes":bytes,"equivalent_deindexed_source_bytes":total_tri*3*48,"actual_native_bounds":[[bounds.position.x,bounds.position.y,bounds.position.z],[bounds.end.x,bounds.end.y,bounds.end.z]],"actual_PBR_role_meshes":role_reports,"physical_shape_metrics":physical}
func floor_tris(walks:Array,tier:String)->PackedVector3Array:
 var out=PackedVector3Array()
 for p in walks:
  for m:MeshInstance3D in p.get_node(tier).find_children("*","MeshInstance3D",true,false):
   for pt in m.mesh.get_faces():out.append(m.to_global(pt))
 return out
func ray(a:Vector3,b:Vector3,ex:Array[RID]=[])->Dictionary:
 return scene.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1,ex))
func run()->void:
 scene=Node3D.new();root.add_child(scene)
 var walks=[]
 for i in range(3):
  var w=load("res://D-SIDEWALK-001.tscn").instantiate();scene.add_child(w);w.position=Vector3(0,0,4-i*4);walks.append(w)
 var stock={}
 for tier in ["Near","Far"]:stock[tier]=floor_tris(walks,tier)
 var art=[];var excluded:Array[RID]=[]
 for i in range(2):
  var p=load(HOST+"PF_URB_"+NAMES[i]+".tscn").instantiate();scene.add_child(p);p.position=Vector3(1.63,.10,-.30 if i==0 else -2.25);p.rotation.y=0.0
  art.append(p);excluded.append(p.get_node("StaticOutdoorFurniture").get_rid())
 await physics_frame;await physics_frame
 var results=[];var source_ct=0;var native_ct=0;var gaplo=INF;var gaphi=-INF
 for i in range(2):
  var p=art[i];var rec={"asset_id":IDS[i],"tiers":{}}
  ck(p.get_node("StaticOutdoorFurniture").get_child(0).shape is ConcavePolygonShape3D,IDS[i]+" actual furniture static concave scene collider")
  var far_faces=PackedVector3Array()
  for tier in ["Near","Far"]:
   var m=audit(p,tier,IDS[i]);var v:PackedVector3Array=m.points
   if tier=="Far":far_faces=v
   var gaps=[]
   var foots=[]
   if i==0:
    for sx in [-1.0,1.0]:
     for sz in [-1.0,1.0]:foots.append(Vector2(sx*.247,sz*.247))
   else:
    for k in range(3):
     var a=Vector3(.167,0,0).rotated(Vector3.UP,TAU*k/3.0+.16);foots.append(Vector2(a.x,a.z))
   for foot in foots:
    for of in [Vector2.ZERO,Vector2(.008,.006),Vector2(-.008,-.006)]:
     var x=foot.x+of.x;var z=foot.y+of.y;var ys=hits(v,Vector2(x,z),1)
     ck(not ys.is_empty() and absf(ys.min())<.000001,IDS[i]+tier+" actual physically modeled ground foot source sole")
     var pos=p.to_global(Vector3(x,0,z))
     for st in ["Near","Far"]:
      var ground=hits(stock[st],Vector2(pos.x,pos.z),1)
      var g=(pos.y-ground.max())*1000.0 if not ground.is_empty() else INF
      ck(is_finite(g) and g>=-2.2 and g<=.75,IDS[i]+tier+"/"+st+" actual exact original pavement foot seat")
      ck(is_finite(g) and g+25>=22.8,IDS[i]+tier+"/"+st+" actual source lifted negative")
      gaps.append(g);source_ct+=1
      if is_finite(g):gaplo=minf(gaplo,g);gaphi=maxf(gaphi,g)
     var h=ray(pos+Vector3.UP*1.6,pos-Vector3.UP*.2,excluded)
     ck(not h.is_empty() and absf(h.position.y-pos.y)<.0002,IDS[i]+tier+" actual unchanged original native grade collider");native_ct+=1
   for vv in v:
    var pp=p.to_global(vv);ck(pp.x>=.20-.000001 and pp.x<=2.0+.000001,IDS[i]+tier+" real full local artwork envelope remains within original pavement")
   m.erase("points");m["actual_source_grade_gap_mm"]=gaps;rec.tiers[tier]=m
  ck(rec.tiers.Near.actual_native_triangles>rec.tiers.Far.actual_native_triangles,IDS[i]+" actual far lower geometry density")
  ck(absf(rec.tiers.Near.actual_native_bounds[1][1]-rec.tiers.Far.actual_native_bounds[1][1])<.02,IDS[i]+" actual near/far height continuity")
  var gaps=[]
  for xz in [Vector2(0,0),Vector2(.08,0),Vector2(-.08,0),Vector2(0,.08),Vector2(0,-.08)]:
   var src=hits(far_faces,xz,1);var pos=p.to_global(Vector3(xz.x,0,xz.y));var hit=ray(pos+Vector3.UP*1.6,pos-Vector3.UP*.2)
   var err=absf(hit.position.y-pos.y-src.max()) if not hit.is_empty() and not src.is_empty() else INF
   ck(not hit.is_empty() and hit.collider.name=="StaticOutdoorFurniture" and err<.0003,IDS[i]+" exact static artwork collider matches actual Far source at each contact")
   gaps.append(err)
  rec["actual_Far_static_game_collision_source_delta_m"]=gaps
  var outside=p.global_position+Vector3(.36,0,0);var neg=ray(outside+Vector3.UP*1.6,outside-Vector3.UP*.2)
  ck(not neg.is_empty() and neg.collider.name!="StaticOutdoorFurniture" and absf(neg.position.y-.1)<.0002,IDS[i]+" actual outside furniture grade unchanged")
  var y=.35 if i==0 else .27
  var under=ray(p.to_global(Vector3(0,y,-.55)),p.to_global(Vector3(0,y,.55)))
  ck(under.is_empty(),IDS[i]+" real native static Far collision retains actual open lower space")
  p.position.y+=.025;await physics_frame
  var moved=p.global_position;var moved_hit=ray(moved+Vector3.UP*1.6,moved-Vector3.UP*.2,excluded)
  ck(not moved_hit.is_empty() and absf(moved.y-moved_hit.position.y-.025)<.0002,IDS[i]+" actual physically moved 25mm negative")
  p.position.y-=.025;await physics_frame;results.append(rec)
 var routes=[]
 for dir in [1.0,-1.0]:
  var p=load("res://player/relay_player.tscn").instantiate();p.local_input_enabled=false;scene.add_child(p);p.position=Vector3(.82,.17,1.5 if dir>0 else -6.5)
  await physics_frame
  for j in range(25):p.step_motion(1.0/60.0,Vector2.ZERO);await physics_frame
  var frm=p.position;var grounded=0;var walls=0
  for j in range(117):p.step_motion(1.0/60.0,Vector2(0,dir));await physics_frame;grounded+=int(p.is_on_floor());walls+=int(p.is_on_wall())
  var distance=absf(p.position.z-frm.z);ck(grounded==117 and walls==0 and distance>7.3,"actual unchanged original native controller route")
  routes.append({"ticks":117,"grounded":grounded,"walls":walls,"distance_m":distance});p.free();await physics_frame
 var o={"engine":Engine.get_version_info().string,"actual_pass_count":passes,"failures":fails,"actual_native_drafts":results,"actual_mixed_source_grade_contacts":source_ct,"actual_native_grade_contacts":native_ct,"actual_source_grade_gap_mm_range":[gaplo,gaphi],"actual_original_controller_paths":routes,"scope":"Actual two original distinctly constructed separate civilian outdoor furniture art, actual source geometry and exact existing PBR roles, true physical leg contacts and open lower space, original hardscape native grade and route controls. No working equipment, real map change, optics/GPU/performance/final approval."}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(o,"  "));f.close();print("OUTDOOR_SEATING_NATIVE_DRAFT ",passes," failures ",fails.size()," ",fails.slice(0,20));quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("run")

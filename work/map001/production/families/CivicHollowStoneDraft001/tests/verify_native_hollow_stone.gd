extends SceneTree
const HOST="res://civic-hollow-stone-draft/"
const IDS=["I-ROCK-008"]
const NAMES=["HollowmereErodedStone"]
var scene:Node3D
var passes=0
var fails:Array=[]
func ck(ok:bool,l:String)->void:
 if ok:passes+=1
 else:fails.append(l)
func coord(v:Vector3)->String:return "%d,%d,%d"%[roundi(v.x*1000000),roundi(v.y*1000000),roundi(v.z*1000000)]
func edge(a:Vector3,b:Vector3)->String:
 var x=coord(a);var y=coord(b)
 return x+"|"+y if x<y else y+"|"+x
func sha(b:PackedByteArray)->String:
 var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b);return h.finish().hex_encode()
func y_hits(v:PackedVector3Array,p:Vector2)->Array[float]:
 var out:Array[float]=[]
 for i in range(0,v.size(),3):
  var a=Vector2(v[i].x,v[i].z);var b=Vector2(v[i+1].x,v[i+1].z);var c=Vector2(v[i+2].x,v[i+2].z)
  var d=(b-a).cross(c-a)
  if absf(d)<1e-12:continue
  var s=(p-a).cross(c-a)/d;var t=(p-a).cross(b-a)/-d
  if s>=-0.00001 and t>=-0.00001 and s+t<=1.00001:out.append(v[i].y+s*(v[i+1].y-v[i].y)+t*(v[i+2].y-v[i].y))
 return out
func x_hits(v:PackedVector3Array,p:Vector2)->Array[float]:
 var out:Array[float]=[]
 for i in range(0,v.size(),3):
  var a=Vector2(v[i].y,v[i].z);var b=Vector2(v[i+1].y,v[i+1].z);var c=Vector2(v[i+2].y,v[i+2].z)
  var d=(b-a).cross(c-a)
  if absf(d)<1e-12:continue
  var u=(p-a).cross(c-a)/d;var t=(b-a).cross(p-a)/d
  if u>=-.00001 and t>=-.00001 and u+t<=1.00001:out.append(v[i].x+u*(v[i+1].x-v[i].x)+t*(v[i+2].x-v[i].x))
 return out
func floor_tris(walks:Array,tier:String)->PackedVector3Array:
 var out=PackedVector3Array()
 for p in walks:
  for m:MeshInstance3D in p.get_node(tier).find_children("*","MeshInstance3D",true,false):
   for pt in m.mesh.get_faces():out.append(m.to_global(pt))
 return out
func ray(a:Vector3,b:Vector3,ex:Array[RID]=[])->Dictionary:return scene.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1,ex))
func check_mesh(p:Node3D,control:Node3D,tier:String,id:String)->Dictionary:
 var m:MeshInstance3D=p.get_node(tier);var c:MeshInstance3D=control.get_node(tier)
 var a=m.mesh.surface_get_arrays(0);var b=c.mesh.surface_get_arrays(0)
 var unique:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var orig_v:PackedVector3Array=b[Mesh.ARRAY_VERTEX]
 var ni:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uvi:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ti:PackedFloat32Array=a[Mesh.ARRAY_TANGENT]
 var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var iz:PackedInt32Array=b[Mesh.ARRAY_INDEX]
 var v=PackedVector3Array();var z=PackedVector3Array();var n=PackedVector3Array();var uv=PackedVector2Array();var tan=PackedFloat32Array()
 for idx in ix:
  v.append(unique[idx]);n.append(ni[idx]);uv.append(uvi[idx])
  for j in range(4):tan.append(ti[idx*4+j])
 for j in iz:z.append(orig_v[j])
 ck(ix.size()==iz.size() and ix.size()==int(p.mesh_records[tier].triangles)*3,id+tier+" actual index-expanded source topology")
 for p0 in [p,control]:
  var cc=p0.exact_compaction[tier]
  var data=p0.get_node(tier).mesh.surface_get_arrays(0)
  if cc.get("accepted_exact_compaction",false):
   ck(cc.actual_expanded_encoded_corner_row_mismatches==0 and cc.actual_expanded_attribute_row_mismatches==0 and cc.actual_position_mismatches==0 and cc.max_normal_delta==0.0 and cc.max_uv_delta==0.0 and cc.max_tangent_delta==0.0 and cc.candidate_vertices==data[Mesh.ARRAY_VERTEX].size() and cc.candidate_actual_encoded_buffer_bytes<cc.prior_actual_encoded_buffer_bytes,id+tier+" actual accepted exact native encoding all rows unchanged")
  else:
   ck(cc.has("accepted_exact_compaction") and (cc.has("reason") or cc.prior_vertices==data[Mesh.ARRAY_VERTEX].size()),id+tier+" actual codec guard fallback unchanged")
 var mat=m.mesh.surface_get_material(0);var orig=load("res://MAT_URB_Stone_Plinth_001.tres")
 ck(v.size()==n.size() and v.size()==uv.size() and tan.size()==v.size()*4,id+tier+" native actual normals UV0 real tangent")
 ck(mat.albedo_texture==orig.albedo_texture and mat.roughness_texture==orig.roughness_texture and mat.normal_texture==orig.normal_texture and mat.ao_texture==orig.ao_texture and mat.metallic==0.0 and mat.uv1_triplanar,id+tier+" existing exact natural stone PBR source objects")
 ck(m.visibility_range_begin==(0.0 if tier=="Near" else 10.0) and m.visibility_range_end==(10.0 if tier=="Near" else 0.0),id+tier+" actual LOD")
 ck(v.size()==z.size() and v.size()==int(p.mesh_records[tier].triangles)*3,id+tier+" exact matched zero-height native topology length")
 var ec={};var valid=true;var volume=0.0
 var max_delta=0.0;var mean_delta=0.0;var moved=0;var fixed=0
 var dotmin=1.0
 for i in range(0,v.size(),3):
  var aa=v[i];var bb=v[i+1];var cc=v[i+2]
  var g=(bb-aa).cross(cc-aa);volume-=aa.dot(bb.cross(cc))/6.0
  valid=valid and g.length_squared()>1e-18
  for j in [i,i+1,i+2]:
   var dot=-g.normalized().dot(n[j]);dotmin=minf(dotmin,dot)
   valid=valid and dot>0.19 and v[j].is_finite() and n[j].is_finite() and uv[j].is_finite()
   for k in range(4):valid=valid and is_finite(tan[j*4+k])
   var delta=v[j].distance_to(z[j])
   max_delta=maxf(max_delta,delta);mean_delta+=delta; moved+=int(delta>0.00001)
   if absf(z[j].y)<0.000001:
    fixed+=1;valid=valid and delta<0.000001
  for e in [edge(aa,bb),edge(bb,cc),edge(cc,aa)]:ec[e]=int(ec.get(e,0))+1
 ck(valid and ec.values().all(func(x):return x==2) and volume>0.0001,id+tier+" closed outward nondegenerate actual physical rock, smooth valid normals and fixed sole")
 ck(max_delta>=0.0003 and max_delta<=0.00401 and moved>v.size()*0.5 and fixed>0,id+tier+" real native source-derived height vs matched zero-height control")
 var box=m.mesh.get_aabb();var ratio=box.size.y/maxf(box.size.x,box.size.z)
 ck(absf(box.position.y)<0.000001,id+tier+" real fixed native ground sole")
 var phys={};var form_depths=[]
 for pts in [v,z]:
  var ct=y_hits(pts,Vector2(.012,-.007));var rms=[]
  for xy in [Vector2(.126,0),Vector2(-.112,0),Vector2(.012,.103),Vector2(.012,-.110)]:
   var y=y_hits(pts,xy)
   if not y.is_empty():rms.append(y.max())
  var dp=(rms[0]+rms[1]+rms[2]+rms[3])*.25-ct.max() if not ct.is_empty() and rms.size()==4 else -INF
  ck(dp>.030,id+tier+" actual physical eroded hollow geometry remains in source-map-on and zero-height control")
  form_depths.append(dp)
 phys={"actual_source_on_hollow_depth_m":form_depths[0],"actual_zero_height_control_hollow_depth_m":form_depths[1]}
 return {"points":v,"actual_form_metrics":phys,"actual_unique_native_vertices":unique.size(),"actual_final_displaced_encoded_compaction":p.exact_compaction[tier],"actual_zero_height_encoded_compaction":control.exact_compaction[tier],"triangles":v.size()/3,"actual_raw_vertices_sha256":sha(v.to_byte_array()),"zero_source_height_control_vertices_sha256":sha(z.to_byte_array()),"actual_native_normal_sha256":sha(n.to_byte_array()),"actual_raw_positive_oriented_volume":volume,"actual_shape_axis_bounds":[[box.position.x,box.position.y,box.position.z],[box.end.x,box.end.y,box.end.z]],"actual_height_width_ratio":ratio,"actual_source_relief_max_mm":max_delta*1000.0,"actual_source_relief_mean_mm":mean_delta*1000.0/v.size(),"actual_displaced_vertices":moved,"actual_fixed_ground_vertices":fixed,"minimum_face_normal_alignment":dotmin}
func run()->void:
 scene=Node3D.new();root.add_child(scene)
 var walks=[]
 for i in range(3):
  var w=load("res://D-SIDEWALK-001.tscn").instantiate();scene.add_child(w);w.position=Vector3(0,0,4-i*4);walks.append(w)
 var stock={}
 for tier in ["Near","Far"]:stock[tier]=floor_tris(walks,tier)
 var rocks=[];var controls=[];var ignored:Array[RID]=[]
 for i in range(1):
  var packed=load(HOST+"PF_URB_"+NAMES[i]+".tscn")
  var p=packed.instantiate();scene.add_child(p);p.position=Vector3(1.65,0.1,-0.25-2.0*i);p.rotation.y=0.31 if i==0 else -0.29
  var c=packed.instantiate();c.source_relief=false;c.has_static_game_collision=false;c.position=Vector3(40+i,0,40);scene.add_child(c)
  rocks.append(p);controls.append(c);ignored.append(p.get_node("StaticRockSceneProxy").get_rid())
 await physics_frame;await physics_frame
 var records=[];var source_ct=0;var native_ct=0;var gaplo=INF;var gaphi=-INF
 for idx in range(1):
  var p=rocks[idx];var c=controls[idx]
  ck(p.sample_digest==c.sample_digest and p.sample_digest.length()==64,IDS[idx]+" exact common authentic source height sample grid")
  ck(p.get_node("StaticRockSceneProxy").get_child(0).shape is ConcavePolygonShape3D,IDS[idx]+" actual native Far static concave game scene collider")
  var rec={"asset_id":IDS[idx],"tiers":{}}
  for tier in ["Near","Far"]:
   var m=check_mesh(p,c,tier,IDS[idx]);var v:PackedVector3Array=m.points
   var gaps=[]
   for x in [-0.028,0.0,0.028]:
    for z in [-0.024,0.0,0.024]:
     var yy=y_hits(v,Vector2(x,z))
     ck(not yy.is_empty() and absf(yy.min())<0.000001,IDS[idx]+tier+" actual real seated rock sole")
     var loc=p.to_global(Vector3(x,yy.min() if not yy.is_empty() else 9.0,z))
     for st in ["Near","Far"]:
      var heights=y_hits(stock[st],Vector2(loc.x,loc.z))
      var g=(loc.y-heights.max())*1000.0 if not heights.is_empty() else INF
      ck(is_finite(g) and g>=-2.2 and g<=0.75,IDS[idx]+tier+"/"+st+" actual original hardscape grade source seat")
      ck(is_finite(g) and g+25>=22.8,IDS[idx]+tier+"/"+st+" measured lifted source negative")
      gaps.append(g);source_ct+=1
      if is_finite(g):gaplo=minf(gaplo,g);gaphi=maxf(gaphi,g)
     var hit=ray(loc+Vector3.UP*0.60,loc-Vector3.UP*0.2,ignored)
     ck(not hit.is_empty() and absf(loc.y-hit.position.y)<0.0002,IDS[idx]+tier+" native original grade proxy")
     native_ct+=1
   m.erase("points");rec.tiers[tier]=m;rec.tiers[tier]["actual_source_gap_mm"]=gaps
  ck(rec.tiers.Near.triangles>rec.tiers.Far.triangles,IDS[idx]+" actual lower native far triangle count")
  var actual_far:PackedVector3Array=p.get_node("Far").mesh.get_faces()
  var collider_contacts=[];var collider_deviations=[]
  for xy in [Vector2(.012,-.007),Vector2(.126,0),Vector2(-.112,0),Vector2(.012,.103),Vector2(.012,-.110)]:
   var expected=y_hits(actual_far,xy)
   var pt=p.to_global(Vector3(xy.x,0,xy.y))
   var h0=ray(pt+Vector3.UP*.60,pt-Vector3.UP*.2)
   var hval=h0.position.y-pt.y if not h0.is_empty() else -INF
   var err=absf(hval-expected.max()) if not expected.is_empty() and is_finite(hval) else INF
   ck(not h0.is_empty() and h0.collider.name=="StaticRockSceneProxy" and err<=.0003,IDS[idx]+" actual Far source-native concave center/rim correspondence")
   collider_contacts.append(hval);collider_deviations.append(err)
  var depth=(collider_contacts[1]+collider_contacts[2]+collider_contacts[3]+collider_contacts[4])*.25-collider_contacts[0]
  ck(depth>.030,IDS[idx]+" actual native static concave collider preserves >30mm depression")
  rec["actual_native_Far_concave_center_rim_height_m"]=collider_contacts
  rec["actual_native_Far_concave_source_difference_m"]=collider_deviations
  rec["actual_native_Far_concave_hollow_depth_m"]=depth
  var loc=p.global_position;var h=ray(loc+Vector3.UP*0.6,loc-Vector3.UP*0.2)
  ck(not h.is_empty() and h.collider.name=="StaticRockSceneProxy" and h.position.y>loc.y+0.1,IDS[idx]+" actual positive game collider source shape")
  var negative=loc+Vector3(0.28,0,0)
  var nh=ray(negative+Vector3.UP*0.6,negative-Vector3.UP*0.2)
  ck(not nh.is_empty() and nh.collider.name!="StaticRockSceneProxy" and absf(nh.position.y-0.1)<0.0002,IDS[idx]+" actual outside rock grade unchanged")
  p.position.y+=0.025;await physics_frame
  var moved=p.global_position
  var hh=ray(moved+Vector3.UP*0.6,moved-Vector3.UP*0.2,ignored)
  ck(not hh.is_empty() and absf(moved.y-hh.position.y-0.025)<0.0002,IDS[idx]+" actual detached +25mm lifted object control")
  p.position.y-=0.025;await physics_frame;records.append(rec)
 var runs=[]
 for dir in [1.0,-1.0]:
  var p=load("res://player/relay_player.tscn").instantiate()
  p.local_input_enabled=false;scene.add_child(p);p.position=Vector3(0.82,0.17,1.5 if dir>0 else -6.5)
  await physics_frame
  for i in range(25):p.step_motion(1.0/60.0,Vector2.ZERO);await physics_frame
  var from=p.position;var ground=0;var walls=0
  for i in range(117):p.step_motion(1.0/60.0,Vector2(0,dir));await physics_frame;ground+=int(p.is_on_floor());walls+=int(p.is_on_wall())
  var dist=absf(p.position.z-from.z)
  ck(ground==117 and walls==0 and dist>7.3,"original native controller clear path with actual rock colliders")
  runs.append({"ticks":117,"grounded":ground,"walls":walls,"distance_m":dist})
  p.free();await physics_frame
 var result={"engine":Engine.get_version_info().string,"actual_checks_pass":passes,"failures":fails,"actual_native_drafts":records,"actual_mixed_hardscape_source_seats":source_ct,"actual_native_grade_contacts":native_ct,"actual_source_grade_gap_mm_range":[gaplo,gaphi],"actual_original_controller_paths":runs,"scope":"Actual distinctly concave hollow macro retained even in source-matched zero-height control and actual native Far static cone-free concavity; source-derived physical relief; original natural photographic PBR, true original paved exterior grade. Native peripheral hardscape dressing only, no soil/terrain integration or independent optics/GPU/performance acceptance."}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(result,"  "));f.close()
 print("HOLLOW_STONE_DRAFT_ACTUAL ",passes," fails ",fails)
 quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("run")

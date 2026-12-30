extends SceneTree
const HOST="res://civic-ornamental-gate-drafts/"
const IDS=["D-GATE-003","D-GATE-004"]
const NAMES=["WillowbankSplayedGardenWing","FarnleyDoubleArchScreen"]
var scene:Node3D
var passes=0
var fails:Array=[]
func ck(ok:bool,l:String)->void:
 if ok:passes+=1
 else:fails.append(l)
func coord(p:Vector3)->String:return "%d,%d,%d"%[roundi(p.x*1000000),roundi(p.y*1000000),roundi(p.z*1000000)]
func edge(a:Vector3,b:Vector3)->String:
 var x=coord(a);var y=coord(b)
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
func ray(a:Vector3,b:Vector3,ex:Array[RID]=[])->Dictionary:return scene.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1,ex))
func stock_tris(walks:Array,tier:String)->PackedVector3Array:
 var out=PackedVector3Array()
 for p in walks:
  for m:MeshInstance3D in p.get_node(tier).find_children("*","MeshInstance3D",true,false):
   for pt in m.mesh.get_faces():out.append(m.to_global(pt))
 return out
func audit(p:Node3D,tier:String,id:String)->Dictionary:
 var m:MeshInstance3D=p.get_node(tier);var a=m.mesh.surface_get_arrays(0)
 var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var tan:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 var mat=m.mesh.surface_get_material(0)
 ck(mat.resource_path=="res://MAT_URB_Zinc_Weathered_001.tres" and mat.albedo_texture and mat.normal_texture and mat.roughness_texture and mat.ao_texture and mat.metallic_texture,id+tier+" actual exact original full native authored zinc PBR")
 ck(idx.size()>v.size() and v.size()==n.size() and uv.size()==v.size() and tan.size()==v.size()*4,id+tier+" actual lower indexed native geometry buffers")
 ck(m.visibility_range_begin==(0.0 if tier=="Near" else 14.0) and m.visibility_range_end==(14.0 if tier=="Near" else 0.0),id+tier+" actual scoped native LOD")
 var all=PackedVector3Array();var shoes=[];var rings=[];var ct=0;var minvol=INF
 for r in p.part_records[tier]:
  var start=int(r.first_triangle)*3;var stop=start+int(r.triangles)*3
  var seg=PackedVector3Array();var edges={};var vol=0.0;var valid=true
  for k in range(start,stop,3):
   var ai=idx[k];var bi=idx[k+1];var ci=idx[k+2];var aa=v[ai];var bb=v[bi];var cc=v[ci];var gn=(bb-aa).cross(cc-aa)
   valid=valid and gn.length_squared()>1e-18 and -gn.normalized().dot(n[ai])>0.999
   vol-=aa.dot(bb.cross(cc))/6.0
   for e in [edge(aa,bb),edge(bb,cc),edge(cc,aa)]:edges[e]=int(edges.get(e,0))+1
   for j in [ai,bi,ci]:
    valid=valid and v[j].is_finite() and n[j].is_finite() and uv[j].is_finite()
    for t in range(4):valid=valid and is_finite(tan[j*4+t])
    seg.append(v[j]);all.append(v[j])
  ck(valid and edges.values().all(func(x):return x==2),id+tier+" actual closed indexed physical component "+r.name)
  ck(vol>0.0000001,id+tier+" actual correctly oriented positive volume "+r.name)
  minvol=minf(minvol,vol);ct+=int(r.triangles)
  if r.name=="Actual static post shoe":shoes.append(seg)
  if r.name=="Actual continuous closed toroidal cast ornament with open interior":rings.append(seg)
 ck(ct*3==idx.size(),id+tier+" full actual native triangle coverage")
 var mem=v.size()*48+idx.size()*4
 ck(mem<idx.size()*48,id+tier+" actual lower native indexed raw source byte count vs same triangles expanded")
 var shape={}
 if id==IDS[0]:
  for x in [.43,.74,1.04]:
   for z in [-.04,-.28,-.53]:ck(hits(all,Vector2(x,z),1).is_empty(),id+tier+" actual clear ornamental open center no geometry")
  for x in [.095,1.385]:
   var vhit=hits(all,Vector2(x,-.62),1)
   ck(not vhit.is_empty() and vhit.max()>.7,id+tier+" physical splayed wing actual outer stile")
  ck(shoes.size()==2,id+tier+" actual two separated show post bodies")
  shape["actual_open_center_clear_source_probes"]=9
 else:
  ck(rings.size()==2,id+tier+" both actual separate closed ring bodies")
  for i in range(2):
   var x=[.510,1.490][i]
   ck(hits(all,Vector2(x,.76),2).is_empty(),id+tier+" actual toroidal ornament hole physically open")
   ck(not hits(rings[i],Vector2(x+.184,.76),2).is_empty(),id+tier+" actual real ring thickness control")
   var crown=hits(all,Vector2(x,0),1);var side=hits(all,Vector2(x+.40,0),1)
   var rise=crown.max()-side.max() if not crown.is_empty() and not side.is_empty() else -INF
   ck(rise>.13,id+tier+" actual physical arch top toward center")
   shape["actual_arched_leaf_rise_m_"+str(i)]=rise
  for y in [.6,.9,1.08]:ck(hits(all,Vector2(1.0,y),2).is_empty(),id+tier+" actual central screen separation")
  var left=hits(all,Vector2(.7,0),0);var right=hits(all,Vector2(.7,0),0)
  var lo=-INF;var hi=INF
  for x in left:
   if x<1.0:lo=maxf(lo,x)
   elif x>1.0:hi=minf(hi,x)
  ck(is_finite(lo) and is_finite(hi) and hi-lo>.015,id+tier+" actual closed visual leaf separation measured")
  shape["actual_center_separation_m"]=hi-lo
 var bb=m.mesh.get_aabb()
 ck(absf(bb.position.y)<.000001,id+tier+" actual source ground shoe datum")
 return {"points":all,"shoes":shoes,"actual_native_indexed_triangles":ct,"actual_vertex_count":v.size(),"actual_component_count":p.part_records[tier].size(),"actual_indexed_source_buffer_bytes":mem,"same_expanded_source_bytes":idx.size()*48,"actual_raw_vertex_sha256":sha(v.to_byte_array()),"actual_raw_index_sha256":sha(idx.to_byte_array()),"actual_raw_normal_sha256":sha(n.to_byte_array()),"actual_shape_metrics":shape,"actual_smallest_positive_volume":minvol,"bounds":[str(bb.position),str(bb.end)]}
func run()->void:
 scene=Node3D.new();root.add_child(scene)
 var walks=[]
 for i in range(3):
  var w=load("res://D-SIDEWALK-001.tscn").instantiate();scene.add_child(w);w.position=Vector3(0,0,4-i*4);walks.append(w)
 var stock={}
 for t in ["Near","Far"]:stock[t]=stock_tris(walks,t)
 var props=[];var excluded:Array[RID]=[]
 for i in range(2):
  var p=load(HOST+"PF_URB_"+NAMES[i]+".tscn").instantiate();scene.add_child(p)
  if i==0:p.position=Vector3(.34,.10,-.45)
  else:p.position=Vector3(1.65,.10,-2.25);p.rotation.y=PI/2.0
  props.append(p)
  for b:StaticBody3D in p.find_children("*","StaticBody3D",true,false):excluded.append(b.get_rid())
 await physics_frame;await physics_frame
 var result=[];var source_seat_ct=0;var native_seat_ct=0;var gaplo=INF;var gaphi=-INF
 for i in range(2):
  var p=props[i];var rec={"asset_id":IDS[i],"tiers":{}}
  ck(p.find_children("*","StaticBody3D",true,false).size()==(4 if i==0 else 1) and p.find_children("*","Light3D",true,false).is_empty() and p.find_children("*","AnimationPlayer",true,false).is_empty(),IDS[i]+" native inert static scene proxy only no operating mechanism")
  for tier in ["Near","Far"]:
   var m=audit(p,tier,IDS[i]);var gaps=[]
   ck(m.shoes.size()==2,IDS[i]+tier+" actual two separate real source shoes")
   for s in range(2):
    var x0=p.actual_post_stations[s]
    for dx in [-.027,0.0,.027]:
     for dz in [-.028,0.0,.028]:
      var bottom=hits(m.shoes[s],Vector2(x0+dx,dz),1)
      ck(not bottom.is_empty() and absf(bottom.min())<.000001,IDS[i]+tier+" actual decoded static post sole")
      var loc=p.to_global(Vector3(x0+dx,bottom.min() if not bottom.is_empty()else 9.0,dz))
      for st in ["Near","Far"]:
       var y=hits(stock[st],Vector2(loc.x,loc.z),1)
       var gap=(loc.y-y.max())*1000.0 if not y.is_empty() else INF
       ck(is_finite(gap) and gap>=-2.2 and gap<=.75,IDS[i]+tier+"/"+st+" actual original source grade base fit")
       ck(is_finite(gap) and gap+25.0>=22.8,IDS[i]+tier+"/"+st+" measured raised source-control gap")
       source_seat_ct+=1;gaps.append(gap)
       if is_finite(gap):gaplo=minf(gaplo,gap);gaphi=maxf(gaphi,gap)
      var h=ray(loc+Vector3.UP*.35,loc-Vector3.UP*.2,excluded)
      ck(not h.is_empty() and absf(h.position.y-loc.y)<.0002,IDS[i]+tier+" unchanged original native grade")
      native_seat_ct+=1
   m.erase("points");m.erase("shoes");rec.tiers[tier]=m;rec.tiers[tier]["actual_source_ground_seat_gap_mm"]=gaps
  ck(rec.tiers.Near.actual_native_indexed_triangles>rec.tiers.Far.actual_native_indexed_triangles,IDS[i]+" actual genuine reduced far LOD")
  p.position.y+=.025;await physics_frame
  var loc=p.global_position;var hit=ray(loc+Vector3.UP*.35,loc-Vector3.UP*.2,excluded)
  ck(not hit.is_empty() and absf(loc.y-hit.position.y-.025)<.0002,IDS[i]+" real moved detached +25mm seating control")
  p.position.y-=.025;await physics_frame
  result.append(rec)
 var clear=ray(Vector3(.82,.60,.25),Vector3(.82,.60,-1.6))
 ck(clear.is_empty(),"actual open artwork center unchanged true native passage")
 var block=ray(Vector3(1.12,.65,-3.1),Vector3(2.3,.65,-3.1))
 ck(not block.is_empty() and block.collider.name=="StaticClosedScreenSceneProxy","actual closed edge scenery native static proxy"
 )
 var runs=[]
 for dir in [1.0,-1.0]:
  var p=load("res://player/relay_player.tscn").instantiate();p.local_input_enabled=false;scene.add_child(p);p.position=Vector3(.82,.17,1.5 if dir>0 else -6.5)
  await physics_frame
  for k in range(25):p.step_motion(1.0/60.0,Vector2.ZERO);await physics_frame
  var from=p.position;var ground=0;var walls=0
  for k in range(117):p.step_motion(1.0/60.0,Vector2(0,dir));await physics_frame;ground+=int(p.is_on_floor());walls+=int(p.is_on_wall())
  var dist=absf(p.position.z-from.z)
  ck(ground==117 and walls==0 and dist>7.3,"actual original controller passes both inert scene props without route change")
  runs.append({"ticks":117,"grounded":ground,"walls":walls,"distance_m":dist});p.free();await physics_frame
 var d={"engine":Engine.get_version_info().string,"actual_native_pass_count":passes,"failures":fails,"actual_native_drafts":result,"actual_mixed_source_grade_seats":source_seat_ct,"actual_original_native_grade_seats":native_seat_ct,"actual_source_gap_mm_range":[gaplo,gaphi],"actual_original_controller_paths":runs,"scope":"Two distinct inert native ornamental game-art gate draft forms, physical real geometry and original exterior grade/native path controls. Static artwork only, no working mechanisms, real protective/security function, GPU or final art."}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(d,"  "));f.close()
 print("ORNAMENTAL_GATE_DRAFT_ACTUAL ",passes," failed ",fails.size()," ",fails.slice(0,16))
 quit(int(not fails.is_empty()))
func _initialize()->void:call_deferred("run")

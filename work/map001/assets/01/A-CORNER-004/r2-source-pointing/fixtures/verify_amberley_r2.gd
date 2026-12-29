extends SceneTree
var checks={}
var bad=[]
var facts={}
func test(name:String,ok:bool):
 checks[name]=ok
 if not ok:bad.append(name)
func _initialize():run.call_deferred()
func ray(a:Vector3,b:Vector3,bits:int=1):
 var q=PhysicsRayQueryParameters3D.create(a,b,bits);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func proxy(r:Node3D,m:Mesh,bits:int):
 var s=StaticBody3D.new();s.collision_mask=0;s.collision_layer=bits;var c=CollisionShape3D.new();var sh=m.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;s.add_child(c);r.add_child(s)
func run():
 var p=load("res://PF_AmberleyR2ActualAssembly_004.tscn") as PackedScene
 if not p:quit(4);return
 var r=p.instantiate();root.add_child(r);await physics_frame;await physics_frame
 var a=r.get_node("Corner");var ex=JSON.parse_string(FileAccess.get_file_as_string("res://amberley-r2-expected.json"));var tris={}
 for k in ex.roles:
  var n=a.get_node("Visual/"+k);var ar=n.mesh.surface_get_arrays(0);var nv=ar[Mesh.ARRAY_VERTEX].size();var nt=ar[Mesh.ARRAY_INDEX].size()/3;tris[k]=int(nt)
  test(k+" exact authored source native triangles",int(nt)==int(ex.roles[k].triangles));test(k+" UV/normals/tangents native",ar[Mesh.ARRAY_TEX_UV].size()==nv and ar[Mesh.ARRAY_NORMAL].size()==nv and ar[Mesh.ARRAY_TANGENT].size()==4*nv)
  var m=n.material_override as StandardMaterial3D
  test(k+" original shared four PBR maps",m and m.albedo_texture and m.normal_texture and m.roughness_texture and m.ao_texture)
 test("plaster native LOD at 7m and three actual brick tiers at 4/12m",a.get_node("Visual/PlasterNear").visibility_range_end==7 and a.get_node("Visual/PlasterFar").visibility_range_begin==7 and a.get_node("Visual/BrickNear").visibility_range_end==4 and a.get_node("Visual/BrickFar").visibility_range_begin==4 and a.get_node("Visual/BrickFar").visibility_range_end==12 and a.get_node("Visual/BrickDistant").visibility_range_begin==12)
 test("same two real existing Ridgemere instances on correct local depth basis",r.get_node("Incoming").scene_file_path.contains("A-WALL-007") and r.get_node("Outgoing").scene_file_path.contains("A-WALL-007") and absf(r.get_node("Incoming").position.z+.25)<.001 and absf(r.get_node("Outgoing").position.x-.75)<.001)
 proxy(r,a.get_node("Visual/BrickNear").mesh,8);proxy(r,a.get_node("Visual/PlasterNear").mesh,16)
 var n=Vector3(1,0,1).normalized();var t=Vector3(1,0,-1).normalized();var P=Vector3(.7,0,0)
 var fake=StaticBody3D.new();fake.collision_layer=32;fake.collision_mask=0;var c=CollisionShape3D.new();var box=BoxShape3D.new();box.size=Vector3(.325,1.98,.012);c.shape=box;fake.add_child(c);r.add_child(fake);fake.position=P+t*.212+Vector3(0,1.47,0);fake.rotation.y=PI/4
 await physics_frame;await physics_frame
 var hits=0;var empty=0;var physical=0;var negative=0;var depth_min=5.;var depth_max=-1.;var margin=5.
 for x in [.065,.11,.16,.212,.26,.31,.355]:
  for y in [.65,.92,1.19,1.46,1.82,2.19]:
   var p0=P+t*x+Vector3(0,y,0);var q=ray(p0+n*.2,p0-n*.18)
   if not q.is_empty() and absf((q.position-p0).dot(n)+.100)<.002:hits+=1
   if ray(p0+n*.2,p0-n*.052).is_empty():empty+=1
   var b=ray(p0+n*.2,p0-n*.18,8)
   if not b.is_empty():
    var dep=-(b.position-p0).dot(n);depth_min=minf(depth_min,dep);depth_max=maxf(depth_max,dep)
    if dep>.055 and dep<.095:physical+=1
    margin=minf(margin,.100-dep)
   if not ray(p0+n*.2,p0-n*.052,32).is_empty():negative+=1
 test("42 actual native structural blind inset depth exactly 100mm",hits==42)
 test("42 actual front 52mm clear, not blocked by generic fill",empty==42)
 test("42 actual visible physical brick surface recesses >55mm",physical==42)
 test("42 deliberate wrong flush box proxies detected",negative==42)
 test("actual visible brick sampled face always clears structural backing",margin>.007)
 var inback=0;var outback=0;var infront=0;var outfront=0;var volume=0
 for y in [.1,.62,1.05,1.5,1.95,2.47,2.85]:
  for x in [-.004,.004]:
   var q=ray(Vector3(x,y,-.4),Vector3(x,y,.1));if not q.is_empty() and absf(q.position.z+.25)<.002:inback+=1
   var q2=ray(Vector3(x,y,.2),Vector3(x,y,-.4));if not q2.is_empty() and (absf(q2.position.z)<.002 or absf(q2.position.z+.017)<.002):infront+=1
  for z in [-1.004,-.996]:
   var q=ray(Vector3(.60,y,z),Vector3(1.2,y,z));if not q.is_empty() and absf(q.position.x-.75)<.002:outback+=1
   var q2=ray(Vector3(1.2,y,z),Vector3(.6,y,z));if not q2.is_empty() and (absf(q2.position.x-1)<.002 or absf(q2.position.x-.983)<.002):outfront+=1
 for z in [-.238,-.19,-.125,-.06,-.025]:
  for x in [-.004,.004]:
   if not ray(Vector3(x,3.12,z),Vector3(x,2.88,z)).is_empty():volume+=1
 for x in [.762,.81,.875,.94,.975]:
  for z in [-1.004,-.996]:
   if not ray(Vector3(x,3.12,z),Vector3(x,2.88,z)).is_empty():volume+=1
 test("both 14 incoming full-height core back and nominal front face rays",inback==14 and infront==14)
 test("both 14 outgoing full-height core rear and nominal front rays",outback==14 and outfront==14)
 test("20 real core-depth closure cross-section stations",volume==20)
 facts={"actual_mesh_triangles":tris,"true_inset_hits":hits,"true_clear_front":empty,"actual_brick_hits":physical,"wrong_flush_negative":negative,"min_visual_recess_mm":depth_min*1000,"max_visual_recess_mm":depth_max*1000,"minimum_source_clearance_to_collision_back_mm":margin*1000,"incoming_back_and_front":[inback,infront],"outgoing_back_and_front":[outback,outfront],"actual_full_depth_top_closure_stations":volume}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"A-CORNER-004 Amberley R2","engine":Engine.get_version_info().string,"checks":checks,"failed":bad,"facts":facts,"scope":"Actual native visual mesh and concave structural collision, no hidden flush block, exact original Ridgemere joints. Thin decorative plaster physically present but not separately gameplay collision; no GPU/frame-rate/AAA claim."},"  ")+"\n");f.close();print("AMBERLEY ",checks.size()-bad.size(),"/",checks.size()," ",bad," ",facts);quit(0 if bad.is_empty() else 6)

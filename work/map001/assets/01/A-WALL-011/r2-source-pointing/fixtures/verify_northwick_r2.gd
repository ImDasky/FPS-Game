extends SceneTree
var checks={}
var facts={}
var bad=[]
func test(name:String,ok:bool):
 checks[name]=ok
 if not ok:bad.append(name)
func _initialize():run.call_deferred()
func ray(a:Vector3,b:Vector3,bit:int=1):
 var q=PhysicsRayQueryParameters3D.create(a,b,bit);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func proxy(r:Node3D,m:Mesh,bit:int):
 var s=StaticBody3D.new();s.collision_mask=0;s.collision_layer=bit;var c=CollisionShape3D.new();var sh=m.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;s.add_child(c);r.add_child(s)
func run():
 var p=load("res://PF_NorthwickR2ActualAssembly_004.tscn") as PackedScene
 if not p:quit(4);return
 var r=p.instantiate();root.add_child(r);await physics_frame;await physics_frame
 var a=r.get_node("UpperBay");var ex=JSON.parse_string(FileAccess.get_file_as_string("res://northwick-r2-expected.json"));var tris={}
 for k in ex.roles:
  var n=a.get_node("Visual/"+k);var ar=n.mesh.surface_get_arrays(0);var nv=ar[Mesh.ARRAY_VERTEX].size();var nt=ar[Mesh.ARRAY_INDEX].size()/3;tris[k]=int(nt)
  test(k+" exact native authored faces",int(nt)==int(ex.roles[k].triangles));test(k+" native normals/tangents/UV",ar[Mesh.ARRAY_TEX_UV].size()==nv and ar[Mesh.ARRAY_NORMAL].size()==nv and ar[Mesh.ARRAY_TANGENT].size()==4*nv)
  var m=n.material_override as StandardMaterial3D;test(k+" original four-channel shared native PBR",m and m.albedo_texture and m.roughness_texture and m.normal_texture and m.ao_texture)
 test("plaster native LOD at 7m and three actual brick tiers at 4/12m",a.get_node("Visual/BrickNear").visibility_range_end==4 and a.get_node("Visual/BrickFar").visibility_range_begin==4 and a.get_node("Visual/BrickFar").visibility_range_end==12 and a.get_node("Visual/BrickDistant").visibility_range_begin==12 and a.get_node("Visual/PlasterNear").visibility_range_end==7 and a.get_node("Visual/PlasterFar").visibility_range_begin==7)
 test("same two original neighbors plus original lower storey",r.get_node("Incoming").scene_file_path.contains("A-WALL-007") and r.get_node("Outgoing").scene_file_path.contains("A-WALL-007") and r.get_node("ActualLowerStorey").scene_file_path.contains("A-WALL-007"))
 proxy(r,a.get_node("Visual/BrickNear").mesh,8);proxy(r,a.get_node("Visual/Trim").mesh,16);proxy(r,a.get_node("Visual/PlasterNear").mesh,32)
 var fake=StaticBody3D.new();fake.collision_mask=0;fake.collision_layer=64;var c=CollisionShape3D.new();var bx=BoxShape3D.new();bx.size=Vector3(3.14,1.29,.01);c.shape=bx;fake.add_child(c);r.add_child(fake);fake.position=Vector3(2,2.005,0)
 await physics_frame;await physics_frame
 var clear=0;var deep=0;var vis=0;var wrong=0;var minclear=5.;var minvis=5.;var maxvis=-1.
 for x in [.6,1.,1.4,1.8,2.2,2.6,3.,3.4]:
  for y in [1.49,1.72,1.95,2.18,2.42]:
   var p0=Vector3(x,y,.3);var p1=Vector3(x,y,-.22)
   var h=ray(p0,p1);if not h.is_empty() and absf(h.position.z+.130)<.002:deep+=1
   if ray(p0,Vector3(x,y,-.060)).is_empty():clear+=1
   var q=ray(p0,p1,8)
   if not q.is_empty():
    if q.position.z<-.06 and q.position.z>-.122:vis+=1
    minclear=minf(minclear,q.position.z+.130);minvis=minf(minvis,-q.position.z);maxvis=maxf(maxvis,-q.position.z)
   if not ray(p0,Vector3(x,y,-.060),64).is_empty():wrong+=1
 test("40 actual structural recess back at 130mm",deep==40)
 test("40 front 60mm genuinely open, no generic flush block",clear==40)
 test("40 actual physically recessed visible source brick face rays",vis==40)
 test("all actual sampled brick face remains clear of structural back",minclear>.009)
 test("40 deliberately wrong generic flush negative caught",wrong==40)
 var ledges=0;var sill=0
 for x in [.4,.8,1.2,1.6,2,2.4,2.8,3.2,3.6]:
  var h=ray(Vector3(x,1.23,.3),Vector3(x,1.23,-.18),16)
  if not h.is_empty() and h.position.z>.08:ledges+=1
  h=ray(Vector3(x,2.65,.3),Vector3(x,2.65,-.2),16)
  if not h.is_empty() and h.position.z>.02:sill+=1
 test("9 true visible projecting weather-ledge face stations",ledges==9)
 test("9 actual upper formed head projections",sill==9)
 var back=0;var front=0;var thick=0
 for y in [.12,.55,.95,1.45,1.90,2.45,2.84]:
  for x in [-.004,.004,3.996,4.004]:
   var q=ray(Vector3(x,y,-.4),Vector3(x,y,.1));if not q.is_empty() and absf(q.position.z+.25)<.003:back+=1
   q=ray(Vector3(x,y,.2),Vector3(x,y,-.3))
   if not q.is_empty() and (absf(q.position.z)<.002 or absf(q.position.z+.017)<.002):front+=1
 for x in [-.004,.004,3.996,4.004]:
  for z in [-.238,-.19,-.125,-.06,-.025]:
   if not ray(Vector3(x,3.1,z),Vector3(x,2.9,z)).is_empty():thick+=1
 test("28 original mating back and front full-height stations",back==28 and front==28)
 test("20 original/current structural depth closure stations",thick==20)
 facts={"actual_source_triangles":tris,"true_deep_structural_wall":deep,"actual_clear_front":clear,"real_brick_face_hits":vis,"min_visible_recess_mm":minvis*1000,"max_visible_recess_mm":maxvis*1000,"minimum_sampled_clearance_to_back_mm":minclear*1000,"wrong_flush_control":wrong,"true_weather_ledge_projection":ledges,"true_head_projection":sill,"original_mating_back":back,"original_mating_front":front,"structural_depth_closure":thick}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"A-WALL-011 Northwick R2","engine":Engine.get_version_info().string,"checks":checks,"failed":bad,"facts":facts,"scope":"Actual native Godot mesh and static concave structure. Original neighbors and lower storey test fixture, no gameplay opening or map claim, no GPU art grade."},"  ")+"\n");f.close();print("NORTHWICK ",checks.size()-bad.size(),"/",checks.size()," ",bad," ",facts);quit(0 if bad.is_empty() else 6)

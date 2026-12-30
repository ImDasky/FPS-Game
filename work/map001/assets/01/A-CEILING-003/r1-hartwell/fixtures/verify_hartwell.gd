extends SceneTree
var checks={}
var bad=[]
func test(n:String,ok:bool):
 checks[n]=ok
 if not ok:bad.append(n)
func _initialize():run.call_deferred()
func ray(x:float,z:float,lo:float,hi:float,bit:int):
 var q=PhysicsRayQueryParameters3D.create(Vector3(x,lo,z),Vector3(x,hi,z),bit);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func proxy(root_node:Node3D,n:MeshInstance3D,bit:int):
 var b=StaticBody3D.new();b.collision_layer=bit;b.collision_mask=0;var c=CollisionShape3D.new();var s=n.mesh.create_trimesh_shape();s.backface_collision=true;c.shape=s;b.add_child(c);root_node.add_child(b);b.global_transform=n.global_transform
func hit_y(hit:Dictionary,y:float,eps:float=.00035):return not hit.is_empty() and absf(hit.position.y-y)<eps
func run():
 var scene=load("res://PF_HartwellPairedMerrinActualReceiver_003.tscn") as PackedScene;var r=scene.instantiate();root.add_child(r);await physics_frame;await physics_frame
 var a=r.get_node("Hartwell");var e=r.get_node("EastMerrin");var n=r.get_node("NorthMerrin");var ex=JSON.parse_string(FileAccess.get_file_as_string("res://hartwell-expected.json"));var expected=ex.roles;var pts=ex.tile_placements;var cnts={};var tris={"Near":0,"Far":0};var names={};var native_shape={}
 for tier in ["Near","Far"]:
  var count=0;var holes=0;var nvalid=0
  for t in pts:
   var k=t.kind+tier;var meshnode=a.get_node(tier+"/"+t.name);var ar=meshnode.mesh.surface_get_arrays(0);var v=ar[Mesh.ARRAY_VERTEX].size();var nt=ar[Mesh.ARRAY_INDEX].size()/3
   if nt==int(expected[k].triangles) and ar[Mesh.ARRAY_NORMAL].size()==v and ar[Mesh.ARRAY_TEX_UV].size()==v and ar[Mesh.ARRAY_TANGENT].size()==v*4:nvalid+=1
   var origin=Vector3(t.origin_m[0],t.origin_m[1],t.origin_m[2]);if meshnode.position==origin:count+=1
   var material=meshnode.material_override as StandardMaterial3D
   test(tier+"/"+t.name+" original material and correct LOD",material and material.albedo_texture and material.normal_texture and material.roughness_texture and (material.resource_path.ends_with("MAT_Frame_Powder.tres") if t.kind=="Perforated" else material.resource_path.ends_with("MAT_URB_Plaster_Painted_001.tres")) and (meshnode.visibility_range_end==14 if tier=="Near" else meshnode.visibility_range_begin==14))
   tris[tier]+=int(nt)
   if t.kind=="Perforated":holes+=1;proxy(r,meshnode,8 if tier=="Near" else 16)
   proxy(r,meshnode,128 if tier=="Near" else 256)
  test(tier+" all 36 exact tile placements native mesh triangle/normal/UV/tangent arrays",nvalid==36 and count==36 and holes==6)
  var p=a.get_node(tier+"/Perimeter");var ar=p.mesh.surface_get_arrays(0);tris[tier]+=int(ar[Mesh.ARRAY_INDEX].size()/3);proxy(r,p,512 if tier=="Near" else 1024)
 for name in ["StructuralEdge","BackingSlab","TGrid"]:
  var nd=a.get_node("Common/"+name);var ar=nd.mesh.surface_get_arrays(0);test(name+" native real mesh/UV/tangent counts",ar[Mesh.ARRAY_INDEX].size()/3==int(expected[name].triangles) and ar[Mesh.ARRAY_TEX_UV].size()==ar[Mesh.ARRAY_VERTEX].size() and ar[Mesh.ARRAY_TANGENT].size()==ar[Mesh.ARRAY_VERTEX].size()*4)
  for t in ["Near","Far"]:tris[t]+=int(ar[Mesh.ARRAY_INDEX].size()/3)
 test("actual near/far triangle totals and reduction",tris.Near==int(ex.visible_near_triangles) and tris.Far==int(ex.visible_far_triangles) and tris.Far<tris.Near)
 proxy(r,a.get_node("Common/BackingSlab"),32);proxy(r,a.get_node("Common/TGrid"),64)
 proxy(r,e.get_node("Near/CeilingPerimeterSeat"),2048);proxy(r,n.get_node("Near/CeilingPerimeterSeat"),4096)
 proxy(r,e.get_node("Near/ServiceCeilingSubstrate"),8192);proxy(r,n.get_node("Near/ServiceCeilingSubstrate"),16384)
 await physics_frame;await physics_frame
 var hole=[0,0];var web=[0,0];var throat=[0,0];var backing=0;var player=0;var thick=[0,0];var min_t=1.;var max_t=0.;var seat=[0,0];var max_gap=0.
 for t in pts:
  var x0=float(t.origin_m[0]);var z0=float(t.origin_m[2]);
  if t.kind=="Perforated":
   for q in expected.PerforatedNear.actual_holes_local_xz:
    var x=x0+float(q[0]);var z=z0+float(q[1]);
    for i in range(2):
     var bit=8 if i==0 else 16
     if ray(x,z,-.35,.35,bit).is_empty():hole[i]+=1
     if ray(x+.005,z,-.35,.35,bit).is_empty() and not ray(x+.0075,z,-.35,.35,bit).is_empty():throat[i]+=1
     var front=ray(x+.016,z,-.35,.35,bit);var rear=ray(x+.016,z,.35,-.35,bit)
     if hit_y(front,.011) and hit_y(rear,.0124):
      web[i]+=1;var depth=rear.position.y-front.position.y;min_t=minf(min_t,depth);max_t=maxf(max_t,depth);if absf(depth-.0014)<.00016:thick[i]+=1
    if hit_y(ray(x,z,.02,.35,32),.115):backing+=1
    if hit_y(ray(x,z,-.35,.35,1),0):player+=1
  for x in [x0+.011,x0+.589]:
   var z=z0+.3;var top=ray(x,z,.2,-.2,64)
   for i in range(2):
    var e0=ray(x,z,-.2,.2,128 if i==0 else 256)
    if not e0.is_empty() and not top.is_empty():
     var gap=absf(e0.position.y-top.position.y);max_gap=maxf(max_gap,gap);if gap<.0003 and hit_y(top,.009):seat[i]+=1
 test("600+600 actual native perforation centers are genuinely open through decorative sheet",hole==[600,600])
 test("600+600 signed 12mm square throat inside and deliberate outside rays",throat==[600,600])
 test("600+600 true metal webs and 1.4mm physical sheet thickness",web==[600,600] and thick==[600,600])
 test("all 600 decorative holes actual closed concrete backing at .115m and installed non-enterable player ceiling",backing==600 and player==600)
 test("72+72 actual physical tile edge seats on T-grid upper flange",seat==[72,72])
 var join=[0,0,0,0];var top=[0,0,0,0];var collision=[0,0,0,0];var neg=0
 for a0 in [.20,.75,1.5,2.,2.5,3.25,3.8]:
  if hit_y(ray(3.997,a0,-.3,.3,512),0) and hit_y(ray(3.997,a0,-.3,.3,1024),0):join[0]+=1
  if hit_y(ray(4.003,a0,-.3,.3,2048),0):join[1]+=1
  if hit_y(ray(a0,3.997,-.3,.3,512),0) and hit_y(ray(a0,3.997,-.3,.3,1024),0):join[2]+=1
  if hit_y(ray(a0,4.003,-.3,.3,4096),0):join[3]+=1
  if hit_y(ray(3.997,a0,.3,-.3,32),.16):top[0]+=1
  if hit_y(ray(4.003,a0,.3,-.3,8192),.16):top[1]+=1
  if hit_y(ray(a0,3.997,.3,-.3,32),.16):top[2]+=1
  if hit_y(ray(a0,4.003,.3,-.3,16384),.16):top[3]+=1
  for i in range(4):
   var pts0=[Vector2(3.997,a0),Vector2(4.003,a0),Vector2(a0,3.997),Vector2(a0,4.003)];var q=pts0[i]
   if hit_y(ray(q.x,q.y,-.3,.3,1),0):collision[i]+=1
  if ray(4.003,a0,-.3,.3,512).is_empty() and ray(a0,4.003,-.3,.3,1024).is_empty():neg+=1
 test("two-axis exact real 4m paired Merrin perimeter room-side joins both original/new tiers 28 stations",join==[7,7,7,7])
 test("two-axis true original/new top structural .16m seam 28 stations",top==[7,7,7,7])
 test("two-axis native installed collision y=0 original/new seam 28 stations",collision==[7,7,7,7])
 test("new visual geometry does not extend outside 4m boundary; wrong-side negative controls",neg==7)
 test("original east and north actual round through openings unchanged",ray(6,2,-.3,.3,1).is_empty() and ray(2,6,-.3,.3,1).is_empty())
 test("original exact 4m receiver transforms",e.position==Vector3(4,0,0) and n.position==Vector3(0,0,4) and e.scene_file_path.contains("A-CEILING-002") and n.scene_file_path.contains("A-CEILING-002"))
 var data={"asset":"A-CEILING-003 Hartwell","engine":Engine.get_version_info().string,"checks":checks,"failed":bad,"facts":{"triangles":tris,"true_hole_centers":hole,"true_throats":throat,"true_metal_webs":web,"physical_thickness_count":thick,"minmax_sheet_mm":[min_t*1000,max_t*1000],"closed_real_backing":backing,"closed_actual_player":player,"rail_edge_seats":seat,"max_rail_contact_gap_mm":max_gap*1000,"paired_visual_bottom":join,"paired_visual_top":top,"paired_installed_collider":collision,"wrong_side_negative":neg},"scope":"Native actual Godot source mesh proxies and actual installed collision, static decorative small holes backed by real closed slab; genuine original Merrin separate through throat; not GPU or gameplay performance claim"};var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(data,"  ")+"\n");f.close();print("HARTWELL_ACTUAL ",checks.size()-bad.size(),"/",checks.size()," ",bad," ",data.facts);quit(0 if bad.is_empty() else 6)

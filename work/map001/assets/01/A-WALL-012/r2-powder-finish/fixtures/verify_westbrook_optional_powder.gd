extends SceneTree
var checks={}
var bad=[]
func test(n:String,b:bool):
 checks[n]=b
 if not b:bad.append(n)
func _initialize():run.call_deferred()
func ray(a:Vector3,b:Vector3,bit:int=1):
 var q=PhysicsRayQueryParameters3D.create(a,b,bit);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func proxy(r:Node3D,m:Mesh,bit:int,pos=Vector3.ZERO):
 var s=StaticBody3D.new();s.collision_mask=0;s.collision_layer=bit;var c=CollisionShape3D.new();var sh=m.create_trimesh_shape();sh.backface_collision=true;c.shape=sh;s.add_child(c);r.add_child(s);s.position=pos
func run():
 var p=load("res://PF_WestbrookOptionalPowderActualReceiver_012.tscn") as PackedScene
 if not p:quit(4);return
 var r=p.instantiate();root.add_child(r);await physics_frame;await physics_frame
 var a=r.get_node("Westbrook");var ex=JSON.parse_string(FileAccess.get_file_as_string("res://westbrook-expected.json"));var tris={}
 for k in ex.roles:
  var n=a.get_node("Visual/"+k);var d=n.mesh.surface_get_arrays(0);var nv=d[Mesh.ARRAY_VERTEX].size();var nt=d[Mesh.ARRAY_INDEX].size()/3;tris[k]=int(nt)
  test(k+" actual imported source triangle count",nt==int(ex.roles[k].triangles))
  test(k+" native real UV normal tangent arrays",d[Mesh.ARRAY_NORMAL].size()==nv and d[Mesh.ARRAY_TEX_UV].size()==nv and d[Mesh.ARRAY_TANGENT].size()==nv*4)
  if k.begins_with("Cassette"):
   var pmat=n.material_override as ShaderMaterial
   var fcol=pmat.get_shader_parameter("field_color") as Texture2D if pmat else null
   var frgh=pmat.get_shader_parameter("field_roughness") as Texture2D if pmat else null
   var fnrm=pmat.get_shader_parameter("field_normal") as Texture2D if pmat else null
   var original=load("res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres") as StandardMaterial3D
   test(k+" exact original factory powder textures share resource handles",pmat and original and fcol==original.albedo_texture and frgh==original.roughness_texture and fnrm==original.normal_texture and fcol.get_width()==512 and frgh.get_width()==512 and fnrm.get_width()==512)
   test(k+" exact K004 metric UV1m per native UV, physical 64mm tile, original dielectric coating",pmat and pmat.shader.resource_path.ends_with("MAT_URB_Powder_MetricUV_004.gdshader") and pmat.get_shader_parameter("metres_per_uv")==Vector2.ONE and is_equal_approx(pmat.get_shader_parameter("relief_scale"),1.) and is_zero_approx(pmat.get_shader_parameter("roughness_offset")))
  else:
   var m=n.material_override as StandardMaterial3D
   test(k+" original shared actual PBR maps",m and m.albedo_texture and m.roughness_texture and m.normal_texture and m.ao_texture)
   if k in ["Vent","Rails","Baffles","Flashings"]:
    test(k+" actual original zinc metallic map",m.metallic_texture!=null and m.metallic_texture.resource_path.ends_with("Zinc_Weathered_001_Metallic.png"))
 test("actual explicit 5m cassette LOD and 7m masonry/plaster/plinth",a.get_node("Visual/CassetteNear").visibility_range_end==5 and a.get_node("Visual/CassetteFar").visibility_range_begin==5 and a.get_node("Visual/MasonryNear").visibility_range_end==7 and a.get_node("Visual/MasonryFar").visibility_range_begin==7)
 test("actual original existing paired Ridgemere placements full 4m basis",r.get_node("Incoming").scene_file_path.contains("A-WALL-007") and r.get_node("Outgoing").scene_file_path.contains("A-WALL-007") and r.get_node("Incoming").position==Vector3(-4,0,-.25) and r.get_node("Outgoing").position==Vector3(4,0,-.25))
 var bits={"CassetteNear":8,"CassetteFar":16,"Rails":32,"Baffles":64,"Vent":128,"MasonryNear":256,"MasonryFar":512,"Core":1024,"PlinthNear":2048,"Flashings":4096}
 for k in bits:proxy(r,a.get_node("Visual/"+k).mesh,bits[k])
 proxy(r,a.get_node("Visual/Core").mesh,8192,Vector3(.012,0,0))
 proxy(r,a.get_node("Visual/Core").mesh,16384,Vector3(-.012,0,0))
 await physics_frame;await physics_frame
 # True 1.4mm sheet fronts/backs and demonstrably empty rear cavity. Use robust longer decorative rays (see previous documented GodotPhysics length sensitivity).
 var thickness=0;var thicknessfar=0;var hollow=0;var hollowfar=0;var thmin=1.;var thmax=0.
 var seats=0;var seatsfar=0;var seatmax=0.
 for panel in ex.actual_panels:
  var a0=float(panel.x0);var b=float(panel.x1);var l=float(panel.y0);var h=float(panel.y1)
  for fx in [.25,.5,.75]:
   for fy in [.25,.5,.75]:
    var x=lerpf(a0,b,fx);var y=lerpf(l,h,fy);var q=Vector3(x,y,-.01)
    var f1=ray(q+Vector3.BACK*.6,q-Vector3.BACK*.6,8);var b1=ray(q-Vector3.BACK*.6,q+Vector3.BACK*.6,8)
    var f2=ray(q+Vector3.BACK*.6,q-Vector3.BACK*.6,16);var b2=ray(q-Vector3.BACK*.6,q+Vector3.BACK*.6,16)
    if not f1.is_empty() and not b1.is_empty():
     var thick=f1.position.z-b1.position.z
     if absf(thick-.0014)<.00018:thickness+=1
     thmin=minf(thmin,thick);thmax=maxf(thmax,thick)
    if not f2.is_empty() and not b2.is_empty() and absf(f2.position.z-b2.position.z-.0014)<.00018:thicknessfar+=1
    if ray(Vector3(x,y,-.062),Vector3(x,y,-.020),8).is_empty():hollow+=1
    if ray(Vector3(x,y,-.062),Vector3(x,y,-.020),16).is_empty():hollowfar+=1
  for x in [a0+.007,b-.007]:
   var y=(l+h)/2
   var front=ray(Vector3(x,y,.6),Vector3(x,y,-.6),32)
   var s1=ray(Vector3(x,y,-.6),Vector3(x,y,.6),8);var s2=ray(Vector3(x,y,-.6),Vector3(x,y,.6),16)
   if not front.is_empty() and not s1.is_empty():
    var err=absf(front.position.z-s1.position.z);seatmax=maxf(seatmax,err)
    if err<.0002 and absf(front.position.z+.039)<.0003:seats+=1
   if not front.is_empty() and not s2.is_empty() and absf(front.position.z-s2.position.z)<.0002:seatsfar+=1
 test("108 Near actual physical 1.4mm folded sheet face/back rays",thickness==108)
 test("108 Far actual physical sheet face/back rays",thicknessfar==108)
 test("108+108 genuine cavity short interval clear in cassette center",hollow==108 and hollowfar==108)
 test("24+24 exact native cassette lip-to-hat-rail seats",seats==24 and seatsfar==24)
 var vclear=0;var vfar=0;var railhits=0;var hclear=0;var hfar=0;var bafhits=0;var back=0
 for i in range(1,4):
  var x=float(ex.vertical_hat_centers_m[i])
  for pan in ex.actual_panels:
   if int(pan.column)!=0:continue
   var y=(float(pan.y0)+float(pan.y1))/2;var q=Vector3(x,y,0)
   if ray(q+Vector3.BACK*.5,q-Vector3.BACK*.5,8).is_empty():vclear+=1
   if ray(q+Vector3.BACK*.5,q-Vector3.BACK*.5,16).is_empty():vfar+=1
   var hit=ray(q+Vector3.BACK*.5,q-Vector3.BACK*.5,32);if not hit.is_empty() and absf(hit.position.z+.039)<.0003:railhits+=1
   var b=ray(q+Vector3.BACK*.5,q-Vector3.BACK*.5,256);if not b.is_empty() and b.position.z<-.065 and b.position.z>-.087:back+=1
 for y in ex.horizontal_joint_centers_m:
  for pan in ex.actual_panels:
   if int(pan.row)!=0:continue
   var x=(float(pan.x0)+float(pan.x1))/2;var q=Vector3(x,y,0)
   if ray(q+Vector3.BACK*.5,q-Vector3.BACK*.5,8).is_empty():hclear+=1
   if ray(q+Vector3.BACK*.5,q-Vector3.BACK*.5,16).is_empty():hfar+=1
   var hit=ray(q+Vector3.BACK*.5,q-Vector3.BACK*.5,64);if not hit.is_empty() and hit.position.z<-.038 and hit.position.z>-.043:bafhits+=1
   var b=ray(q+Vector3.BACK*.5,q-Vector3.BACK*.5,256);if not b.is_empty() and b.position.z<-.065 and b.position.z>-.087:back+=1
 test("9+9 true vertical open panel joints, actual hat rail plane",vclear==9 and vfar==9 and railhits==9)
 test("8+8 true horizontal open panel joints, actual weather baffle plane",hclear==8 and hfar==8 and bafhits==8)
 test("17 actual masonry backing rays behind real layered joints",back==17)
 var slots=0;var webs=0;var slotback=0;var closed=0
 for s in ex.actual_vent_slots:
  var x=(float(s.x0)+float(s.x1))/2;var y=(float(s.y0)+float(s.y1))/2;var q=Vector3(x,y,0)
  if ray(q+Vector3.BACK*.5,q-Vector3.BACK*.5,128).is_empty():slots+=1
  var b=ray(q+Vector3.BACK*.5,q-Vector3.BACK*.5,256);if not b.is_empty() and b.position.z<-.065 and b.position.z>-.087:slotback+=1
  var c=ray(q+Vector3.BACK*.5,q-Vector3.BACK*.5,1);if not c.is_empty() and absf(c.position.z)<.0003:closed+=1
 for w in ex.actual_vent_webs:
  var x=(float(w.x0)+float(w.x1))/2;var y=(float(w.y0)+float(w.y1))/2;var q=Vector3(x,y,0)
  var c=ray(q+Vector3.BACK*.5,q-Vector3.BACK*.5,128);if not c.is_empty() and absf(c.position.z+.025)<.0003:webs+=1
 test("192 true physically open grille slots and 192 actual metal webs",slots==192 and webs==192)
 test("192 actual masonry backing and solid installed envelope behind decorative vent slots",slotback==192 and closed==192)
 var pl=0;var plgap=0;var coregap=0
 for x in [.45,.85,1.3,1.85,2.15,2.6,3.15,3.55]:
  for y in [.12,.25,.37]:
   var q=Vector3(x,y,0);var h=ray(q+Vector3.BACK*.5,q-Vector3.BACK*.5,2048)
   if not h.is_empty() and h.position.z>-.016 and h.position.z<.003:pl+=1
 for y in [.12,.25,.37]:
  if ray(Vector3(2,y,.5),Vector3(2,y,-.5),2048).is_empty():plgap+=1
  var h=ray(Vector3(2,y,.5),Vector3(2,y,-.5),1024);if not h.is_empty() and absf(h.position.z+.020)<.0003:coregap+=1
 test("24 actual registered concrete plinth face and three physical center gaps/backing",pl==24 and plgap==3 and coregap==3)
 var trim=0
 for x in [.4,1.1,2.0,3.1,3.6]:
  var h=ray(Vector3(x,.419,.5),Vector3(x,.419,-.5),4096);if not h.is_empty() and h.position.z>-.006:trim+=1
  h=ray(Vector3(x,2.891,.5),Vector3(x,2.891,-.5),4096);if not h.is_empty() and h.position.z>-.003:trim+=1
 test("10 actual lower drip and upper flashing nose rays",trim==10)
 var ink=0;var outk=0;var infront=0;var outfront=0;var volume=0;var neg=0
 for y in [.10,.62,1.05,1.50,1.95,2.47,2.85]:
  for x in [-.004,.004]:
   var q=ray(Vector3(x,y,-.4),Vector3(x,y,.1));if not q.is_empty() and absf(q.position.z+.25)<.002:ink+=1
   q=ray(Vector3(x,y,.2),Vector3(x,y,-.4));if not q.is_empty() and (absf(q.position.z)<.002 or absf(q.position.z+.017)<.002):infront+=1
  for x in [3.996,4.004]:
   var q=ray(Vector3(x,y,-.4),Vector3(x,y,.1));if not q.is_empty() and absf(q.position.z+.25)<.002:outk+=1
   q=ray(Vector3(x,y,.2),Vector3(x,y,-.4));if not q.is_empty() and (absf(q.position.z)<.002 or absf(q.position.z+.017)<.002):outfront+=1
  if ray(Vector3(.004,y,.2),Vector3(.004,y,-.4),8192).is_empty():neg+=1
  if ray(Vector3(3.996,y,.2),Vector3(3.996,y,-.4),16384).is_empty():neg+=1
 for z in [-.238,-.19,-.125,-.06,-.025]:
  for x in [-.004,.004,3.996,4.004]:
   if not ray(Vector3(x,3.12,z),Vector3(x,2.88,z)).is_empty():volume+=1
 test("both 14+14 original incoming full-depth face sockets",ink==14 and infront==14)
 test("both 14+14 original outgoing full-depth face sockets",outk==14 and outfront==14)
 test("20 actual original full-depth top closure stations",volume==20)
 test("14 deliberately shifted 12mm core interface negative controls",neg==14)
 var facts={"actual_source_triangles":tris,"near_sheet_thickness":thickness,"far_sheet_thickness":thicknessfar,"sheet_thickness_min_max_mm":[thmin*1000,thmax*1000],"near_hollow":hollow,"far_hollow":hollowfar,"near_rail_contact":seats,"far_rail_contact":seatsfar,"max_contact_gap_mm":seatmax*1000,"vertical_clear":[vclear,vfar],"vertical_rail_hit":railhits,"horizontal_clear":[hclear,hfar],"horizontal_baffle_hit":bafhits,"joint_masonry_backing":back,"vent_open":slots,"vent_webs":webs,"vent_masonry_backing":slotback,"vent_collision_closed":closed,"plinth":pl,"plinth_gap":plgap,"plinth_closed_core":coregap,"flash_drip":trim,"incoming_front_back":[infront,ink],"outgoing_front_back":[outfront,outk],"top_depth":volume,"wrong_socket_gap":neg}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"A-WALL-012 Westbrook","engine":Engine.get_version_info().string,"checks":checks,"failed":bad,"facts":facts,"scope":"Actual native geometry ray tests with robust long segments for thin decorative shell. Solid 250mm installed collision non-enterable, physical vents merely architectural. Original receiver unchanged. No game GPU or whole AAA claim."},"  ")+"\n");f.close();print("WESTBROOK ",checks.size()-bad.size(),"/",checks.size()," ",bad," ",facts);quit(0 if bad.is_empty() else 6)
